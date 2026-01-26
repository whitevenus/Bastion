# -*- coding: utf-8 -*-
"""
workflow_service.py —— 优化版
────────────────────────────────────────────────────────────────────────────
1. 同步 StrategyExt 到 ClickHouse
2. 根据策略生成 ScheduleInstance
3. 同步分群成员到营食亿
4. 同步今日需要执行的策略到 CK（含 DETACH 当日分区）
"""
import json
import logging
from datetime import datetime, timedelta, timezone,date
from decimal import Decimal
from typing import Dict, Iterable, List, Sequence
import hashlib
import pytz
from sqlalchemy.orm import Session

from lib.config import  ck_db
from lib.constants import CKConfig
from lib.db.clickhouse_orm import ClickHouseORM
from lib.db.pg_orm import postgres_utils as pg_conn
from lib.utils.id_util import IDUtils
from models.entity.models_entity import (
    StrategyEntity,
    StrategyExtEntity,
    StrategyExtCKRow,
    StrategyActionEntity,
    ScheduleInstanceEntity,
    JobsSyncScheduleEntity,
    UserSegmentEntity,
    MemberExternalMapping,
)
from push.wecom.thirdparty.myai_wecom_sdk import MyAiWeComClient
from service.scheduler_manager import sched
from lib.config import MYAI
# --------------------------------------------------------------------------- #
# 全局配置
# --------------------------------------------------------------------------- #
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

ck_conn = ClickHouseORM()
ck_tag_table = CKConfig.ck_tag_tbl.value
ck_segment_tbl = CKConfig.ck_segment_tbl.value


PARTITION_FMT = "%Y%m%d"
from typing import Dict, Set

# 1 → SMS，2 → Email，3 → App，4 → 小程序，5 → RGM，6 → WeChat
ACTION_FLAG_MAP: Dict[str, str] = {
    "1": "IfSms",
    "2": "IfEmail",
    "3": "IfApp",
    "4": "IfMiniprogram",
    "5": "IfRgm",
    "6": "IfWx",
}
# myw_client = MyAiWeComClient(
#     client_id="sF0iP1SeriPF1UwHTjIdgvna2R0UhtPVWXWS07w6j1U",
#     client_secret="VbJ2LW9DuoQb2ezuNz31DWy9nG9g70yW2fLqqUTX-MMa23h4k8NFM3F0Iygj5klS",
#     base_url="https://api-fat.myaiwecom.com",
#     log_level=logging.INFO,
# )


# --------------------------------------------------------------------------- #
# 工具
# --------------------------------------------------------------------------- #
# def chunks(lst: Sequence, size: int = BATCH_SIZE) -> Iterable[Sequence]:
#     """Yield successive *size*-sized chunks from lst."""
#     for i in range(0, len(lst), size):
#         yield lst[i : i + size]


