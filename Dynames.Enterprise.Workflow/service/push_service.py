from __future__ import annotations

import os
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
from typing import Callable, Iterable, List, Sequence, Tuple

from loguru import logger
import json
from push.sms.mengwang_sms_push import MengWangSmsClient
from lib.config import MW_SMS
import uuid
from lib.db.pg_orm import PostgresORM
from lib.db.clickhouse_orm import ClickHouseORM
from lib.config import CKConfig, ck_db
from models.entity.models_entity import (
    ScheduleInstanceEntity,
    StrategyExtEntity,
    StrategyEntity,
    UserSegmentEntity,
)
from push.subway_push import SubwayClient, WecomTaskPush, WXSubscribeMessageSenderLosingSolution
from service.scheduler_manager import sched

# ────────────────────────── 常量 & 基础设施 ──────────────────────────
SCAN_WINDOW = 60
PRE_BUFFER = 60
POST_BUFFER = 60
BATCH_SIZE = 1_000
tz_local = ZoneInfo("Asia/Shanghai")

LOG_DIR = os.getenv("LOG_DIR", "./logs")
os.makedirs(LOG_DIR, exist_ok=True)
logger.remove()
logger.add(
    f"{LOG_DIR}/push_service.log",
    rotation="10 MB",
    retention="14 days",
    enqueue=True,
    backtrace=True,
    level="DEBUG",
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
           "<level>{level:8}</level> | {name}:{line} - <cyan>{function}</cyan> - {message}",
)

pg_conn = PostgresORM()
ck_conn = ClickHouseORM()
ck_tag_table = CKConfig.ck_tag_tbl.value
ck_segment_tbl = CKConfig.ck_segment_tbl.value
subway_client = SubwayClient()
wecom_task_push = WecomTaskPush()
MW_client = MengWangSmsClient(**MW_SMS)
wx_or_note = WXSubscribeMessageSenderLosingSolution()


# ────────────────────────── 通用工具 ──────────────────────────
def chunks(lst: Sequence, size: int = 10_000) -> Iterable[Sequence]:
    for i in range(0, len(lst), size):
        yield lst[i: i + size]


def scan_pending_schedules(action_type: int | None = None) -> List[ScheduleInstanceEntity]:
    """
    返回目标时间在 (now-PRE, now+POST) 且 Status=1 的调度列表
    如传入 action_type 则再按 ActionType 过滤
    """
    now_local = datetime.now(tz_local)
    w_start = (now_local - timedelta(seconds=PRE_BUFFER)).replace(tzinfo=None)
    w_end = (now_local + timedelta(seconds=POST_BUFFER)).replace(tzinfo=None)

    filters = [
        ScheduleInstanceEntity.Status == 1,
        ScheduleInstanceEntity.TargetTime >= w_start,
        ScheduleInstanceEntity.TargetTime < w_end,
    ]
    if action_type is not None:
        filters.append(ScheduleInstanceEntity.ActionType == action_type)

    logger.debug("[SCAN] window=[{}, {}), ActionType={}", w_start, w_end, action_type)
    return pg_conn.filter(ScheduleInstanceEntity, filters)


def select_members(where: str, cols: str = "mid") -> List[Tuple]:
    sql = f"SELECT {cols} FROM {ck_db}.{ck_segment_tbl} WHERE {where}"
    rows = ck_conn.execute(sql)
    logger.info(f"[{ck_segment_tbl}] 查询 {len(rows)} 行 → {where}")
    return rows

def select_members_tag(where: str, cols: str = "member_id") -> List[Tuple]:
    sql = f"SELECT {cols} FROM {ck_db}.{ck_tag_table} WHERE {where}"
    rows = ck_conn.execute(sql)
    logger.info(f"[{ck_tag_table}] 查询 {len(rows)} 行 → {where}")
    return rows

def send_in_batches(items: Sequence, batch_size: int, sender: Callable[[list, int], None]):
    items = list(items)
    for batch_no, start in enumerate(range(0, len(items), batch_size), start=1):
        sender(items[start: start + batch_size], batch_no)


