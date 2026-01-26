from pydantic import BaseModel
# from typing import List
from typing import Optional,List
from models.entity.user_segment import UserSegmentEntity
from models.entity.user_entity import UserEntity
from datetime import date
# from dataclasses import dataclass

class BaseConfig(BaseModel):
    class Config:
        from_attributes = True

class SegmentListView(BaseConfig):
    tenant_id :str  
    create_user_id :int 
    created_user_name :str
    group_id:int 
    group_name :str 
    group_type:str 
    create_time: str|None = None
    update_time: str|None = None 
    is_disabled: str|None = None 
    user_count :str|None = None 
    filter_group: str|None = None
    tag_cnd: str|None = None 
    calc_type: int|None = None 
    info_type: str|None = None 
    sync3party: str|None = None
    status: str|None = None


    @classmethod
    def from_entity(cls, user_entity:UserEntity,user_segment_entity:UserSegmentEntity):
        return cls(
            tenant_id=user_segment_entity.TenantId,
            create_user_id=user_segment_entity.CreatedUserId,
            created_user_name=user_entity.UserName,
            group_id=user_segment_entity.SegmentId,
            group_name=user_segment_entity.SegmentName,
            group_type=user_segment_entity.SegmentType,
            create_time=user_segment_entity.CreatedAt.strftime("%Y-%m-%d %H:%M:%S") if user_segment_entity.CreatedAt else None,
            update_time=user_segment_entity.UpdatedAt.strftime("%Y-%m-%d %H:%M:%S") if user_segment_entity.UpdatedAt else None,
            is_disabled=str(user_segment_entity.IsDelete),
            user_count=str(user_segment_entity.UserCount) if user_segment_entity.UserCount is not None else None,
            filter_group=user_segment_entity.ConditionSql,
            tag_cnd=user_segment_entity.ConditionFilter,
            calc_type=user_segment_entity.CalcType,
            info_type=user_segment_entity.ValueType,  # 假设 UserSegmentEntity 有 ValueType 字段，如果没有请移除或替换
            sync3party = str(user_segment_entity.Sync3Party) if user_segment_entity.Sync3Party is not None else '未知',
            status = str(user_segment_entity.Status) if user_segment_entity.Status is not None else '未知'
        )


    


class SegmentOptionListView(BaseModel):
    label :str
    value :str
    calc_type :str
    user_count:int
    @classmethod
    def toViewList(cls, entity_list:List[UserSegmentEntity]):

        view_list = []
        for entity in entity_list:
            view = SegmentOptionListView(
              
                label=entity.SegmentName,
                value=str(entity.SegmentId),
                calc_type=str(entity.CalcType),
                user_count=entity.UserCount or 0
                
            )
            view_list.append(view.dict())
        return view_list




