import time
from typing import List, Dict, Set
from loguru import logger
import os
import ast
import asyncio
from lib.config import MW_SMS, MYAI
import uuid
from lib.db.pg_orm import postgres_utils
from datetime import timedelta, date
from lib.utils.id_util import IDUtils
from lib.db.clickhouse_orm import ClickHouseORM
from lib.config import CKConfig
from push.sms.mengwang_sms_push import MengWangSmsClient
from lib.utils.decrypt_cellphone_util import DecryptClass
from lib.db.pg_orm import PostgresORM  # <- 复用你的工具类
from models.entity.models_entity import (
    ScheduleInstanceEntity,
    StrategyActionEntity,
    ContentAllEntity,
    PushSMSRecordEntity,
    WXSubscribeRecordEntity,
    MemberMessageTemplate,
    PushCouponRecordEntity,
    PushRGMRecordEntity,
    StrategyEntity,
    StrategyExtEntity,
    UserSegmentEntity
)
from collections import defaultdict

from push.wecom.thirdparty.myai_wecom_sdk import MyAiWeComClient

from push.wechat.wx_subscribe_push import WXSubscribeMessageSender
import json
from datetime import datetime
from push.app.coupon_push import CouponSender
from lib.config import subway_coupon_config
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import islice

mengwang_client = MengWangSmsClient(**MW_SMS)
generator = IDUtils(datacenter_id=12)
decryptor = DecryptClass(
    domain_of_your_recurve_address="dataengine-api.subway.com.cn",
    data_service_id="359750701179293696",
    your_api_key="cujI80VbAl-xk_iFhFmEl1CzcVUaoGC3Cu4oW-RchPI",
    aes_key=b"\x90G\x1c\x97s\xde\xa0aC.8\xeb\xb5\r\xf2{\xcc\xe9\x9fm8\x13(\x00n\xadB\xdcF7\x90\x82",
)
LOG_DIR = os.getenv("LOG_DIR", "./logs")
os.makedirs(LOG_DIR, exist_ok=True)

logger.remove()  # 移除默认控制台 handler（可选）
logger.add(
    f"{LOG_DIR}/push_service.log",
    rotation="10 MB",  # ⽂件到 10 MB ⾃动切
    retention="14 days",  # 保留 14 天
    enqueue=True,  # 多线程/多进程安全
    backtrace=True,  # 捕获堆栈
    level="DEBUG",  # 调整全局级别
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
           "<level>{level:8}</level> | "
           "{name}:{line} - <cyan>{function}</cyan> - {message}",
)
BATCH_SIZE = 10_000  # 上传 & SQL IN_ 分块大小
cli = MyAiWeComClient(
    client_id=MYAI.get("client_id"),
    client_secret=MYAI.get("client_secret"),
    base_url=MYAI.get("url"),
)


@staticmethod
def _chunk_iterable(it, size: int):
    """
    把任意可迭代对象平均切成 size 大小的多段。
    """
    it = iter(it)
    while True:
        chunk = list(islice(it, size))
        if not chunk:
            break
        yield chunk
    # ---------------------------------------------------------------


