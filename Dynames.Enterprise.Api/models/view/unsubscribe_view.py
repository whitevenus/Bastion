from pydantic import BaseModel
# from typing import List
from typing import Optional,List,Dict
from datetime import datetime,date
from enum import Enum
from loguru import logger
import json


class UnSubscribeListView(BaseModel):
    id: str
    unsubscribe_value: str
    value_type: str
    effective_date: str
    expiring_date: str
    create_time: str
    update_time: str
    deleted:str
    block_type: List[str] = []

    class Config:
        from_attributes = True

    @classmethod
    def from_entity(cls, entity_model):
        key_map = {'Id':'id'
                   ,'SubscribeValue':'unsubscribe_value'
                   ,'UnSubscribeStartTime':'effective_date'
                   ,'UnSubscribeEndTime':'expiring_date'
                   ,'CreatedAt':'create_time'
                   ,'UpdatedAt':'update_time'
                   ,'IsDelete':'deleted'
                   ,'ValueType':'value_type',
                    'BlockType':'block_type'
                   }
        model_dict = entity_model.as_dict()
        result_dict = {}
        
        for k, v in model_dict.items():
            if k in key_map:
                mapped_key = key_map[k]
                
                # 特殊处理 block_type 字段（数据库存储为字符串）
                if mapped_key == 'block_type':
                    if isinstance(v, str):
                        try:
                            # 尝试从JSON字符串解析
                            result_dict[mapped_key] = json.loads(v)
                        except json.JSONDecodeError:
                            # 如果不是JSON格式，可能是逗号分隔的字符串
                            if v and ',' in v:
                                result_dict[mapped_key] = [item.strip() for item in v.split(',')]
                            else:
                                result_dict[mapped_key] = [v] if v else []
                    elif isinstance(v, (list, tuple)):
                        result_dict[mapped_key] = list(v)
                    elif v is None:
                        result_dict[mapped_key] = []
                    else:
                        result_dict[mapped_key] = [str(v)]
                else:
                    # 其他字段转换为字符串
                    result_dict[mapped_key] = str(v) if v is not None else ""
        
        return cls(**result_dict)
    

class AddUnSubscribeByFileView(BaseModel):
    success_value_list: List
    failed_count: int
    failed_value_list: List
    success_count: int
    all_count: int

    class Config:
        from_attributes = True




