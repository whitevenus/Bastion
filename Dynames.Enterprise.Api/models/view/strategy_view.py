from pydantic import BaseModel

# from typing import List
from typing import Optional, List
from datetime import datetime, date, time
from typing import Dict,Any
from lib.utils.date_util import DateUtils
import json
from models.entity.strategy.strategy_entity import StrategyEntity
from models.entity.strategy.strategy_action_entity import StrategyActionEntity
from models.entity.strategy.strategy_ext_entity import StrategyExtEntity
from typing import Dict, Any

from models.entity.user_entity import UserEntity


# from dataclasses import dataclass


# class StrategyExtView(BaseModel):
#     strategy_id :int=0
#     constraint:str=None
#     coupon_id:str=None
#     insert_into_avoid_table:int=0
#     exclude_from_avoid_table:int=0
#     priority_adjustment: str = None
#     priority_rank : int = 0
#     strategy_tracking_period:int = 0
#     insertIntoAvoidTable:int = 1
#     excludeFromAvoidTable: int = 1
#     deduplicate_with_other_strategy: int = 1
#     daily_sms_limit: int = 1
#     itemRecall: int = 1
#     ifApp: int = 0
#     ifSms: int = 0
#     ifRgm: int = 0
#     ifWx: int = 0
#     ifEmail: int= 0
#     ifMiniprogram: int = 0

#     @classmethod
#     def toViewObj(cls, entity: StrategyExtEntity):
#         return cls(
#             strategy_id=entity.StrategyId,
#             constraint=entity.Constraint,
#             coupon_id=str(entity.CouponId) if entity.CouponId else None,
#             insert_into_avoid_table=entity.InsertIntoAvoidTable,
#             exclude_from_avoid_table=entity.ExcludeFromAvoidTable,
#             priority_adjustment=entity.PriorityAdjustment,
#             priority_rank=entity.PriorityRank,
#             strategy_tracking_period=entity.StrategyTrackingPeriod,
#             insertIntoAvoidTable=entity.InsertIntoAvoidTable,
#             excludeFromAvoidTable=entity.ExcludeFromAvoidTable,
#             deduplicate_with_other_strategy=entity.DeduplicateWithOtherStrategy,
#             daily_sms_limit=entity.DailySmsLimit,
#             itemRecall=entity.ItemRecall,
#             ifApp=entity.IfApp,
#             ifSms=entity.IfSms,
#             ifRgm=entity.IfRgm,
#             ifWx=entity.IfWx,
#             ifEmail=entity.IfEmail,
#             ifMiniprogram=entity.IfMiniprogram
#         )