# --------------------------------------------------------------------------- #
# Service
# --------------------------------------------------------------------------- #
class WorkflowService:
    """
    把与“策略 / 分群 / CK 同步”相关的方法集中在一起，方便调度器调用。
    """

    _INT_DEFAULT_COLUMNS = {
        "InsertIntoAvoidTable",
        "ExcludeFromAvoidTable",
        "IfApp",
        "IfSms",
        "IfRgm",
        "IfWx",
        "IfEmail",
        "if_miniprogram",
        "OnlyPushGroup",
        "DeduplicateWithOtherStrategy",
        "PriorityRank",
        "StrategyTrackingPeriod",
        "DailySmsLimit",
        "ItemRecall",
    }
    @staticmethod
    def _build_ck_row(ext: StrategyExtEntity, tomorrow: str) -> Dict[str, object]:
        """
        把 PG 实体转成 ClickHouse 插入所需 dict（做清洗 & 默认值转换）
        同时计算一行内容的 MD5
        """
        row_obj = StrategyExtCKRow(
            StrategyId=int(ext.StrategyId),
            StrategyName=ext.StrategyName or "",
            Condition=ext.Constraint or "",
            CouponId=ext.CouponId or "",
            InsertIntoAvoidTable=ext.InsertIntoAvoidTable,
            ExcludeFromAvoidTable=ext.ExcludeFromAvoidTable,
            PriorityAdjustment=ext.PriorityAdjustment or "",
            PriorityRank=int(ext.PriorityRank or 0),
            StrategyTrackingPeriod=int(ext.StrategyTrackingPeriod or 0),
            ControlRate=float(ext.ControlRate or 0),
            IfApp=ext.IfApp,
            IfSms=ext.IfSms,
            IfRgm=ext.IfRgm,
            IfWx=ext.IfWx,
            IfEmail=ext.IfEmail,
            if_miniprogram=ext.IfMiniprogram,
            OnlyPushGroup=ext.OnlyPushGroup,
            DeduplicateWithOtherStrategy=ext.DeduplicateWithOtherStrategy,
            DailySmsLimit=ext.DailySmsLimit,
            ItemRecall=ext.ItemRecall,
            CreatedAt=ext.CreatedAt,
            UpdatedAt=datetime.now().replace(hour=0, minute=0, second=0, microsecond=0),
            dt=datetime.strptime(tomorrow, "%Y%m%d").date(),
            # 先占位，稍后会覆盖
            md5=""
        ).to_ck_dict()

        # ---------- 清洗空值 / 类型 ----------
        cleaned: Dict[str, object] = {}
        for col, val in row_obj.items():
            if val is None:
                cleaned[col] = 0 if col in WorkflowService._INT_DEFAULT_COLUMNS else ""
            elif isinstance(val, bool):
                cleaned[col] = 1 if val else 0
            elif isinstance(val, datetime):
                cleaned[col] = val.replace(tzinfo=None)
            elif isinstance(val, Decimal):
                cleaned[col] = float(val)
            else:
                cleaned[col] = val

        # ---------- 计算 MD5 ----------
        # 去掉 MD5 字段自身，保证哈希只受业务字段影响
        md5_src = json.dumps(
            {k: v for k, v in cleaned.items() if k != "MD5"},
            sort_keys=True,
            default=str,   # 处理日期等不可序列化类型
            ensure_ascii=False,
        ).encode("utf-8")
        cleaned["md5"] = hashlib.md5(md5_src).hexdigest()

        return cleaned

    # ----------------------------- CK 同步 -------------------------------- #
    @staticmethod
    def sync_strategy_ext_ck(strategy_id: int, partition: str, session: Session) -> None:
        """
        增量同步一条 StrategyExt 至 ClickHouse：
        ① 读取 PG 扩展信息并补全 6 个渠道标志
        ② 构造 CK 行并计算 MD5
        ③ 若 CK 已存在且 MD5 不变 → 跳过
        否则先删除旧行再插入新行
        """
        # ---------- ① PG 侧准备 ----------
        ext: StrategyExtEntity | None = (
            session.query(StrategyExtEntity)
                .filter(StrategyExtEntity.StrategyId == strategy_id)
                .first()
        )
        if not ext:
            logger.warning("StrategyExtEntity not found: %s", strategy_id)
            return

        # 取 actionType，回写渠道标志位
        for col in ("IfApp", "IfSms", "IfRgm", "IfWx", "IfEmail", "IfMiniprogram"):
            setattr(ext, col, 0)

        action_types = {
            r[0] for r in
            session.query(StrategyActionEntity.ActionType)
                .filter(StrategyActionEntity.StrategyId == strategy_id)
                .all()
        }
        for atype in action_types:
            col = ACTION_FLAG_MAP.get(atype)
            if col:
                setattr(ext, col, 1)

        # ---------- ② 生成行 & MD5 ----------
        ck_row = WorkflowService._build_ck_row(ext, partition)
        md5_new = ck_row["md5"]

        # ---------- ③ 比对 ----------
        sql_find = (
            f"SELECT md5 FROM SubwayDB.StrategyExt "
            f"WHERE StrategyId = {strategy_id} AND dt = toDate('{partition}') LIMIT 1"
        )
      
        old = ck_conn.execute(sql_find)
        if old and old[0][0] == md5_new:
            # logger.info("StrategyId=%s 无变化，跳过", strategy_id)
            return

        # 有变更 → 删除旧行再插入
        ck_conn.execute(
            f"ALTER TABLE SubwayDB.StrategyExt "
            f"DELETE WHERE StrategyId = {strategy_id} AND dt = toDate('{partition}')"
        )
        ck_conn.insert("StrategyExt", [ck_row])
        logger.info("StrategyId=%s 已更新 (MD5 %s → %s)", strategy_id,
                    old[0][0] if old else "∅", md5_new)


    # @staticmethod
    # def sync_strategy_ext_ck(
    #     strategy_id: int,
    #     tomorrow: str,
    #     session: Session,
    # ) -> None:
    #     """
    #     单策略增量同步：
    #     1) 读取 StrategyAction → 计算 6 个渠道标志
    #     2) 删除旧分区
    #     3) 写入最新数据
    #     """
    #     # ---------- ① 取扩展信息 ----------
    #     ext: StrategyExtEntity | None = (
    #         session.query(StrategyExtEntity)
    #         .filter(StrategyExtEntity.StrategyId == strategy_id)
    #         .first()
    #     )
    #     if not ext:
    #         logger.warning("StrategyExtEntity not found: %s", strategy_id)
    #         return

    #     # ---------- ② 读取 actionType ----------
    #     rows = (
    #         session.query(StrategyActionEntity.ActionType)
    #         .filter(StrategyActionEntity.StrategyId == strategy_id)
    #         .all()
    #     )
    #     action_types: Set[int] = {r[0] for r in rows}

    #     # 所有标志位先清零
    #     for col in (
    #         "IfApp",
    #         "IfSms",
    #         "IfRgm",
    #         "IfWx",
    #         "IfEmail",
    #         "IfMiniprogram",
    #     ):
    #         setattr(ext, col, 0)

    #     # 根据 action_types 设置对应标志
    #     for atype in action_types:
    #         col = ACTION_FLAG_MAP.get(atype)
    #         if col:
    #             setattr(ext, col, 1)

    #     # ---------- ③ 删除旧记录 ----------
    #     # ck_conn.delete("StrategyExt", f"StrategyId = {strategy_id}")

    #     # ---------- ④ 插入新记录 ----------
    #     ck_conn.insert("StrategyExt", [WorkflowService._build_ck_row(ext, tomorrow)])
    #     logger.info("StrategyExt synced → StrategyId=%s", strategy_id)

    # ----------------------- 任务：生成 ScheduleInstance ------------------- #
    @staticmethod
    @sched.scheduled_interval(seconds=60, id="push_schedule_job")
    def push_schedule_job() -> None:
        """定时扫描有效策略，生成/更新 ScheduleInstance（待执行任务）
        - 动态 md5 校验：仅内存对比，不入库
        """
        import hashlib
        import json
        import pytz
        from datetime import datetime, timedelta

        def calc_md5(tenant_id: str, strategy_id: int, action_id: int, target_time: datetime) -> str:
            """MD5 = TenantId | StrategyId | ActionId | TargetTime(YYYY-MM-DD HH:MM:SS, naive)"""
            t = target_time.replace(tzinfo=None)
            key = f"{tenant_id}|{strategy_id}|{action_id}|{t.isoformat(sep=' ', timespec='seconds')}"
            return hashlib.md5(key.encode("utf-8")).hexdigest()

        logger.info("push_schedule_job triggered")
        now = datetime.now()

        with pg_conn.Session() as session:
            strategies = (
                session.query(StrategyEntity)
                .filter(
                    StrategyEntity.IsDelete == 0,
                    StrategyEntity.Status == 1,
                    StrategyEntity.StartDate <= now,
                    StrategyEntity.EndDate >= now
                )
                .all()
            )
            logger.info(f"Found {len(strategies)} active strategies")

            id_util = IDUtils(15)
            today = now.date()
            weekday_today = today.weekday()  # Monday=0 .. Sunday=6

            for strategy in strategies:
                # 解析时区
                tz = pytz.timezone(strategy.TimeZone)

                # 解析动作与排期
                actions = (
                    session.query(StrategyActionEntity)
                    .filter_by(StrategyId=strategy.StrategyId)
                    .all()
                )
                try:
                    schedule_value = json.loads(strategy.ScheduleValue or "[]")
                except Exception:
                    schedule_value = []

                # 判断今天是否触发
                def should_trigger() -> bool:
                    if strategy.ScheduleType == "SingleTime":
                        return today == strategy.StartDate.date()
                    if strategy.ScheduleType == "Cycle-daily":
                        return True
                    if strategy.ScheduleType == "Cycle-weekly":
                        return weekday_today in schedule_value
                    return False

                if not should_trigger():
                    continue

                for action in actions:
                    # 解析推送时间
                    try:
                        hour, minute = map(int, (action.PushTime or "00:00").split(":")[:2])
                    except Exception:
                        hour, minute = 0, 0

                    # 计算本地时区的目标时间（aware）和 UTC
                    local_midnight = datetime.combine(today, datetime.min.time())
                    local_aware = tz.localize(local_midnight + timedelta(hours=hour, minutes=minute))
                    local_naive = local_aware.replace(tzinfo=None, microsecond=0)  # 落库用本地 naive
                    utc_dt = local_aware.astimezone(pytz.utc).replace(microsecond=0)
                    
                    # if local_naive<=now:
                    #     logger.info(f"")
                    #     continue



                    # 仅用于动态校验的 md5（不入库）
                    md5_new = calc_md5(strategy.TenantId, strategy.StrategyId, action.ActionId, local_naive)

                    # 查找当日是否已有实例
                    inst = (
                        session.query(ScheduleInstanceEntity)
                        .filter(
                            ScheduleInstanceEntity.StrategyId == strategy.StrategyId,
                            ScheduleInstanceEntity.ActionId == action.ActionId,
                            # ScheduleInstanceEntity.Status == 1,
                            ScheduleInstanceEntity.PushDate == today,
                        )
                        .first()
                    )

                    if inst is None:
                        # 创建
                        instance = ScheduleInstanceEntity(
                            TenantId=strategy.TenantId,
                            ScheduleId=id_util.generate(),
                            StrategyId=strategy.StrategyId,
                            ActionId=action.ActionId,
                            ActionType=action.ActionType,
                            TargetTime=local_naive,
                            TargetTimeUTC=utc_dt,
                            TriggerTime=None,
                            FinishTime=None,
                            Status=1,
                            CreatedAt=datetime.now().replace(microsecond=0),
                            PushDate=today,
                            PushTime=action.PushTime,
                            TimeZone=strategy.TimeZone,
                            SendType = action.SendType,
                        )
                        session.add(instance)
                        logger.info(f"ScheduleInstance created → StrategyId={strategy.StrategyId}, ActionId={action.ActionId}, PushDate={today}")
                    else:
                        # 旧实例的“动态签名”
                        md5_old = calc_md5(inst.TenantId, inst.StrategyId, inst.ActionId, inst.TargetTime)
                        push_time_changed = (inst.PushTime or "00:00") != (action.PushTime or "00:00")
                        tz_changed = (inst.TimeZone or "") != (strategy.TimeZone or "")
                        signature_changed = (md5_old != md5_new) or push_time_changed or tz_changed

                        if signature_changed:
                            inst.TenantId = strategy.TenantId
                            inst.TargetTime = local_naive
                            inst.TargetTimeUTC = utc_dt
                            inst.PushTime = action.PushTime
                            inst.TimeZone = strategy.TimeZone
                            inst.SendType = action.SendType
                            if inst.TargetTime and inst.TargetTime > datetime.now():
                                inst.Status = 1
                            if hasattr(inst, "UpdatedAt"):
                                inst.UpdatedAt = datetime.now().replace(microsecond=0)

                            logger.info(f"ScheduleInstance updated (dynamic diff) → StrategyId={strategy.StrategyId}, ActionId={action.ActionId}, PushDate={today}, reason=TargetTime/PushTime/TimeZone changed")
                        #else:
                            # logger.info(f"ScheduleInstance unchanged → StrategyId={strategy.StrategyId}, ActionId={action.ActionId}, PushDate={today}")

            session.commit()

        logger.info("push_schedule_job completed")



    # -------------------- 任务：同步策略到 CK 当日分区 ---------------------- #

    @staticmethod
    @sched.scheduled_interval(minutes=1, id="sync_strategy_job")
    def sync_strategy_job() -> None:

        today = datetime.now().date()          # 今天
        tomorrow = today + timedelta(days=1)   # 加一天
        WorkflowService.sync_strategy_all_job(today)
        WorkflowService.sync_strategy_all_job(tomorrow)


   
   
    def sync_strategy_all_job(sync_date:date) -> None:
        """
        1. 查找今日 job 且 strategy_status=0
        2. DETACH 当天分区
        3. 写入今日需要执行的策略的 StrategyExt 到 CK
        4. 更新 job.strategy_status=1
        """
        logger.info("sync_strategy_today_job triggered")

        # today = datetime.now().date()          # 今天
        # tomorrow = today + timedelta(days=1)   # 加一天
        partition_id = sync_date.strftime(PARTITION_FMT)

        with pg_conn.Session() as session:
           
            strategies = (
                session.query(StrategyEntity)
                .filter(
                    StrategyEntity.IsDelete == 0,
                    StrategyEntity.Status==1,
                    StrategyEntity.StartDate <= sync_date,
                    StrategyEntity.EndDate >= sync_date,
                )
                .all()
            )

           

            # 3) 同步每个策略的扩展信息
            today_ids: set[int] = set()  
            for st in strategies:
                WorkflowService.sync_strategy_ext_ck(st.StrategyId, partition_id,session)
                today_ids.add(st.StrategyId)
            WorkflowService.cleanup_stale_cfk_rows(partition_id,today_ids)

            # 4) 更新 job 状态
            # job.strategy_status = 1
            session.commit()
            logger.info("sync_strategy_today_job completed → %d strategies", len(strategies))

    @staticmethod
    def cleanup_stale_cfk_rows(partition: str, today_ids: set[int]) -> None:
        """
        删除 CK 中 dt=partition 且不在 today_ids 的所有行。
        """
        sql = (
            f"SELECT StrategyId FROM {ck_db}.StrategyExt "
            f"WHERE dt = toDate('{partition}')"
        )
        stale = [r[0] for r in ck_conn.execute(sql) if r[0] not in today_ids]
        if not stale:
            logger.info("✅ 无过期策略需要清理")
            return

        id_list = ", ".join(map(str, stale))
        ck_conn.execute(
            f"ALTER TABLE {ck_db}.StrategyExt "
            f"DELETE WHERE StrategyId IN ({id_list}) "
            f"  AND dt = toDate('{partition}')"
        )
        logger.info(f"🗑 已清理过期 StrategyId：{id_list}")
    

    # ---------------------- 任务：同步分群成员到第三方 ---------------------- #
    # @staticmethod
    # @sched.scheduled_interval(minutes=5, id="sync_segment_job")
    # def sync_segment_job() -> None:
    #     logger.info("sync_segment_job triggered")

    #     today = datetime.now().date()

    #     with pg_conn.Session() as session:
    #         job = (
    #             session.query(JobsSyncScheduleEntity)
    #             .filter(
    #                 JobsSyncScheduleEntity.job_date == today,
    #                 JobsSyncScheduleEntity.wecom1v1_status == 0,
    #             )
    #             .first()
    #         )
    #         if not job:
    #             return
    #         logger.info("Job found: %s", job.job_date)

    #         groups = (
    #             session.query(UserSegmentEntity)
    #             .filter(
    #                 UserSegmentEntity.Sync3Party == 1,
    #                 UserSegmentEntity.IsDelete == 0,
    #             )
    #             .all()
    #         )

    #         for group in groups:
    #             logger.info("Processing segment %s (CrowdPackId=%s)", group.Id, group.CrowdPackId)

    #             sql_ck = f"SELECT member_id FROM {ck_db}.{ck_tag_table} WHERE {group.ConditionSql}"
    #             raw_ids = [row[0] for row in ck_conn.execute(sql_ck)]

    #             if not raw_ids:
    #                 logger.info("  No members found in CK, skip")
    #                 continue

    #             union_ids: List[str] = []
    #             for block in chunks(raw_ids):
    #                 rows = (
    #                     session.query(MemberExternalMapping.UnionId)
    #                     .filter(MemberExternalMapping.MemberId.in_(block))
    #                     .all()
    #                 )
    #                 union_ids.extend(uid for (uid,) in rows if uid)

    #             union_ids = list(dict.fromkeys(union_ids))  # 去重

    #             if not union_ids:
    #                 logger.info("  No unionId mapped, skip")
    #                 continue

    #             members = [{"unionId": uid} for uid in union_ids]

    #             try:
    #                 cli.upload_members_in_batches(
    #                     crowd_pack_id=group.CrowdPackId,
    #                     members=members,
    #                     batch_size=BATCH_SIZE,
    #                 )
    #                 logger.info("  Segment %s synced (%d unionId)", group.Id, len(union_ids))
    #             except Exception as exc:
    #                 logger.exception("  Segment %s sync failed: %s", group.Id, exc)

    #         # 更新 job 状态
    #         job.wecom1v1_status = 1
    #         session.commit()
    #         logger.info("sync_segment_job completed")
