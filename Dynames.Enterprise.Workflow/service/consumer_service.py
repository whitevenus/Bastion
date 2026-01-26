# import json
# import logging
# from lib.db.clickhouse_orm import ClickHouseORM
# from lib.utils.date_util import DateUtils
# from lib.utils.id_util import IDUtils
# from models.entity.push_record.push_record_entity import PushSMSRecordEntity, PushEmailRecordEntity,PushAPPRecordEntity, PushRGMRecordEntity, PushWXRecordEntity
# from lib.utils.sending_util import SMSUtils, AppUtils,RGMUtils,WXUtils
# from datetime import datetime
# from lib.db.pg_orm import postgres_utils
# from models.entity.strategy.schedule_instance_entity import ScheduleInstanceEntity
# from lib.constants import CKConfig, TaskType
# from models.input.sending_input import SendingBatchRequest
# import pytz
# from lib.config import default_timezone,sms_config,app_prd_config

# import random
# from service.message_gen import MessageGenUtils

# from loguru import logger
# import pandas as pd
# from lib.constants import scheduleStatus



# class taskConsumer:
#     def __init__(self, batch_size=100, test:bool =True):
#         logger.info("init taskConsumer start")
#         self.conn = postgres_utils
#         self.batch_size = batch_size
#         self.test = test
#         logger.info("init MessageGenUtils start")
#         self.message_gen_util = MessageGenUtils()
#         logger.info("init taskConsumer SMSUtils")
#         self.sms_service = SMSUtils(**sms_config)
#         logger.info("init taskConsumer AppUtils")
#         self.app_service = AppUtils(app_prd_config)
#         logger.info("init taskConsumer RGMUtils")
#         self.rgm_service = RGMUtils('rgm_url')
#         logger.info("init taskConsumer WXUtils")
#         self.qywx_service = WXUtils('wxbd4b1924bbc9595a')
#         logger.info("init taskConsumer end")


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

#     def run_send(self, action_type,user_ids,coupon_id, content, schedule_entity_json):
#         if action_type == TaskType.sms.value:
#             sending_service = self.sms_service
#             push_record_entity = PushSMSRecordEntity
#             action_name = TaskType.sms.name
#         elif action_type == TaskType.app.value:
#             sending_service = self.app_service
#             push_record_entity = PushAPPRecordEntity
#             action_name = TaskType.app.name
#         elif action_type == TaskType.rgm.value:
#             sending_service = self.rgm_service
#             push_record_entity = PushRGMRecordEntity
#             action_name = TaskType.rgm.name
#         elif action_type == TaskType.qywx.value:
#             sending_service = self.qywx_service
#             push_record_entity = PushWXRecordEntity
#             action_name = TaskType.qywx.name
#         else:
#             logger.error(f"Unknown action type {action_name}")
#             return None
#         length = len(user_ids)
#         for i in range(0, length, self.batch_size):
#             batch = user_ids[i:i + self.batch_size]
#             push_record_id = IDUtils(datacenter_id=10).generate()
#             logger.info(f"Sending {action_type} to {len(batch)}")
#             batch_data = SendingBatchRequest(
#                 UserList=batch,
#                 Content=content.Content,
#                 ContentId=content.ContentId,
#                 CouponId = coupon_id,
#                 ScheduleId=schedule_entity_json['ScheduleId']
#             )
#             if self.test:
#                 result = {'response_status': 'test', 'response_body': {'MessageID': 'test12345'}}  # Mocked response for testing
#             else:
#                 result = sending_service.send_batch(batch_data)
#             logger.info(f"Result is {result}")
#             if isinstance(result, list):
#                 logger.info(f"Recording push {action_name} results")
#                 for i,res_ in enumerate(result):
#                     request_body = json.dumps({'memberId': batch[i], 'content': content, 'couponId': coupon_id})
#                     push_record = push_record_entity(
#                         TenantId=schedule_entity_json.get('TenantId'),
#                         ScheduleId=schedule_entity_json.get('ScheduleId'),
#                         Status=res_['status'],
#                         ResponseStatus=res_.get('response_body',{}).get('status',None),
#                         ResponseBody=str(res_.get('response_body')),
#                         PushRecordId=push_record_id+i,
#                         CreatedAt=DateUtils().new_to_yyyy_mm_ddhhmmss(),
#                         QueueBody=request_body
#                     )
#                     self.conn.insert(push_record)
#             else:
#                 logger.info(f"Recording push {action_name} results")
#                 push_record = push_record_entity(
#                     TenantId=schedule_entity_json.get('TenantId'),
#                     ScheduleId=schedule_entity_json.get('ScheduleId'),
#                     Status=1,
#                     ResponseStatus=result.get('status',None),
#                     ResponseBody=str(result.get('response_body')),
#                     PushRecordId=push_record_id,
#                     CreatedAt=DateUtils().new_to_yyyy_mm_ddhhmmss(),
#                     QueueBody=json.dumps(batch_data.dict())
#                 )
#                 self.conn.insert(push_record)
#                 logger.info("Push email record inserted")


    
#     def consume_queue(self, schedule_entity:ScheduleInstanceEntity,dt):
#         """
#         Processes a queue message, retrieves user IDs and content, and sends SMS or email based on the task type.
        
#         Args:
#             jsonBody (dict): The JSON body containing schedule and message details.
#         """
#         logger.info("Processing queue")
#         logger.info("jsonBody in consume queue function: %s", schedule_entity.as_dict())
#         schedule_entity_json = schedule_entity.as_dict()
#         logger.info("schedule_entity_json: %s", schedule_entity_json)
#         action_type = str(schedule_entity_json['ActionType'])
#         # Generate message content and user IDs
#         user_ids, content, schedule_type = self.message_gen_util.get_message(schedule_entity_json,dt)
#         logger.info("user_ids: %s", user_ids)
#         logger.info("content: %s", content)
#         # Check if content or user IDs are empty
#         if not content or not user_ids:

#             logger.info(f"No content or user IDs for schedule {schedule_entity_json['ScheduleId']}")
#             self.update_schedule_status(schedule_entity_json['ScheduleId'], scheduleStatus.exception.value,trigger=False)
#             return
#         user_df = pd.DataFrame(user_ids,columns=['mid','strategy_id','coupon_id','list_date'])
#         logger.info(f"Found {len(user_ids)} user IDs for schedule {schedule_entity_json['ScheduleId']}")
#         for coupon_id,group_df in user_df.groupby('coupon_id'):
#             logger.info(f"Processing coupon_id {coupon_id} with {len(group_df)} users")
#             group_user_ids = group_df['mid'].tolist()
#             self.run_send(action_type,group_user_ids,coupon_id, content, schedule_entity_json)
#         self.update_schedule_status(schedule_entity_json['ScheduleId'], scheduleStatus.completed.value,trigger=False)
#         logger.info("Finished processing queue")