# @dataclass
class StrategyListView(BaseModel):
    id: int
    strategy_id: str
    strategy_name: str
    time_zone: Optional[str] = None
    StrategyTypeId: Optional[int] = None
    expiry_start_date: str
    expiry_end_date: str
    strategy_type: Optional[str] = None
    repeat: str = None
    schedule_value: Optional[str] =None
    segment_id: Optional[str] = None
    user_total_count: Optional[int] = None
    priority_rank: Optional[int] = None
    status: Optional[int] = None
    created_user_id: str
    updated_user_id: Optional[str] = None
    created_user_name: Optional[str] = None
    updated_user_name: Optional[str] = None
    updated_time: Optional[str] =None
    created_time: Optional[str] = None
 
    strategyActionList: Optional[List] = None
    strategy_status: Optional[str] = None

    constraint:Optional[str] = None
    coupon_id: Optional[str] = None
    insert_into_avoid_table:int=0
    exclude_from_avoid_table:int=0
    priority_adjustment: str = None
    strategy_tracking_period:int = 0
    control_rate: float = 0.0
    deduplicate_with_other_strategy: int = 1
    daily_sms_limit: int = 1
    item_recall: int = 1
    ifApp: int = 0
    ifSms: int = 0
    ifRgm: int = 0
    ifWx: int = 0
    ifEmail: int= 0
    ifMiniprogram: int = 0
    ReceiveMode: int = 0
          
    @classmethod
    def toViewObj(cls, entity: StrategyEntity,extEnt: StrategyExtEntity):
       
        str_now = DateUtils.new_to_yyyy_mm_ddhhmmss()
        expiry_start_date = DateUtils.convert_to_yyyy_mm_dd(entity.StartDate)
        expiry_end_date = DateUtils.convert_to_yyyy_mm_dd(entity.EndDate)
        if '-' in entity.ScheduleType:
            strategy_type,repeat = entity.ScheduleType.split('-')
        else:
            strategy_type = entity.ScheduleType
            repeat = ''
        return cls(
            id=entity.Id,
            strategy_id=str(entity.StrategyId),
            strategy_name=entity.StrategyName,
            time_zone = entity.TimeZone,
            StrategyTypeId = entity.StrategyTypeId,
            expiry_start_date=expiry_start_date,
            expiry_end_date=expiry_end_date,
            strategy_type = strategy_type,
            repeat=repeat,
            schedule_value = entity.ScheduleValue,
            segment_id=str(entity.SegmentId),
            user_total_count=0,
            priority_rank =extEnt.PriorityRank if extEnt else 0,
            status=entity.Status,
            created_user_id=str(entity.CreatedUserId),
            created_user_name=None, # entity.CreatedUserName,
            created_time=DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.CreatedAt),
            updated_user_id=str(entity.UpdatedUserId),
            updated_user_name=None,
            update_time=DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.UpdatedAt) if entity.UpdatedAt else None,
            strategyActionList=None,
            strategy_status=None,

          
            constraint               = extEnt.Constraint                if extEnt else None,
            coupon_id                = str(extEnt.CouponId)             if extEnt and extEnt.CouponId else None,
            insert_into_avoid_table  = extEnt.InsertIntoAvoidTable      if extEnt else False,
            exclude_from_avoid_table = extEnt.ExcludeFromAvoidTable     if extEnt else False,
            priority_adjustment      = str(extEnt.PriorityAdjustment)        if extEnt else '',
            strategy_tracking_period = extEnt.StrategyTrackingPeriod    if extEnt else 0,
            control_rate             = extEnt.ControlRate               if extEnt else 0,
            deduplicate_with_other_strategy = extEnt.DeduplicateWithOtherStrategy if extEnt else 0,
            daily_sms_limit          = extEnt.DailySmsLimit             if extEnt else 0,
            item_recall              = extEnt.ItemRecall                if extEnt else 0,
            ifApp                    = extEnt.IfApp                     if extEnt else 0,
            ifSms                    = extEnt.IfSms                     if extEnt else 0,
            ifRgm                    = extEnt.IfRgm                     if extEnt else 0,
            ifWx                     = extEnt.IfWx                      if extEnt else 0,
            ifEmail                  = extEnt.IfEmail                   if extEnt else 0,
            ifMiniprogram            = extEnt.IfMiniprogram             if extEnt else 0,
            ReceiveMode              = extEnt.ReceiveMode               if extEnt else 0,
            
            # homologous_coupon_id     = extEnt.homologous_coupon_id     if extEnt else None,
            # parent_startegy_id       = extEnt.parent_startegy_id       if extEnt else None,
        )
    
    @classmethod
    def toExtView(cls, entity: StrategyExtEntity):
        return cls(
          
            constraint=entity.Constraint,
            coupon_id=str(entity.CouponId) if entity.CouponId else None,
            insert_into_avoid_table=entity.InsertIntoAvoidTable,
            exclude_from_avoid_table=entity.ExcludeFromAvoidTable,
            priority_adjustment=entity.PriorityAdjustment,
            
            strategy_tracking_period=entity.StrategyTrackingPeriod,
            insertIntoAvoidTable=entity.InsertIntoAvoidTable,
            excludeFromAvoidTable=entity.ExcludeFromAvoidTable,
            deduplicate_with_other_strategy=entity.DeduplicateWithOtherStrategy,
            daily_sms_limit=entity.DailySmsLimit,
            itemRecall=entity.ItemRecall,
            ifApp=entity.IfApp,
            ifSms=entity.IfSms,
            ifRgm=entity.IfRgm,
            ifWx=entity.IfWx,
            ifEmail=entity.IfEmail,
            ifMiniprogram=entity.IfMiniprogram,
            parent_startegy_id=entity.parent_startegy_id,
            homologous_coupon_id=entity.homologous_coupon_id,

        )


