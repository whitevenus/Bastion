# from datetime import datetime, timedelta
# from lib.db.pg_orm import postgres_utils
# from models.entity.strategy.schedule_instance_entity import ScheduleInstanceEntity
# from lib.constants import  TaskType
# import traceback
# import time

# from service.consumer_service import taskConsumer
# from concurrent.futures import ThreadPoolExecutor
# from lib.config import iftest
# from models.entity.tenant.tenant_entity import TenantEntity
# import pytz
# from lib.config import default_timezone,local_timezone
# from lib.constants import scheduleStatus
# from sqlalchemy import text, and_

# from loguru import logger


# class taskProducer: 
#     def __init__(self, minutes=5,topN=1,test =True):
#         logger.info("init taskProducer start")
#         self.conn = postgres_utils
#         self.minutes = minutes
#         self.topN=topN
#         self.consumer = taskConsumer( batch_size=100, test =test)
#         logger.info("init taskProducer success")


#     from datetime import datetime, timedelta
#     import pytz
#     from sqlalchemy import text
#     from sqlalchemy import and_, func
    

#     def get_schedules_within_time_range(self):
#         tz_local = pytz.timezone(local_timezone)          # e.g. "Asia/Kuala_Lumpur"
#         now_local = datetime.now(tz_local)

#         start_local = now_local - timedelta(minutes=self.minutes)
#         end_local   = now_local + timedelta(minutes=self.minutes)

#         try:
#             with self.conn.Session() as session:
#                 # timezone(:tz, col) 会把 timestamptz → 指定时区的 timestamp
             

#                 q = (
#                     session.query(ScheduleInstanceEntity)
#                     .filter(
#                         and_(
#                             ScheduleInstanceEntity.Status == 1, ScheduleInstanceEntity.TargetTime.between(start_local, end_local))
#                         )
#                     .order_by(ScheduleInstanceEntity.TargetTime)
#                     .limit(self.topN)
#                 )

#                 result = q.all()

#                 # —— 日志（loguru 的 {} 占位符）——
#                 logger.info(
#                     "筛选 ⇒ Status=1 且 TargetTime (本地) ∈ [{} , {}]；当前本地 {} (±{} 分)",
#                     start_local.isoformat(timespec="seconds"),
#                     end_local.isoformat(timespec="seconds"),
#                     now_local.isoformat(timespec="seconds"),
#                     self.minutes,
#                 )
#                 logger.info(
#                     "执行 SQL => {}",
#                     str(
#                         q.statement.compile(
#                             dialect=self.conn.engine.dialect,
#                             compile_kwargs={"literal_binds": True},
#                         )
#                     ),
#                 )
#                 return result
#         except Exception as e:
#             logger.error("拉取 Schedule 失败: {}", e)
#             return []





#     def update_schedule_status(self, schedule_id, status, trigger=True):
#         """
#         Updates the status of a schedule in the database.

#         Args:
#             schedule_id (int): The ID of the schedule.
#             status (int): The new status to set.
#             trigger (bool): Whether to update the trigger time or finish time.

#         Returns:
#             bool: True if the update was successful, False otherwise.
#         """
#         filters = [ScheduleInstanceEntity.ScheduleId == schedule_id]
#         res = self.conn.get_one(ScheduleInstanceEntity, filters)
#         if res:
#             res.Status = status
#             if trigger:
#                 res.TriggerTime = datetime.now(pytz.timezone(default_timezone))
#             else:
#                 res.FinishTime = datetime.now(pytz.timezone(default_timezone))
#             self.conn.update(res)
#             logger.info(f"Updated schedule status to {status}")
#             return True
#         else:
#             logger.info(f"Schedule id {schedule_id} not found")
#             return False

#     def get_lastday(self):
#         dt = datetime.now() - timedelta(days=1)
#         return dt.strftime('%Y-%m-%d')

#     def get_task_and_send(self, dt: str | None = None):
#         """
#         拉取即将到点的 ScheduleInstance 并并发发送给 consumer。
#         - 修复：限制线程数，防止大量任务时创建过多线程。
#         """
#         if dt is None:
#             dt = self.get_lastday()
#         logger.info(f"get_task_and_send with dt {dt}")

#         def process_schedule(schedule_entity: ScheduleInstanceEntity):
#             schedule_id = schedule_entity.ScheduleId
#             try:
#                 # 置为 in-progress
#                 self.update_schedule_status(schedule_id, scheduleStatus.inprogress.value)
#                 self.consumer.consume_queue(schedule_entity, dt)
#             except Exception as e:
#                 logger.error(f'Error in consume_queue: {e}')
#                 traceback.print_exc()
#                 self.update_schedule_status(
#                     schedule_id,
#                     scheduleStatus.failed.value,
#                     trigger=False
#                 )

#         schedules = self.get_schedules_within_time_range()
#         schedule_cnt = len(schedules)
#         logger.info(f'Found {schedule_cnt} schedules to preprocess')

#         for item in schedules:
#             process_schedule(item)


#         # if schedule_cnt > 0:
#         #     # 限流：最大 32 个并发线程，可按需要调整
#         #     max_threads = min(32, schedule_cnt)
#         #     with ThreadPoolExecutor(max_workers=max_threads) as executor:
#         #         executor.map(process_schedule, schedules)

#         #     logger.info('Finished processing schedules')