# ────────────────────────── PushService ──────────────────────────
class PushService:
    """统一调度入口（按 ActionType 并行轮询）"""

    _HANDLERS: dict[int, Callable[[ScheduleInstanceEntity, StrategyExtEntity], None]] = {}

    @classmethod
    def register(cls, action_type: int):
        def decorator(func):
            cls._HANDLERS[action_type] = func
            return func

        return decorator

    # -------- 新增：公用执行入口 --------
    @classmethod
    def _process_action(cls, action_type: int):
        schedules = scan_pending_schedules(action_type)
        if not schedules:
            logger.debug("[SCAN] 无待处理记录 ActionType={}", action_type)
            return
        handler = cls._HANDLERS.get(action_type)
        if not handler:
            logger.warning("⚠️ 未注册的 ActionType {}", action_type)
            return

        for sch in schedules:
            logger.debug("[HIT] Sch#{:<5} ActionType={}", sch.Id, sch.ActionType)
            ext = pg_conn.get_one(
                StrategyExtEntity, [StrategyExtEntity.StrategyId == sch.StrategyId]
            )
            # try:
            handler(sch, ext)
            sch.Status = 2
            sch.TriggerTime = datetime.now()
            pg_conn.update(sch)
            logger.info("✅ 完成 schedule_id={} ActionType={}", sch.ScheduleId, sch.ActionType)
            # except Exception:
            #     logger.exception("❌ 处理失败 schedule_id={}", sch.ScheduleId)

    # -------- 为每种 ActionType 创建独立任务（60 秒一次） --------
    @staticmethod
    @sched.scheduled_interval(seconds=60, id="push_sms")
    def _poll_sms():
        PushService._process_action(1)

    @staticmethod
    @sched.scheduled_interval(seconds=60, id="push_coupon")
    def _poll_coupon():
        PushService._process_action(4)

    @staticmethod
    @sched.scheduled_interval(seconds=60, id="push_wecom")
    def _poll_wecom():
        PushService._process_action(5)

    @staticmethod
    @sched.scheduled_interval(seconds=60, id="push_miniapp")
    def _poll_miniapp():
        PushService._process_action(6)


# ────────────────────────── 个别渠道实现 ──────────────────────────
@PushService.register(1)  # 短信
def _sms_handler(sch: ScheduleInstanceEntity, ext: StrategyExtEntity):
    yesterday_str = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    # 判断是平台推送还是只能推送
    if sch.SendType == '1':
        logger.info('平台推送')
        rows = select_members_tag(ext.Constraint)
    else:
        rows = select_members(
            f"strategy_id='{ext.StrategyId}' AND if_sms=1 AND list_date='{yesterday_str}'"
        )
    member_ids = [r[0] for r in rows]
    if not member_ids:
        logger.warning("短信无可推送会员 schedule_id={}", sch.ScheduleId)
        return


    def _sender(batch_members, batch_no):
        subway_client._send_sms(
            schedule_id=sch.ScheduleId,
            member_ids=batch_members,
            action_id=sch.ActionId,
            batch_id=str(batch_no),
        )

    send_in_batches(member_ids, BATCH_SIZE, _sender)


@PushService.register(4)  # 塞券
def _coupon_handler(sch: ScheduleInstanceEntity, ext: StrategyExtEntity):
    yesterday_str = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    if sch.SendType == '1':
        logger.info('平台推送')
        member_tuples = select_members_tag(ext.Constraint)
        rows = [(mid[0], ext.CouponId) for mid in member_tuples]
    else:
        rows = select_members(
            f"strategy_id='{ext.StrategyId}' AND coupon_id!='' AND list_date='{yesterday_str}'",
            cols="mid, coupon_id",
        )
    if not rows:
        logger.warning("优惠券无可推送会员 schedule_id={}", sch.ScheduleId)
        return

    def _sender(batch_pairs, batch_no):
        subway_client._send_coupon(sch.ScheduleId, pairs=batch_pairs, batch_id=batch_no)

    send_in_batches(rows, BATCH_SIZE, _sender)


