from typing import List,Dict,Any,Optional

from pydantic import BaseModel

from models.entity.label.label_dimension_entity import LabelDimensionEntity
from loguru import logger


class LabelResponseView(BaseModel):
    create_time: str | None = None
    update_time: str | None = None
    dim_code: str
    dim_level_3: str | None = None
    dim_level_parent: str | None = None
    dim_name_cn: str | None = None
    dim_name_en: str | None = None
    dim_type: str | None = None
 
    id: int | None = None

    status: int | None = None
    tag_sample: str | None = None

    use_type: str | None = None

    @classmethod
    def toViewList(cls, entity_list: List[LabelDimensionEntity], use_type_map: Dict[str, str] = None):
        """
        将标签实体列表转换为视图列表
        :param entity_list: 标签实体列表
        :param use_type_map: 可选的 UseType 映射字典，key 为 LabelDimCode，value 为 UseType
        """
        action_view_list = []
        for entity in entity_list:
            logger.info(entity.as_dict())
            createAt = entity.CreatedAt.strftime("%Y-%m-%d") if entity.CreatedAt else None
            # 从映射中获取 UseType，如果没有映射则使用空字符串
            use_type = ""
            if use_type_map and entity.LabelDimCode in use_type_map:
                use_type = use_type_map[entity.LabelDimCode] or ""
            
            action_view = LabelResponseView(
                create_time=createAt,
                update_time=entity.UpdatedAt.strftime("%Y-%m-%d") if entity.UpdatedAt else None,
                dim_code=entity.LabelDimCode,
                dim_level_3=entity.LabelDimLevel3,
                dim_level_parent=entity.LabelDimParent,
                dim_name_cn=entity.LabelDimName,
                dim_name_en=entity.LabelDimNameEN,
                dim_type=entity.LabelDimType,
                id=entity.Id,
                status=entity.Status,
                tag_sample="",
                use_type=use_type
            )
            action_view_list.append(action_view.dict())
        return action_view_list




class LabelTreeView(BaseModel):
    key: str | None = None
    title: str | None = None
    value: str | None = None
    level: str | None = None
    parent_id: str | None = None
    children: List = []


class LabelFilterOptionView(BaseModel):
    options: List = []
    children: Dict[str, Any]={}
    tags: str | None = None



class LabelFilterTreeView(BaseModel):
    key: str | None = None
    label: str | None = None
    level: str | None = None
    value: str | None = None
    is_disabled:int =1
    children: List = []


    