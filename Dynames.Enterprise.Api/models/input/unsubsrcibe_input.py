from pydantic import BaseModel
# from typing import List
from typing import Optional,List

class BaseConfig(BaseModel):
    class Config:
        from_attributes = True

class UnSubscribeListInput(BaseConfig):
    curPage: int
    pageSize: int
    unSubscribeValue: Optional[str] = None
    valueType: Optional[str] = None
    createUser: Optional[str] = None
    orderBy: Optional[str] = None
    blockType: Optional[List] = None


class AddUnSubscribeInput(BaseConfig):
    effectiveDate: Optional[str] = None
    expiringDate: Optional[str] = None
    unSubscribeValue: str
    valueType:str
    block_type: Optional[List] = None

class UpdateUnSubscribeInput(BaseConfig):
    id: int  # 要更新的记录ID
    unSubscribeValue: str  # 手机号
    valueType: str  # 值类型
    block_type: List[str]  # 黑名单类型
    
    class Config:
        arbitrary_types_allowed = True


class UnSubscribeErrorInput(BaseConfig):
    failedValueList:List

class DelUnSubscribeInput(BaseConfig):
    id: str
    
