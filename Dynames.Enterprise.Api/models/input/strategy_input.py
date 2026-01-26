from pydantic import BaseModel
from typing import List,Optional
from datetime import datetime
from typing import List, Optional, Union
import json
from typing import Optional, List, Union
from pydantic import BaseModel, Field, ConfigDict, Field, field_validator, model_validator

class StrategyInput(BaseModel):
    # —— 核心字段 ——
    id: int = 0
    strategy_id: Optional[str] = None
    strategy_name: Optional[str] = None
    StrategyTypeId: Optional[int] = None
    time_zone: str

    expiry_start_date: Optional[str] = None
    expiry_end_date: Optional[str] = None
    segment_id: str
    ReceiveMode: int = 0

    # —— 数值 / 字符串都接受 ——
    user_total_count: Optional[int] = 0
    priority_rank: Optional[Union[int, str]] = None
    priority_adjustment: Optional[Union[int, str]] = None
    strategy_tracking_period: Optional[Union[int, str]] = None
    control_rate: Optional[Union[int, float, str]] = 0.0

    # —— 其余布尔 / 计数开关 ——
    exclude_from_avoid_table: Optional[int] = 0
    insert_into_avoid_table: Optional[int] = 0
    deduplicate_with_other_strategy: Optional[int] = 0
    daily_sms_limit: Optional[int] = 0
    item_recall: Optional[int] = 0

    # —— 调度相关 ——
    strategy_type: str                       # Cycle / OneOff …
    repeat: Optional[str] = ""               # daily / weekly …
    schedule_value: Union[str, List[int]] = "[]"
    status: int = 1
    strategyActionList: Optional[List] = None

    # —— 兼容“超纲”字段 ——
    people: Optional[str] = None
    manually: Optional[str] = None
    coupons: Optional[str] = None
    backup: Optional[str] = None
    coupon_id: Optional[str] = None
    couponList: Optional[List] = None
    backupList: Optional[List] = None
    couponType: Optional[str] = None
    

    # —— 别名映射（tenantId ↔︎ tenant_id） ——
    tenant_id: Optional[str] = Field(None, alias="tenantId")



    # ---------- 全局配置 ----------
    model_config = ConfigDict(
        extra="ignore",          # 未声明字段直接丢弃
        populate_by_name=True    # 既支持别名也支持字段名
    )

    # # ---------- 字段预处理 ----------
    # @field_validator("schedule_value", mode="before")
    # def _parse_schedule_value(cls, v):
    #     """
    #     前端有时传 '[0,1,2]' 字符串，有时直接传 [0,1,2]。
    #     统一解析成 List[int] 方便代码里直接使用。
    #     """
    #     if isinstance(v, str):
    #         try:
    #             return json.loads(v)         # 形如 "[0,1,2]"
    #         except ValueError:
    #             # 形如 "0,1,2" 或 "0 1 2"
    #             return [int(i) for i in v.replace("[", "").replace("]", "").replace(",", " ").split() if i.isdigit()]
    #     return v

class StrategyActionInput(BaseModel):
    id: int=0
    tenantId: str = None
    strategy_id: str = None
    action_type: int = None
    action_name: str = None
    content_type: str = None
    detail_id: str = None
    detail_name: str = None
    push_time: str = None
    status: int = None
    coupon_id:list = None
    coupon_backup:str = None
    ReissueChannel: Optional[List[str]] = None  
    WeChatCopywriting: Optional[str] = None     
    NoteCopywriting: Optional[str] = None 
    accountId:Optional[str] = None 
    send_type: Optional[str] = '2'  # 新增字段，默认为 '2'（按智能推送）
    BindEnterpriseWeChatId:Optional[List[Union[str, int]]] = None

    @field_validator('BindEnterpriseWeChatId', mode='before')
    @classmethod
    def validate_bind_enterprise_wechat_id(cls, v):
        """将 BindEnterpriseWeChatId 中的数字转换为字符串"""
        if v is None:
            return None
        if isinstance(v, list):
            return [str(item) for item in v]
        return v



    

class StrategyTypeCreateDTO(BaseModel):
    tenant_id: Optional[str] = None
    level_name: str
    parent_id: Optional[int] = None
    level: Optional[int] = None


class StrategyTypeUpdateDTO(BaseModel):
    level_name: Optional[str] = None
    parent_id: Optional[int] = None
    level: Optional[int] = None

class StrategyCopy(BaseModel):
    strategy_id: int
    strategy_name: str
    user_id: int


class StrategyAllItem(BaseModel):
    """strategy_all 中每个 item 的结构"""
    strategy_name: str  # 必填
    coupon_id: Union[str, int]  # 必填，支持字符串或整数
    sms_content_id: Optional[Union[str, int]] = None  # content_id填了就非必填，否则必填（如果启用短信）
    wecom_content_id: Optional[Union[str, int]] = None  # 必填（如果启用企微）
    content_id: Optional[Union[str, int]] = None  # sms_content_id填了就非必填，否则必填（如果启用短信）
    sms_content: Optional[str] = None  # 非必填
    wecom_content: Optional[str] = None  # 非必填


class CreateSmartSms(BaseModel):
    strategy_id: str
    strategy_all: List[StrategyAllItem]
    pushTime: Optional[str] = None
    # 渠道选择：是否启用短信和企微
    enable_sms: bool = False  # 是否启用短信
    enable_wecom: bool = False  # 是否启用企微1v1
    
    @model_validator(mode='after')
    def validate_content(self):
        """验证：如果选择了渠道，每个item中对应的字段必须填写"""
        if not self.enable_sms and not self.enable_wecom:
            raise ValueError("至少需要启用一个渠道：短信或企微")
        
        if not isinstance(self.strategy_all, list):
            return self
        
        # 检查每个 item 是否都有必要的配置
        for idx, item in enumerate(self.strategy_all):
            # 如果启用了短信，需要 sms_content_id 或 content_id 至少一个
            if self.enable_sms:
                sms_content_id = item.sms_content_id if hasattr(item, 'sms_content_id') else None
                content_id = item.content_id if hasattr(item, 'content_id') else None
                if not sms_content_id and not content_id:
                    raise ValueError(f"如果启用了短信，strategy_all[{idx}] 中必须配置 sms_content_id 或 content_id 中的一个")
            
            # 如果启用了企微，需要 wecom_content_id
            if self.enable_wecom:
                wecom_content_id = item.wecom_content_id if hasattr(item, 'wecom_content_id') else None
                if not wecom_content_id:
                    raise ValueError(f"如果启用了企微，strategy_all[{idx}] 中必须配置 wecom_content_id")
        
        return self

    