class SubwayClient:
    """
    梦网平台短信发送客户端（V5.7.2 标准接口）

    支持：
      - 明文/密文（MD5）账号鉴权
      - apikey 鉴权
      - 单条发送 send_single

    文档：
      单条发送接口 send_single :contentReference[oaicite:0]{index=0}
      鉴权规则 3.1 MD5 模式 :contentReference[oaicite:1]{index=1}
    """

    def __init__(self):
        self.pg_conn = PostgresORM()
        self.wx_subscr_sender = WXSubscribeMessageSender()
        self.coupon_sender = CouponSender(subway_coupon_config)

    def _send_sms(
            self, schedule_id: int, member_ids: list[str], action_id: int, batch_id: int = 0
    ) -> str:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            decrypted_batch = loop.run_until_complete(
                decryptor.GetAndDecryptAsync(member_list=member_ids)
            )
        finally:
            loop.close()
        success_items = [
            item["mobile_decrypted"]
            for item in decrypted_batch
            if item.get("mobile_decrypted")  # 非空 / 非 None / 非空字符串 时为 True
        ]

        # failed_items 仍保留完整字典
        failed_items = [
            item for item in decrypted_batch if not item.get("mobile_decrypted")
        ]

        try:
            self._push_sms_members(
                schedule_id=schedule_id,
                member_ids=success_items,
                action_id=action_id,
                batch_id=batch_id,
                fails_member_ids=failed_items,
            )
            logger.info(
                f"✅ 已推送 batch {batch_id}（size={len(success_items)}） -> {batch_id}"
            )
            return "200"
        except Exception as e:
            logger.exception(
                f"❌ 发送失败 batch {batch_id}（size={len(success_items)}）: {e}"
            )
            # TODO：可记录失败批次或补偿逻辑
            return "500"

    def _push_sms_members(
            self,
            schedule_id: int,
            member_ids: list[str],
            action_id: int,
            batch_id: int = 0,
            fails_member_ids: list[str] = None,
    ):
        """
        批量短信推送；任何异常都会记录一条 PushSMSRecordEntity。
        """
        status: int | str | None = None
        resp_status: int | str | None = None
        resp_body: str = ""

        try:
            logger.debug(
                "push_members → action_id={} | member_cnt={}",
                action_id,
                len(member_ids),
            )

            # —— 取 Action / Content ——
            action = self.pg_conn.get_one(
                StrategyActionEntity, [StrategyActionEntity.ActionId == action_id]
            )
            content = self.pg_conn.get_one(
                ContentAllEntity,
                [ContentAllEntity.ContentId == action.DetailId],  # type: ignore
            )
            if not action or not content:
                raise ValueError(f"ActionId={action_id} 或其内容不存在")

            # —— 调用短信网关 ——
            res = mengwang_client.send_batch(
                mobiles=member_ids,
                content=content.Content,  # type: ignore
            )
            logger.info("发送结果: {}", res)

            status = res.get("result")
            resp_status = res.get("result")
            resp_body = json.dumps(res, ensure_ascii=False, indent=2)

        except Exception as e:
            # 捕获任何异常：查库 / 发送 / 数据格式……
            logger.exception("push_sms_members 异常: {}", e)
            status = -1
            resp_status = -1
            resp_body = str(e)

        finally:
            # —— 一定要落库 ——
            push_record = PushSMSRecordEntity(
                TenantId="8u61crc4led43mk4k6pupnk8mhkwn3jk",
                ScheduleId=schedule_id,
                Status=status,
                ResponseStatus=resp_status,
                ResponseBody=resp_body,
                PushRecordId=generator.generate(),
                CreatedAt=datetime.now(),
                BatchId=batch_id,
                RequestBody=json.dumps(member_ids, ensure_ascii=False),
                FailedBody=json.dumps(fails_member_ids, ensure_ascii=False)
                if fails_member_ids
                else None,
            )
            try:
                self.pg_conn.insert(push_record)
            except Exception as ex_insert:
                logger.exception("写入 PushSMSRecordEntity 失败: {}", ex_insert)

            logger.success(
                "✅ 短信推送完成 | action_id={} | member_cnt={}",
                action_id,
                len(member_ids),
            )

    def _send_coupon(self, schedule_id: int, pairs: list[tuple], batch_id: int):
        resp_list: List[dict] = []
        records: List[PushCouponRecordEntity] = []
        for mid, coupon_id in pairs:
            # 这里可以直接用两个变量
            resp = self.coupon_sender.send_coupon(
                coupon_no=coupon_id, member_id=mid, num=1
            )
            resp_list.append(resp)

            records.append(
                PushCouponRecordEntity(
                    TenantId="8u61crc4led43mk4k6pupnk8mhkwn3jk",
                    ScheduleId=schedule_id,
                    Status=2,
                    ResponseStatus=resp.get("errcode"),
                    ResponseBody=json.dumps(resp, ensure_ascii=False),
                    PushRecordId=generator.generate(),
                    CreatedAt=datetime.now(),
                    BatchId=batch_id,
                )
            )
        if records:
            try:
                with self.pg_conn.Session() as sess:
                    sess.bulk_save_objects(records)
                    sess.commit()
            except Exception as ex_insert:
                logger.exception(
                    "批量写入 ushWXSubscribeRecorddEntity 失败: {}", ex_insert
                )

        return resp_list

    def _send_wecom1v1(
            self,
            schedule_id: int,
            crowd_pack_id: str,
            member_ids: Dict[str, str],
            batch_size: int,
    ):
        resp = cli.upload_members_in_batches(
            crowd_pack_id=crowd_pack_id, members=member_ids, batch_size=batch_size
        )

        records = PushRGMRecordEntity(
            TenantId="8u61crc4led43mk4k6pupnk8mhkwn3jk",
            ScheduleId=schedule_id,
            Status=2,
            ResponseStatus="200",
            ResponseBody=json.dumps(resp, ensure_ascii=False),
            PushRecordId=generator.generate(),
            CreatedAt=datetime.now(),
            BatchId=1,
        )
        try:
            with self.pg_conn.Session() as sess:
                sess.add(records)
                sess.commit()
        except Exception as ex_insert:
            logger.exception("批量写入 PushRGMRecordEntity 失败: {}", ex_insert)
        logger.success(
            "✅ 企业微信推送完成 | schedule_id={} | member_cnt={}",
            schedule_id,
            len(member_ids),
        )
        return resp

    # ================== 文件顶部（其余 import 下方） ==================

    # ================================================================

    # -------------------- SubwayClient 类内 -------------------------
    # 放在类外也行，推荐写成私有静态方法，避免污染其他命名空间

    def _send_wechat_subscribe_message(
            self,
            schedule_id: int,
            member_ids: List[str],
            action_id: int,
            batch_id: int = 0,
            *,
            batch_size: int = 20,  # ✅ 批量大小（默认 20）
            max_workers: int | None = 20,  # ✅ 线程池最大并发
    ) -> List[dict]:
        """
        分批并行推送小程序订阅消息：
        1⃣ 查 Action / Content
        2⃣ 一次性查 member_id→open_id，去重 open_id
        3⃣ 每批 20 条并发发送
        4⃣ 每批写入推送记录
        """
        # ---------- 1. Action / Content ----------
        try:
            action = self.pg_conn.get_one(
                StrategyActionEntity, [StrategyActionEntity.ActionId == action_id]
            )
            content = self.pg_conn.get_one(
                ContentAllEntity, [ContentAllEntity.ContentId == action.DetailId]
            )
        except Exception as e:
            logger.exception("查 Action/Content 时异常: {}", e)
            return []

        if not action or not content:
            logger.error("ActionId {} 或其内容不存在", action_id)
            return []

        raw_fields = json.loads(content.ContentValue)

        # ---------- 2. member_id → open_id（一次性查询并去重） ----------
        try:
            rows: List[MemberMessageTemplate] = self.pg_conn.filter(
                MemberMessageTemplate,
                filters=[MemberMessageTemplate.member_id.in_(member_ids)],
            )
        except Exception as e:
            logger.exception("查询 MemberMessageTemplate 异常: {}", e)
            return []

        member_to_openids: Dict[str, Set[str]] = defaultdict(set)
        for r in rows:
            member_to_openids[r.member_id].add(r.open_id)

        if not member_to_openids:
            logger.warning("未找到任何 open_id，member_ids={}", member_ids)
            return []

        # ---------- 3. 构造待发送任务列表 ----------
        send_tasks: list[tuple[str, str]] = []
        processed_openids: set[str] = set()

        for memberid in member_ids:
            for open_id in member_to_openids.get(memberid, set()):
                if open_id in processed_openids:
                    continue
                processed_openids.add(open_id)
                send_tasks.append((memberid, open_id))

        if not send_tasks:
            logger.warning("去重后无任务可发送")
            return []

        resp_list: list[dict] = []  # 汇总所有批次的微信返回
        records_buf: list[WXSubscribeRecordEntity] = []  # 本批写库缓存

        # ---------- 3-A. 定义工作函数 ----------
        def _worker(args: tuple[str, str]) -> dict:
            mid, oid = args
            return self.wx_subscr_sender.send_subscribe_message(
                member_id=mid,
                template_id=content.MediaId,
                touser=oid,
                raw_fields=raw_fields,
                link=content.Link
            )

        # ---------- 3-B. 按 batch_size 分批并行 ----------
        for chunk_idx, chunk in enumerate(_chunk_iterable(send_tasks, batch_size), 1):
            logger.debug("▶ 执行第 {} 批（{} 条）", chunk_idx, len(chunk))

            # 每批建立自己的线程池；避免长期存活
            with ThreadPoolExecutor(max_workers=min(max_workers, len(chunk))) as pool:
                future_map = {pool.submit(_worker, t): t for t in chunk}

                for fut in as_completed(future_map):
                    memberid, open_id = future_map[fut]
                    try:
                        resp = fut.result()
                    except Exception as exc:
                        logger.exception("推送 open_id={} 异常: {}", open_id, exc)
                        resp = {"errcode": -1, "errmsg": str(exc)}

                    resp_list.append(resp)
                    records_buf.append(
                        WXSubscribeRecordEntity(
                            TenantId="8u61crc4led43mk4k6pupnk8mhkwn3jk",
                            ScheduleId=schedule_id,
                            Status=2,
                            ResponseStatus=resp.get("errcode"),
                            ResponseBody=json.dumps(resp, ensure_ascii=False),
                            PushRecordId=generator.generate(),
                            CreatedAt=datetime.now(),
                            BatchId=batch_id,
                            RequestBody=memberid
                        )
                    )

            # ---------- 3-C. 每批落库 ----------
            if records_buf:
                try:
                    with self.pg_conn.Session() as sess:
                        sess.bulk_save_objects(records_buf)
                        sess.commit()
                    logger.debug(
                        "✓ 第 {} 批写库成功（{} 条）", chunk_idx, len(records_buf)
                    )
                except Exception as ex_insert:
                    logger.exception(
                        "批量写入 WXSubscribeRecordEntity 失败: {}", ex_insert
                    )
                finally:
                    records_buf.clear()  # 清空缓存，准备下一批

        logger.success(
            "✅ 微信订阅消息批量推送完成 schedule_id={}，总条数={}",
            schedule_id,
            len(resp_list),
        )
        return resp_list

    def send_sms_one(self, schedule_id, send_data_content):
        # —— 调用短信网关 ——
        status: int | str | None = None
        resp_status: int | str | None = None
        resp_body: str = ""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            decrypted_batch = loop.run_until_complete(
                decryptor.GetAndDecryptAsync(member_list=send_data_content.get('member_ids', []))
            )
        finally:
            loop.close()
        success_items = [
            item["mobile_decrypted"]
            for item in decrypted_batch
            if item.get("mobile_decrypted")  # 非空 / 非 None / 非空字符串 时为 True
        ]
        failed_items = [
            item for item in decrypted_batch if not item.get("mobile_decrypted")
        ]
        logger.info("开始发送短信: {}", success_items)
        logger.info("短信Content{}", send_data_content.get('content', []))


        if not success_items:
            logger.info('没有手机号需要发送')
        else:
            for batch_no, start in enumerate(range(0, len(success_items), 1_000), start=1):
                try:
                    res = mengwang_client.send_batch(
                        mobiles=success_items[start: start + 1_000],
                        content=send_data_content.get('content', []),
                    )
                    logger.info("发送结果: {}", res)

                    status = res.get("result")
                    resp_status = res.get("result")
                    resp_body = json.dumps(res, ensure_ascii=False, indent=2)

                except Exception as e:
                    # 捕获任何异常：查库 / 发送 / 数据格式……
                    logger.exception("push_sms_members 异常: {}", e)
                    status = -1
                    resp_status = -1
                    resp_body = str(e)

                finally:
                    # —— 一定要落库 ——
                    push_record = PushSMSRecordEntity(
                        TenantId="8u61crc4led43mk4k6pupnk8mhkwn3jk",
                        ScheduleId=schedule_id,
                        Status=status,
                        ResponseStatus=resp_status,
                        ResponseBody=resp_body,
                        PushRecordId=generator.generate(),
                        CreatedAt=datetime.now(),
                        BatchId=batch_no,
                        RequestBody=json.dumps(success_items[start: start + 1_000], ensure_ascii=False),
                        FailedBody=json.dumps(failed_items, ensure_ascii=False)
                        if failed_items
                        else None,
                    )
                    try:
                        self.pg_conn.insert(push_record)
                    except Exception as ex_insert:
                        logger.exception("写入 PushSMSRecordEntity 失败: {}", ex_insert)


