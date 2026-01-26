from pydantic import BaseModel, field_validator, Field
from typing import Dict, Optional, Tuple,List


class baseConfig(BaseModel):
    class Config:
        str_strip_whitespace = True  # remove the spaces at both ends
        validate_assignment = True  # Allow validation when assigning values



class SendingBatchRequest(BaseModel):
    UserList: List[str] = Field(..., min_items=1, max_items=1000)
    Content: Optional[str]
    ContentId: str
    CouponId: Optional[str] = Field(..., min_length=1, max_length=2000)
    ScheduleId:Optional[int]
    MiniCfg: Optional[dict] = Field(None)  #only for wx 1v1 optional also
    SendUserId: Optional[str] = Field(None, min_length=1, max_length=50) # only for wx 1v1 optional also    


