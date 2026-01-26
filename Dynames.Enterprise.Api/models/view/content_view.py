from pydantic import BaseModel
from typing import Optional, List,Any
from lib.utils.date_util import DateUtils
from lib.utils.utils import camel_to_snake, find_replaceable_elements
from models.entity.content.contentall_entity import ContentAllEntity
from models.entity.content.wecom_media_entity import WeComMediaEntity
from datetime import datetime, timezone
from pydantic import BaseModel, validator
import json
from zoneinfo import ZoneInfo   # 3.9+


class ContentView(BaseModel):
    id: str
    detail_id: str
    content_name: Optional[str]
    content_channel_id: Optional[int]
    content_detail: Optional[str]
    content_link: Optional[str]
    create_time: Optional[str]
    content_type: Optional[str]
    media_id: Optional[str]
    ReissueChannel: Optional[List[str]] = None
    WeChatCopywriting: Optional[str] = None
    NoteCopywriting: Optional[str] = None


    @classmethod
    def toViewObj(cls, entity: ContentAllEntity):


        createTime = DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.CreatedAt)
        

        return cls(
            id=str(entity.ContentId),
            detail_id= str(entity.ContentId),
            content_name=entity.ContentName,
            content_channel_id=entity.ChannelId,
            content_detail=entity.Content,
            content_link=entity.Link,
            create_time=createTime,
            content_type=entity.ContentType,
            media_id = entity.MediaId if entity.MediaId else None
        )
    
 
    @classmethod
    def toViewList(cls, entity_list:List[ContentAllEntity]):

        content_view_list = []
        for entity in entity_list:
         
            createTime = DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.CreatedAt)
            content_view = ContentView(
                id=str(entity.ContentId),
                detail_id= str(entity.ContentId),
                content_name=entity.ContentName,
                content_channel_id=entity.ChannelId,
                content_detail=entity.Content,
                content_link=entity.Link,
                create_time=createTime,
                content_type=entity.ContentType,
                media_id=entity.MediaId,
                ReissueChannel=eval(entity.ContentValue).get('ReissueChannel') if entity.ContentValue else None,
                WeChatCopywriting=eval(entity.ContentValue).get('WeChatCopywriting') if entity.ContentValue else None,
                NoteCopywriting=eval(entity.ContentValue).get('NoteCopywriting') if entity.ContentValue else None
            )
            content_view_list.append(content_view)
        return content_view_list
    
    
   



class ContentBase(BaseModel):
    @classmethod
    def toView(cls, content_list):
        content_view_list = []
        for entity in content_list:
            model_dict = {camel_to_snake(k): ("" if v is None else str(v))
                      for k, v in entity.items()}
            if entity.get("ContentType") == "WechatTemplate":
                # 覆盖蛇形键 content
                model_dict["content"] = str(entity.get("ContentValue", ""))
            elif entity.get("ContentType") == "Wecom1v1":
                model_dict["imgurl"] = str(entity.get("ImageUrl", ""))
                model_dict["ContentValue"] = eval(entity.get("ContentValue", "{}"))
            elif entity.get("ContentType") == "Coupon":
                model_dict["content"] = str(entity.get("ContentName", "")) + "\n" + str(entity.get("Link", ""))
            # ③ 实例化目标 Pydantic 模型
            content_view_list.append(cls(**model_dict))
        return content_view_list


class ContentListView(ContentBase):
    content_id: str
    content_name: str
    created_at: str
    created_user_name: Optional[str]
    content_value: Optional[dict] = {}
    template_code: Optional[str]
    template_status: Optional[int]


    @validator("content_value", pre=True)
    def parse_content_value(cls, v):
        if isinstance(v, str):  # 如果是字符串，尝试解析成字典
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                raise ValueError("content_value must be a valid JSON string")
        return v
    
    @validator('template_status', pre=True)
    def handle_empty_template_status(cls, v):
        # 将空字符串转换为 None
        if v == '':
            return None
        return v


class ContentDetailView(ContentBase):
    content_id: str
    content_name: str
    content: str
    link: Optional[str]
    imgurl: Optional[str] = ""
    media_id: Optional[str]
    content_value: Optional[dict] = {}
    link_img_url: Optional[str] = None
    link_img_url_id: Optional[str] = None
    msg_type: Optional[str] = None
    min_head_img: Optional[str] = None
    min_head_img_id: Optional[str] = None


    @validator("content_value", pre=True)
    def parse_content_value(cls, v):
        if isinstance(v, str):  # 如果是字符串，尝试解析成字典
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                raise ValueError("content_value must be a valid JSON string")
        return v


class ContentTemplateView(ContentBase):
    template_id: str
    template_name: str
    template_content: str
    replaceable_elements: List[str]
    @classmethod
    def toView(cls, content_list):
        content_view_list = []
        for entity in content_list:
            model_dict = {camel_to_snake(k): str(v) for k, v in entity.items()}
            model_dict['replaceable_elements'] = find_replaceable_elements(model_dict['template_content'])
            content_view_list.append(cls(**model_dict))
        return content_view_list



class ContentEmailDetailView(ContentBase):
    content_id: str
    content_name: str
    subject: str
    content: str
    template_id: str
    content_value: dict
    @classmethod
    def toView(cls, content_list):
        content_view_list = []
        for entity in content_list:
            model_dict = {camel_to_snake(k): str(v) for k, v in entity.items() if k != "ContentValue"}
            model_dict["content_value"] = eval(entity["ContentValue"])
            content_view_list.append(cls(**model_dict))
        return content_view_list



from datetime import datetime
from zoneinfo import ZoneInfo

class WecomMediaView(ContentBase):
    fileId: str
    ossUrl: str
    title: str | None
    createdAt: str


    @classmethod
    def toViewObj(cls, entity: WeComMediaEntity):


        createTime = DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.created_at)
        

        return cls(
          
            fileId=entity.file_id,
            ossUrl=entity.oss_url,
            createdAt=createTime,
            title=entity.title
           
        )
    
    @classmethod
    def toViewList(cls, entity_list:List[WeComMediaEntity]):

        content_view_list = []
        for entity in entity_list:
         
            createTime = DateUtils.convert_to_yyyy_mm_ddhhmmss(entity.created_at)
            content_view = WecomMediaView(
                    fileId=entity.file_id,
                    ossUrl=entity.oss_url,
                    createdAt=createTime,
                    title=entity.title
            )
            content_view_list.append(content_view)
        return content_view_list

    #@staticmethod
    # def toView(entities: list[dict]) -> list[dict]:
    #     """
    #     把后端查询得到的 dict 列表转换成前端友好的字段：
    #     - 新增 expiresAtReadable（上海时区）
    #     - None → ""，保持所有值可 JSON 序列化
    #     """
    #     zh_tz = ZoneInfo("Asia/Shanghai")
    #     view  = []

    #     for raw in entities:
    #         data = raw.copy()                         # 保持输入只读
    #         ts   = data.get("expiresAt") or data.get("expires_at")

    #         # 计算可读时间
    #         if ts is not None:
    #             try:
    #                 ts_int = int(ts)
    #                 data["expiresAtReadable"] = (
    #                     datetime.fromtimestamp(ts_int, zh_tz)
    #                     .strftime("%Y-%m-%d %H:%M:%S")
    #                 )
    #             except Exception:
    #                 data["expiresAtReadable"] = ""
    #         else:
    #             data["expiresAtReadable"] = ""

    #         # 统一转 str；None → ""
    #         view.append({k: ("" if v is None else str(v)) for k, v in data.items()})

    #     return view
    

    
class WecomMediaUploadView(ContentBase):
    fileId: str
    ossUrl: str
   