class WecomTaskPush:
    def __init__(self):
        self.reconnection_count = 600
        self.strategy_entity = StrategyEntity
        self.strategy_action_entity = StrategyActionEntity
        self.content_all_entity = ContentAllEntity

    # 随机获取uuid
    @staticmethod
    def get_uuid():
        return f"ATOM-{uuid.uuid4()}"

    @staticmethod
    def get_uuid_name():
        return f"A-{uuid.uuid4().hex[:18]}"

    # 获取StrategyEntity表里数据看
    def get_task_status(self, Strategy_id):
        with postgres_utils.Session() as session:
            try:
                # 联合查询
                query = session.query(
                    self.strategy_entity,
                    self.strategy_action_entity
                ).join(
                    self.strategy_action_entity,
                    self.strategy_entity.StrategyId == self.strategy_action_entity.StrategyId
                ).filter(
                    self.strategy_entity.Status == 1,
                    self.strategy_entity.StrategyId == Strategy_id,
                    self.strategy_action_entity.Status == 1,
                    self.strategy_action_entity.ActionType == '5'
                ).all()
                return query

            except Exception as e:
                session.rollback()
                print(f"数据库查询异常: {str(e)}")
                return []

    def get_senior_copywriter(self, action_detail_id):
        with postgres_utils.Session() as session:
            result = session.query(
                self.content_all_entity.Content,
                self.content_all_entity.ImageUrl,
                self.content_all_entity.ContentName,
                self.content_all_entity.Link,
                self.content_all_entity.ContentValue,
                self.content_all_entity.LinkImgUrl,
                self.content_all_entity.MsgType,
                self.content_all_entity.MinHeadImg
            ).filter(
                self.content_all_entity.ContentId == action_detail_id
            ).first()

            if result:
                return {
                    "Content": result[0],
                    "ImageUrl": result[1],
                    "ContentName": result[2],
                    "Link": result[3],
                    "ContentValue": eval(result[4]),
                    "LinkImgUrl": result[5],
                    "MsgType": result[6],
                    "MinHeadImg": result[7],
                }
            return None

    @staticmethod
    def get_time():
        now = datetime.now()
        one_day_later = now + timedelta(days=1)
        formatted_time = one_day_later.strftime("%Y-%m-%dT%H:%M:%S")
        return formatted_time

    def inquire_crowd_pack_with_retry(self, crowd_pack_id):
        retry_count = 0

        while retry_count < self.reconnection_count:
            try:
                crowd_pack_data = cli.inquire_crowd_pack(crowd_pack_id)
                return crowd_pack_data


            except Exception as e:
                # 检查是否是500错误（通过检查异常属性）
                if hasattr(e, 'response') and hasattr(e.response, 'status_code') and e.response.status_code == 500:
                    retry_count += 1
                    logger.info(f"遇到500错误，第{retry_count}次重试，3秒后重试...")
                    time.sleep(3)
                else:
                    # 如果是其他HTTP错误，直接抛出
                    raise e

        raise Exception(f"查询crowd_pack数据失败，已达到最大重试次数{self.reconnection_count}次")

    def wecom_task_handler(self, Strategy_id, CrowdPack_id):
        # 需要绑定策略，绑定行为，然后获取他们的ID获取人群包
        # 获取任务名称(从策略中获取，首先获取策略表)
        sql_data = self.get_task_status(Strategy_id)
        sql_data_list = []
        sum_task = 0
        for strategy, action in sql_data:
            merged_dict = {
                **{f"strategy_{k}": v for k, v in strategy.__dict__.items()},
                **{f"action_{k}": v for k, v in action.__dict__.items()},
            }
            merged_dict.pop("_sa_instance_state", None)
            # 获取文案
            Senior_Copywriter = self.get_senior_copywriter(merged_dict['action_DetailId'])
            # 临时生成uuid
            get_uuid = self.get_uuid()
            # 临时生成uuid_name
            get_uuid_name = self.get_uuid_name()
            # 获取当前时间加1天
            get_time = self.get_time()
            # 导入 request ,人群包ID
            # 查询人群包是否创建完成
            crowd_pack_data = self.inquire_crowd_pack_with_retry(CrowdPack_id)
            while crowd_pack_data.get('data', {}).get('status', '未知') != 'SYNC_END':
                if crowd_pack_data.get('data', {}).get('status', '未知') in ['SYNC_FAILED', '未知']:
                    logger.info(
                        f"✖ 人群ID {CrowdPack_id},同步失败"
                    )
                    raise f'人群ID {CrowdPack_id},同步失败'
                time.sleep(3)  # 设置三秒延时看同步是否成功
                crowd_pack_data = self.inquire_crowd_pack_with_retry(CrowdPack_id)
            logger.info(
                f"✅ 人群ID {CrowdPack_id},同步成功 data_status:{crowd_pack_data.get('data', {}).get('status', '未知')}"
            )
            data_data = cli.send_task_data(merged_dict, get_uuid, Senior_Copywriter, get_time, CrowdPack_id, get_uuid_name)

            task_id = data_data.get('data', {}).get('taskId', '未知ID')
            sum_task += 1
            # sql_list是所有要发送的
            logger.info(
                f"✅ 任务已创建 任务ID {task_id},创建第{sum_task}条"
            )
            sql_data_list.append(merged_dict)
        return sql_data_list


