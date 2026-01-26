# import json
# import logging
# from lib.db.clickhouse_orm import ClickHouseORM
# from lib.db.pg_orm import postgres_utils
# from models.entity.strategy.strategy_entity import StrategyEntity
# from models.entity.strategy.strategy_action_entity import StrategyActionEntity
# from models.entity.content.content_entity import ContentEntity
# from lib.constants import CKConfig, TaskType, SegmentCalcType, SegmentType
# from models.entity.tenant.tenant_entity import TenantEntity
# import pandas as pd

# from loguru import logger
# import time


# class MessageGenUtils:
#     def __init__(self):
#         self.conn = postgres_utils
#         self.ck_db = ClickHouseORM()
#         self.ck_segment_tbl = CKConfig.ck_segment_tbl.value
#         self.retry_cnt =3


#     def get_strategy(self, tenant_id, strategy_id):
#         filters = [
#             StrategyEntity.StrategyId == strategy_id,
#             StrategyEntity.TenantId == tenant_id
#         ]
#         strategy = self.conn.filter(StrategyEntity, filters)
#         return strategy[0] if strategy else None
#     def get_ckdbname(self, tenant_id):
#         """
#         Retrieves the ClickHouse database name based on the tenant ID.
#         This method fetches the tenant entity from the database and returns the ClickHouse database name.
#         Args:
#             tenant_id (str): The ID of the tenant.
#         Returns:
#             str: The ClickHouse database name if found, otherwise None.
#         Raises:
#             None:This method does not raise any exceptions but logs an error if the tenant is not
#         """
#         filters = [
#             TenantEntity.TenantId == tenant_id
#         ]
#         strategy = self.conn.filter(TenantEntity, filters)
#         return strategy[0].CkDb if strategy else None

#     def get_actiontype_col(self, action_type):
#         action_type = str(action_type)
#         if action_type == TaskType.sms.value:
#             return 'if_sms'
#         if action_type == TaskType.email.value:
#             return 'if_email'
#         if action_type == TaskType.app.value:
#             return 'if_app'
#         if action_type == TaskType.rgm.value:
#             return 'if_rgm'
#         if action_type == TaskType.qywx.value:
#             return 'if_wx'
#         else:
#             logger.error(f"task type {action_type} is not supported")
#             return None

#     def get_segment_users(self, strategy_id,action_type,dt,ck_dbname):
#         action_col_name = self.get_actiontype_col(action_type)
#         # get task id based on sql condition and table name
#         query = """select mid,strategy_id,coupon_id,list_date from {ck_dbname}.{ck_tbl} where 
#         list_date >= '{dt}' and
#         strategy_id = '{strategy_id}'
#         and {action_col_name} = 1
        
#         """.format(ck_tbl=self.ck_segment_tbl,
#                     ck_dbname=ck_dbname,
#                     action_col_name=action_col_name,
#                     strategy_id=strategy_id,
#                     dt=dt)
#         print(query)
#         id_lst = []
#         for i in range(self.retry_cnt):
#             try:
#                 id_lst = self.ck_db.execute(query)
#                 break
#             except Exception as e:
#                 logger.error(f"query {query} error: {e}")
#                 time.sleep(i)

#         return id_lst

#     def get_content(self, tenant_id, action_id):
#         """
#         Retrieves the content entity based on the tenant ID and action ID.
#         This method determines the type of content entity (SMS or Email) based on the task type
#         and fetches the corresponding content entity from the database.
#         Args:
#             tenant_id (str): The ID of the tenant.
#             action_id (str): The ID of the action.
#         Returns:
#             object: The content entity object if found, otherwise None.
#         Raises:
#             None: This method does not raise any exceptions but logs an error if the task type is unsupported.
#         Notes:
#             - The method uses `self.tasktype.name` to determine the type of task.
#             - Logs an error if the task type is not supported.
#             - Returns None if no matching action or content is found.
#         """

#         action_filters = [
#             StrategyActionEntity.ActionId == action_id,
#             StrategyActionEntity.TenantId == tenant_id,
#             StrategyActionEntity.Status == 1
#         ]
#         action = self.conn.filter(StrategyActionEntity, action_filters)
#         if len(action)==0:
#             logger.warning(f'there is no active action entity for the action_id {action_id}')
#             return None
#         content_filters = [
#             ContentEntity.ContentId == action[0].DetailId,
#             ContentEntity.TenantId == tenant_id
#         ]
#         content = self.conn.filter(ContentEntity, content_filters)
#         return content[0] if content else None
    
#     def get_message(self, schedule_entity_json,dt):
#         tenant_id = schedule_entity_json['TenantId']
#         action_type = schedule_entity_json['ActionType']
#         strategy_id = schedule_entity_json['StrategyId']
#         action_id = schedule_entity_json['ActionId']
#         schedule_id = schedule_entity_json['ScheduleId']
#         content = self.get_content(tenant_id, action_id)
#         if content is None:
#             logger.warning(f'there is no content for the action_id {action_id}')
#             return [],None,None
#         # get userset
#         # get SegmentId from StrategyEntity
#         strategy = self.get_strategy(tenant_id, strategy_id)
#         if strategy is None:
#             logger.warning(f'there is no strategy entity for the strategy_id {strategy_id}')
#             return [],None,None
#         elif strategy.Status == 0:
#             logger.warning(f'the strategy entity for the strategy_id {strategy_id} is inactive')
#             return [],None,None
#         ck_dbname = self.get_ckdbname(strategy.TenantId)
#         user_ids = self.get_segment_users(strategy_id, action_type, dt,ck_dbname)
#         user_cnt = len(user_ids)
#         if user_cnt==0: 
#             logger.warning(f'there is no user id for this schedule {schedule_id}')
#             return [],None,None
#         logger.info(f'Found {user_cnt} user_ids for this schedule {schedule_id}')
#         logger.info(f'content: {content.as_dict()}')
#         return user_ids,content,strategy.ScheduleType
        
