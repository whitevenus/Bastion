from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict

class ContentInput(BaseModel):
    contentId: Optional[str] = Field(None, alias="contentId")           # 必填
    tenantId: Optional[str] = Field(None, alias="tenantId")             # 必填

    fileId: Optional[str] = Field(None, alias="fileId")
    contentName: Optional[str] = Field(None, alias="contentName")
    content: Optional[str] = None
    channelId: Optional[str] = Field(None, alias="channelId")
    link: Optional[str] = None
    loginId: Optional[str] = Field(None, alias="loginId")
    templateId: Optional[str] = Field(None, alias="templateId")
    contentValue: Optional[Dict[str, Any]] = Field(None, alias="contentValue")
    miniAvatar: Optional[str] = None
    linkImage: Optional[str] = None
    jumpType: Optional[str] = None

    model_config = ConfigDict(
        # 允许用字段名或 alias 传值，返回时保持原来的驼峰写法
        populate_by_name=True,  # 原 allow_population_by_field_name
        from_attributes=True   # 原 orm_mode
    )



class WecomMediaInput(BaseModel):
    fileId: str = None
    ossUrl: str = None
    tenantId: str = None
    title: str = None
    url_type: str = None