class WXSubscribeMessageSenderLosingSolution:
    def __init__(self):
        self.pg_conn = PostgresORM()
        self.ck_conn = ClickHouseORM()
        self.strategy_entity = StrategyEntity
        self.content_all_entity = ContentAllEntity
        self.user_segment_entity = UserSegmentEntity
        self.push_sms_record_entity = PushSMSRecordEntity
        self.strategy_action_entity = StrategyActionEntity
        self.wx_subscribe_record_entity = WXSubscribeRecordEntity
        self.strategy_result_table_tag = CKConfig.ck_tag_tbl.value
        self.strategy_result_table_sending = CKConfig.ck_segment_tbl.value
        self.response_status = '0'
        self.action_type_note = '1'
        self.send_type_code = '1'
        self.action_type_enterprise = '5'
        self.myself_action_type = '6'

    # 获取所有不在StrategyActionEntity这个表中的member_id
    def _no_strategy_action_entity_member(self, member_ids):
        try:
            existing_member_ids = [row.member_id for row in self.pg_conn.filter(
                MemberMessageTemplate,
                filters=[MemberMessageTemplate.member_id.in_(member_ids)],
            )]
            logger.info(f'在StrategyActionEntity表中的member_id:{existing_member_ids}')
            # 2. 用集合操作找出差集（原始列表中有但表中没有的 member_id）
            missing_member_ids = list(set(member_ids) - set(existing_member_ids))
            return missing_member_ids
        except Exception as e:
            logger.exception("查询 MemberMessageTemplate 异常: {}", e)
            return []

    # 获取小程序发送失败的member_id
    def _no_send_losing(self, tenant_id, scheduled):
        # 查询所有结果表,拼凑sql语句，通过tenant_id和scheduled还有ResponseStatus!=0来取出所有
        try:
            # 查询发送失败的记录 (ResponseStatus != 0 表示失败)
            failed_records = self.pg_conn.filter(
                self.wx_subscribe_record_entity,
                filters=[
                    self.wx_subscribe_record_entity.TenantId == tenant_id,
                    self.wx_subscribe_record_entity.ScheduleId == scheduled,
                    self.wx_subscribe_record_entity.ResponseStatus != self.response_status
                ]
            )

            # 提取member_id列表
            failed_member_ids = [record.RequestBody for record in failed_records]
            return failed_member_ids
        except Exception as e:
            logger.exception(f"查询发送失败记录异常: {e}")
            return []

    def _get_enc_ids_and_missing_members(self, missing_member_ids, failed_member_ids, strategy_id, send_type):
        """查询CK表获取enc_id，并返回不在CK表中的member_id

        Args:
            missing_member_ids: 不在StrategyActionEntity表中的member_id列表
            failed_member_ids: 发送失败的member_id列表

        Returns:
            tuple: (enc_ids: List[str], missing_in_ck: List[str])
                   enc_ids: 查询到的enc_id列表
                   missing_in_ck: 不在CK表中的member_id列表
        """
        try:
            # 1. 合并两个列表并去重
            combined_member_ids = list(set(missing_member_ids + failed_member_ids))

            if not combined_member_ids:
                return [], []

            # 2. 查询ClickHouse获取存在的member_id和对应的enc_id
            if send_type == self.send_type_code:
                logger.info('平台推送')
                query = f"""
                    SELECT member_id,enc_id
                    FROM {self.strategy_result_table_tag}
                    WHERE member_id IN ({','.join([f"'{mid}'" for mid in combined_member_ids])})
                    AND enc_id IS NOT NULL
                """
            else:
                yesterday_str = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
                query = f"""
                    SELECT mid, enc_id 
                    FROM {self.strategy_result_table_sending}
                    WHERE mid IN ({','.join([f"'{mid}'" for mid in combined_member_ids])})
                    AND list_date = '{yesterday_str}'
                    AND strategy_id = '{strategy_id}'
                    AND enc_id IS NOT NULL
                """

            result = self.ck_conn.execute(query)

            # 3. 提取查询结果
            existing_member_enc_pairs = [(row[0], row[1]) for row in result]
            existing_member_ids = {pair[0] for pair in existing_member_enc_pairs}
            enc_ids = [pair[1] for pair in existing_member_enc_pairs]

            # 4. 计算不在CK表中的member_id
            missing_in_ck = [mid for mid in combined_member_ids if mid not in existing_member_ids]

            return enc_ids, missing_in_ck

        except Exception as e:
            logger.exception(f"从CK查询enc_id异常: {e}")
            return [], []

    def _get_resend_info(self, sch: ScheduleInstanceEntity, enc_ids, missing_in_ck):
        """获取需要重新发送的渠道和文案ID"""
        try:
            # 查询StrategyActionEntity表获取ReissueAction信息
            # 使用 topN=1 来限制只返回一条记录
            records = self.pg_conn.filter(
                self.strategy_action_entity,
                filters=[
                    self.strategy_action_entity.TenantId == sch.TenantId,
                    self.strategy_action_entity.ActionId == sch.ActionId,
                    self.strategy_action_entity.StrategyId == sch.StrategyId,
                    self.strategy_action_entity.ActionType == self.myself_action_type
                ],
                topN=1  # 限制只返回一条记录
            )
            # 从列表中获取第一条记录（如果有的话）
            record = records[0] if records else None

            # 先检查记录是否存在
            if not record:
                logger.info('未找到匹配的StrategyAction记录')
                return {}

            # 获取ReissueAction字符串
            reissue_action_str = getattr(record, 'ReissueAction', None)
            logger.info(f'获取补发信息字符串：{reissue_action_str}')

            # 检查ReissueAction是否存在且有效
            if not reissue_action_str:
                logger.info('ReissueAction为空或不存在')
                return {}

            # 解析JSON字符串
            try:
                reissue_action = json.loads(reissue_action_str)
            except json.JSONDecodeError as e:
                logger.error(f'ReissueAction JSON解析失败: {e}, 原始字符串: {reissue_action_str}')
                return {}

            # 确保解析后是字典类型
            if not isinstance(reissue_action, dict):
                logger.warning(f'解析后的ReissueAction不是字典类型: {type(reissue_action)}')
                return {}

            channels = reissue_action.get('ReissueChannel', [])

            # 检查channels是否有效
            if not channels or not isinstance(channels, list):
                logger.info('ReissueChannel为空或不是列表')
                return {}

            result = {}
            logger.info(f'动态构建发送顺序，渠道列表: {channels}')

            # 按照channels的顺序动态构建result
            for channel in channels:
                channel_str = str(channel)
                if channel_str == str(self.action_type_note):  # 短信
                    result["sms"] = {
                        "member_ids": enc_ids,
                        "template_id": reissue_action.get("NoteCopywriting")
                    }
                    logger.info(f'添加短信渠道: {reissue_action.get("NoteCopywriting")}')

                elif channel_str == str(self.action_type_enterprise):  # 企微
                    result["wechat"] = {
                        "member_ids": missing_in_ck,
                        "template_id": reissue_action.get("WeChatCopywriting")
                    }
                    logger.info(f'添加企微渠道: {reissue_action.get("WeChatCopywriting")}')

            logger.info(f'最终构建的发送结果: {result}')
            return result

        except Exception as e:
            logger.exception(f'查询信息错误: {e}')
            return {}

    def _get_resend_content(self, resend_info):
        """根据重新发送信息获取对应的文案内容（安全版）

        Args:
            resend_info: _get_resend_info返回的字典，包含需要发送的渠道和模板ID
                Example:
                    {
                        "sms": {"member_ids": [...], "template_id": "123"},
                        "wechat": {"member_ids": [...], "template_id": "456"}
                    }
                    或
                    {
                        "wechat": {...},
                        "sms": {...}
                    }

        Returns:
            dict: 包含各渠道文案内容的字典，结构同输入但保持相同顺序
                {
                    "sms": {  # 顺序与输入一致
                        "member_ids": List[str],  # 保证永远是列表（可能为空）
                        "content": Optional[str],
                    },
                    "wechat": {
                        "member_ids": List[str],
                        "content": Optional[str],
                    }
                }
        """
        # 1. 初始化结果结构（保持输入字典的顺序）
        result = {
            channel: {
                "member_ids": channel_info.get("member_ids", []) or [],  # 确保是列表
                "content": None,
                "StrategyId": None  # 新增字段
            }
            for channel, channel_info in resend_info.items()
        }

        try:
            # 2. 安全收集模板ID（跳过None和非字符串值）
            template_ids = [
                str(channel_info["template_id"])
                for channel_info in resend_info.values()
                if isinstance(channel_info.get("template_id"), str)
            ]
            logger.info(f'安全收集模板ID:{template_ids}')
            if not template_ids:
                return result

            # 3. 查询数据库（增加空结果处理）
            contents = self.pg_conn.filter(
                self.content_all_entity,
                filters=[self.content_all_entity.ContentId.in_(template_ids)]
            ) or []  # 确保contents始终是可迭代对象
            logger.info(f"构建内容映射:{contents}")
            # 4. 构建内容映射
            content_map = {}
            for c in contents:
                logger.info(f"循环构建:{c}")
                if hasattr(c, "ContentId") and hasattr(c, "Content"):
                    logger.info(f"ContentId_content,{c.ContentId}:{str(c.Content)}")
                    content_map[str(c.ContentId)] = {
                        'Content': str(c.Content)
                    }
            logger.info(f'content_map:{content_map}')
            # 5. 安全填充结果（按照输入字典的顺序）
            for channel, channel_info in resend_info.items():

                if template_id := channel_info.get("template_id"):
                    if str(template_id) in content_map:
                        result[channel].update({
                            "content": content_map[str(template_id)]["Content"]
                        })

        except Exception as e:
            logger.exception(f"查询文案内容异常: {e}")
            # 发生异常时返回已收集的安全数据
            return result

        return result

    # 获取短信发送失败的人群信息,从PushSMSRecordEntity这个表中获取，获取流程和参数和小程序发送失败的一样
    def _get_sms_failed_members(self, tenant_id, scheduled):
        """获取短信发送失败的member_id列表（与_no_send_losing保持相同设计）

        Returns:
            List[str]: 短信发送失败的member_id列表
        """
        try:
            # 查询发送失败的短信记录 (ResponseStatus != 0 表示失败)
            failed_records = self.pg_conn.filter(
                self.push_sms_record_entity,
                filters=[
                    self.push_sms_record_entity.TenantId == tenant_id,
                    self.push_sms_record_entity.ScheduleId == scheduled,
                    self.push_sms_record_entity.ResponseStatus != self.response_status
                ]
            )

            # 提取member_id列表
            failed_member_ids = []
            for record in failed_records:
                try:
                    # 将字符串解析为真正的列表
                    id_list = ast.literal_eval(record.RequestBody)
                    # 将解析后的列表元素扩展到结果列表中
                    failed_member_ids.extend(id_list)
                except (SyntaxError, ValueError) as e:
                    print(f"解析失败: {record.RequestBody}, 错误: {e}")
            logger.info(f"查询到短信发送失败用户数: {len(failed_member_ids)}")
            return failed_member_ids

        except Exception as e:
            logger.exception(f"查询短信失败记录异常 tenant={tenant_id} scheduled={scheduled}: {e}")
            return []

    # 小程序推送失败，推送企微流程，获取人群包ID
    def _send_wx_1v1(self, ext: StrategyExtEntity):
        strategy = self.pg_conn.get_one(self.strategy_entity, [self.strategy_entity.StrategyId == ext.StrategyId])
        if not strategy:
            logger.warning("StrategyId=%s 不存在，跳过", ext.StrategyId)
            return None
        group = self.pg_conn.get_one(
            self.user_segment_entity,
            [
                self.user_segment_entity.Sync3Party == 1,
                self.user_segment_entity.IsDelete == 0,
                self.user_segment_entity.SegmentId == strategy.SegmentId,
            ],
        )
        if not group:
            logger.warning("SegmentId=%s 未同步或已删除，跳过", strategy.SegmentId)
            return None
        return group.CrowdPackId

    def send_solution(self, member_ids, send_note, send_wx, sch: ScheduleInstanceEntity, ext: StrategyExtEntity, ):
        """执行补发解决方案

        根据渠道优先级执行：
        1. 如果短信优先：先发送全部短信，然后对短信发送失败的用户尝试发送企微1v1
        2. 如果企微优先：先发送企微1v1，然后对不在企微发送范围内的用户发送短信

        Args:
            member_ids: 需要处理的用户ID列表
            send_note: 发送短信函数
            send_wx: 发送wx函数
            sch: 调度实例实体
            ext: 策略扩展实体

        Returns:
            dict: 包含最终发送方案的数据结构
        """
        # 获取补发配置信息
        resend_info = self._get_resend_info(sch, [], [])
        if not resend_info:
            return {}

        # 获取渠道发送顺序
        channels_order = list(resend_info.keys())
        is_sms_first = channels_order[0] == "sms"

        # 获取没有发送小程序的ID
        missing_member_ids = self._no_strategy_action_entity_member(member_ids)
        # 获取发送小程序失败的人
        failed_member_ids = self._no_send_losing(sch.TenantId, sch.ScheduleId)

        # 合并需要处理的用户ID
        all_member_ids = list(set(missing_member_ids + failed_member_ids))

        # 初始化最终发送方案
        send_data_content = {
            "sms": {"member_ids": [], "content": None, "StrategyId": None},
            "wechat": {"member_ids": [], "content": None, "StrategyId": None}
        }

        # 获取文案内容模板
        content_template = self._get_resend_content(resend_info)
        logger.info(f'是否优先发送短信:{is_sms_first}')
        logger.info(f'发送失败人群ID,{all_member_ids}')
        if is_sms_first:
            # 短信优先模式
            # 1. 先尝试发送所有用户的短信

            send_data_content["sms"] = {
                "member_ids": all_member_ids,
                "content": content_template.get("sms", {}).get("content"),
                "StrategyId": sch.StrategyId,
            }
            # 发送短信
            send_note(send_data_content["sms"])
            # 2. 获取短信发送失败的用户
            sms_failed_member_ids = self._get_sms_failed_members(sch.TenantId, sch.ScheduleId)
            enc_ids, missing_in_ck = self._get_enc_ids_and_missing_members(sms_failed_member_ids, [], sch.StrategyId,
                                                                           sch.SendType)
            # 3. 对短信发送失败的用户尝试发送企微1v1
            if missing_in_ck and "wechat" in resend_info:
                crowd_pack_id = self._send_wx_1v1(ext)
                if crowd_pack_id:
                    send_data_content["wechat"] = {
                        "member_ids": enc_ids,
                        "content": content_template.get("wechat", {}).get("content"),
                        "StrategyId": sch.StrategyId,
                        "CrowdPackId": crowd_pack_id
                    }
                logger.info(f'发送企微信息:{send_data_content["wechat"]}')
                send_wx(send_data_content["wechat"])
        else:
            # 企微优先模式
            # 1. 先尝试发送企微1v1
            crowd_pack_id = self._send_wx_1v1(ext)
            enc_ids, missing_in_ck = self._get_enc_ids_and_missing_members(all_member_ids, [], sch.StrategyId,
                                                                           sch.SendType)
            if crowd_pack_id and "wechat" in resend_info:
                # 获取可以发送企微的用户（这里简化处理，实际应根据人群包过滤）

                send_data_content["wechat"] = {
                    "member_ids": enc_ids,  # 这里应该是企微可发送的用户，简化处理
                    "content": content_template.get("wechat", {}).get("content"),
                    "StrategyId": sch.StrategyId,
                    "CrowdPackId": crowd_pack_id
                }
                send_wx(send_data_content["wechat"])
            else:
                missing_in_ck = all_member_ids
            # 2. 对不能发送企微的用户发送短信
            if missing_in_ck and "sms" in resend_info:
                send_data_content["sms"] = {
                    "member_ids": missing_in_ck,
                    "content": content_template.get("sms", {}).get("content"),
                    "StrategyId": sch.StrategyId,
                }
                send_note(send_data_content["sms"])

        # 清理空渠道
        for channel in list(send_data_content.keys()):
            if not send_data_content[channel]["member_ids"]:
                send_data_content.pop(channel)

        return send_data_content
