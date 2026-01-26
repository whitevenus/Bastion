from typing import List,Dict,Any,Optional

from pydantic import BaseModel

class UpdateLabelInput(BaseModel):
    tag_id: str
    status: int





class SearchLabelInput(BaseModel):
    tenantId: str
    code: str | None = None
    name: str | None = None
    page: int = 1  
    page_size: int = 10  


class CreateLabelInput(BaseModel):
    tenantId: str
    LabelDimCode:str
    LabelDimName:str
    LabelDimType:str
    LabelDimNameEN:str
    LabelDimParent:int
    UserName:str
    UseType:str = None


class UpdateLabelTempInput(BaseModel):
    Id: int
    tenantId: str
    LabelDimCode:str
    LabelDimName:str
    LabelDimType:str
    LabelDimNameEN:str
    LabelDimParent:int
    UserName:str
    UseType:str = None

