from pydantic import BaseModel, Field, ConfigDict
# from typing import List
from typing import Optional,List,Dict
from datetime import datetime,date
from enum import Enum
from lib.constants import UploadSegmentInfoType,SegmentCalcType

class BaseConfig(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class SegmentFilter(BaseConfig):
    condition: str
    dim: str
    dimValue: list


class SegmentFilterList(BaseConfig):
    andOr: bool
    filter: List[SegmentFilter]
    

class SegmentFilterDict(BaseConfig):
    filterAndOr: bool
    filters: List[SegmentFilterList]


class PreviewSegmentInput(BaseConfig):
    filterAndOr: bool
    filters: List[SegmentFilterList]



class UploadSegmentInput(BaseConfig):
    info_type: str # UploadSegmentInfoType
    calc_type: int # SegmentCalcType
    info_val_list: List[str]
    group_name: str

class DelSegmentInput(BaseConfig):
    segmentId: str

    

class TagCndDomainElement(BaseConfig):
    apposition: str
    tag_id:str
    tag_name: List[str]
    calc:str
    cacOptions: List[Dict]
    value: int
    valueOptions: List
    key:int
    valueOptionsType: str



class TagCndUnionForm(BaseConfig):
    timeRange1:List
    timeRange2: List
    timeRange3: List
    domains: List[TagCndDomainElement]


class TagCndDifferentForm(BaseConfig):
    timeRange1: List
    timeRange2: List
    timeRange3: List
    divHeight: int
    domains: List


class TagCndDict(BaseConfig):
    unionForm: TagCndUnionForm
    differentForm: TagCndDifferentForm


class UpdateSegmentInput(BaseConfig):
    # 使用 Field 别名，同时接受 Sybc3Party 和 Sync3Party
    # 注意：客户端发送的是 Sync3Party，但代码中使用的是 Sybc3Party
    # 使用 validator 确保类型转换：如果传入字符串 "1"，会转换为整数 1
    Sybc3Party: int = Field(..., alias='Sync3Party')
    calc_type:int
    filter_group: str
    group_id: int|None = None
    group_name: str
    tag_cnd: str
    user_count: int
    upd: int
    
    model_config = ConfigDict(populate_by_name=True)  # 允许使用字段名或别名


class DelSegmentInput(BaseConfig):
    segmentId: str

class DisableSegmentInput(BaseConfig):
    segmentId: str|int
    is_disabled: int


class SegmentInput(BaseModel):
    segment_id: int|str
    segment_name: str