class StrategyActionView(BaseModel):
    id: int
    tenantId: str
    strategy_id: str
    action_type: int
    action_name: str
    channel_name: Optional[str] = None
    content_type: str
    detail_id: str
    detail_name: Optional[str] = None
    push_time: str
    status: int
    coupon_id:Optional[List[str]] = None
    coupon_backup:Optional[str] = None
    create_user_id: int
    created_user_name: Optional[str] = None
    create_time: str
    ReissueChannel: Optional[List[str]] = None
    WeChatCopywriting: Optional[str] = None
    NoteCopywriting: Optional[str] = None
    send_type: Optional[str] = None  # 新增字段，用于表示发送类型
    BindEnterpriseWeChatId: Optional[List[int]] = None  # 绑定企微ID列表，从策略表获取
                   

    @classmethod
    def toViewList(cls, entity_list: List["StrategyActionEntity"], strategy_bind_wechat_map: Optional[Dict[int, str]] = None):
        action_view_list = []

        for entity in entity_list:
            # 1) 解析 Coupons
            coupon_id: Optional[List[str]] = None
            coupon_backup: Optional[str] = None
            try:
                if getattr(entity, "Coupons", None):
                    slot = json.loads(entity.Coupons)
                    coupon_id = slot.get("couponList")
                    coupon_backup = slot.get("backupList")
            except (TypeError, ValueError):
                # Coupons 为空或 JSON 解析失败时忽略
                pass

            # 2) 从策略表获取 BindEnterpriseWeChatId
            bind_enterprise_wechat_id: Optional[List[int]] = None
            if strategy_bind_wechat_map:
                strategy_id = int(entity.StrategyId) if entity.StrategyId else None
                if strategy_id and strategy_id in strategy_bind_wechat_map:
                    bind_wechat_str = strategy_bind_wechat_map[strategy_id]
                    if bind_wechat_str:
                        # 将逗号分隔的字符串转换为整数列表
                        try:
                            bind_enterprise_wechat_id = [int(id.strip()) for id in bind_wechat_str.split(',') if id.strip()]
                        except (ValueError, TypeError):
                            bind_enterprise_wechat_id = None
                # 兼容字符串类型的键
                elif entity.StrategyId and str(entity.StrategyId) in strategy_bind_wechat_map:
                    bind_wechat_str = strategy_bind_wechat_map[str(entity.StrategyId)]
                    if bind_wechat_str:
                        # 将逗号分隔的字符串转换为整数列表
                        try:
                            bind_enterprise_wechat_id = [int(id.strip()) for id in bind_wechat_str.split(',') if id.strip()]
                        except (ValueError, TypeError):
                            bind_enterprise_wechat_id = None

            # 3) 组装返回视图对象
            create_at = DateUtils.convert_to_yyyy_mm_dd(entity.CreatedAt)
            # 将 ActionType 从字符串转换为整数
            action_type_int = int(entity.ActionType) if entity.ActionType and str(entity.ActionType).strip() else 0
            action_view = StrategyActionView(
                id=entity.Id,
                tenantId=entity.TenantId,
                strategy_id=str(entity.StrategyId),
                action_type=action_type_int,
                action_name=entity.ActionName,
                content_type=entity.ContentType,
                channel_name=entity.ChannelName,
                detail_id=str(entity.DetailId),
                detail_name=entity.DetailName,
                push_time=entity.PushTime,
                status=entity.Status if entity.Status is not None else 0,
                coupon_id=coupon_id,           # ← 填充 couponList
                coupon_backup=coupon_backup,   # ← 填充 backupList
                create_user_id=entity.CreatedUserId,
                created_user_name=None,
                create_time=create_at,
                ReissueChannel = json.loads(entity.ReissueAction).get('ReissueChannel') if entity.ReissueAction else None,
                WeChatCopywriting= json.loads(entity.ReissueAction).get('WeChatCopywriting') if entity.ReissueAction else None,
                NoteCopywriting= json.loads(entity.ReissueAction).get('NoteCopywriting') if entity.ReissueAction else None,
                send_type = entity.SendType if entity.SendType else '2', # ← 填充 send_type
                BindEnterpriseWeChatId=bind_enterprise_wechat_id  # ← 填充 BindEnterpriseWeChatId
            )
            action_view_list.append(action_view)

        return action_view_list
    
    @classmethod
    def toViewObj(cls, entity: "StrategyActionEntity"):
        # 1) 解析 Coupons
        coupon_id: Optional[List[str]] = None
        coupon_backup: Optional[str] = None
        try:
            if getattr(entity, "Coupons", None):
                slot = json.loads(entity.Coupons)
                coupon_id = slot.get("couponList")
                coupon_backup = slot.get("backupList")
        except (TypeError, ValueError):
            pass  # 解析失败时忽略，不影响其他字段

        # 2) 构造单条视图对象
        create_at = DateUtils.convert_to_yyyy_mm_dd(entity.CreatedAt)
        # 将 ActionType 从字符串转换为整数
        action_type_int = int(entity.ActionType) if entity.ActionType and str(entity.ActionType).strip() else 0
        return cls(
            id=entity.Id,
            tenantId=entity.TenantId,
            strategy_id=str(entity.StrategyId),
            action_type=action_type_int,
            action_name=entity.ActionName,
            content_type=entity.ContentType,
            detail_id=str(entity.DetailId),
            detail_name=entity.DetailName,
            channel_name=entity.ChannelName,
            event_principle_info={},          # 原样保留
            push_time=entity.PushTime,
            status=entity.Status if entity.Status is not None else 0,
            coupon_id=coupon_id,              # ← 新增
            coupon_backup=coupon_backup,      # ← 新增
            create_user_id=entity.CreatedUserId,
            create_time=create_at,
        )
    
class StrategyTypeView(BaseModel):
    id:Optional[int]=0
    title:Optional[str]=None
    level:Optional[str]=None
    parent_id:Optional[str]=None
    children : Optional[List] = []


    
    
  