@PushService.register(5)  # 企业微信 1v1
def _wecom_handler(sch: ScheduleInstanceEntity, ext: StrategyExtEntity):
    yesterday_str = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    strategy = pg_conn.get_one(StrategyEntity, [StrategyEntity.StrategyId == ext.StrategyId])
    if not strategy:
        logger.warning("StrategyId=%s 不存在，跳过", ext.StrategyId)
        return
    group = pg_conn.get_one(
        UserSegmentEntity,
        [
            UserSegmentEntity.Sync3Party == 1,
            UserSegmentEntity.IsDelete == 0,
            UserSegmentEntity.SegmentId == strategy.SegmentId,
        ],
    )
    if not group:
        logger.warning("SegmentId=%s 未同步或已删除，跳过", strategy.SegmentId)
        return
    # 判断是平台推送还是只能推送
    if sch.SendType == '1':
        logger.info('平台推送')
        rows = select_members_tag(ext.Constraint,"union_id")
    else:
        rows = select_members(
            f"strategy_id='{ext.StrategyId}' AND if_rgm=1 AND list_date='{yesterday_str}'",
            "enc_id",
        )
    union_ids = [enc_id for (enc_id,) in rows if enc_id]
    if not union_ids:
        logger.info("  No union_ids found in CK, skip")
        return

    union_ids = list(dict.fromkeys(union_ids))  # 去重保持顺序
    try:
        members = [{"unionId": uid} for uid in union_ids]
        logger.info(f'member_id:{members}')
        subway_client._send_wecom1v1(sch.ScheduleId, group.CrowdPackId, members, 10_000)
        wecom_task_push.wecom_task_handler(strategy.StrategyId, group.CrowdPackId)
        logger.info(f"Segment {group.CrowdPackId} synced ({len(union_ids)})")

    except Exception as exc:
        logger.exception("  Segment %s sync failed: %s", group.Id, exc)


@PushService.register(6)  # 小程序订阅号
def _miniapp_handler(sch: ScheduleInstanceEntity, ext: StrategyExtEntity):
    yesterday_str = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    # 判断是平台推送还是只能推送
    if sch.SendType == '1':
        logger.info('平台推送')
        rows = select_members_tag(ext.Constraint)
    else:
        rows = select_members(
            f"strategy_id='{ext.StrategyId}' AND if_wx=1 AND list_date='{yesterday_str}'"
        )
    member_ids = [r[0] for r in rows]
    if not member_ids:
        logger.warning("订阅号无可推送会员 schedule_id={}", sch.ScheduleId)
        return

    def _sender(batch_members, batch_no):
        subway_client._send_wechat_subscribe_message(
            schedule_id=sch.ScheduleId,
            member_ids=batch_members,
            action_id=sch.ActionId,
            batch_id=batch_no,
            batch_size=20
        )

    send_in_batches(member_ids, BATCH_SIZE, _sender)
    # 获取发送短信企微人群及文案
    def _sender_note(send_data_content):
                # —— 调用短信网关 ——
        logger.info('订阅号推送失败，开始发送短信')
        subway_client.send_sms_one(sch.ScheduleId,send_data_content)



    def _sender_wx(send_data_content):
        logger.info('订阅号推送失败，开始发送企微')
        members = [{"unionId": uid} for uid in send_data_content.get('member_ids', [])]
        subway_client._send_wecom1v1(sch.ScheduleId, send_data_content.get('CrowdPackId', None),
                                     members, 10_000)
        wecom_task_push.wecom_task_handler(send_data_content.get('StrategyId', None),
                                           send_data_content.get('CrowdPackId', None))
    logger.info('准备发送失败的人群')
    wx_or_note.send_solution(member_ids,_sender_note,_sender_wx, sch, ext)




# 其他 ActionType（2=邮件,3=APP…）可继续按同样模式补充
