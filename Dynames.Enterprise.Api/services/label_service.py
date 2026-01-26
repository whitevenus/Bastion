# from lib.db.sqlserver_orm import sqlserver_utils
import json
import re
import pandas as pd
import csv
from io import BytesIO
from typing import List, Dict, Any
from models.entity.label.label_dimension_entity import LabelDimensionEntity
from models.entity.label.label_tree_entity  import LabelTreeEntity
from models.entity.label.label_dimesion_web_entity  import LabelDimesionWebEntity
from models.entity.user_segment import UserSegmentEntity
from models.entity.strategy.strategy_entity import StrategyEntity
from models.response import RespData
from models.view.label_view import LabelFilterOptionView, LabelResponseView, \
    LabelTreeView,LabelFilterTreeView
from models.input.label_input import CreateLabelInput,UpdateLabelInput,UpdateLabelTempInput
from lib.utils.date_util import DateUtils
from lib.utils.id_util import IDUtils
from lib.constants import SegmentStatus, SegmentIsDelete
from loguru import logger
from lib.db.pg_orm import postgres_utils
from datetime import datetime
from models.entity.label.label_dimensionre_cord import LabelDimensionRecord

class LabelService:
    """
    A service class for managing label-related operations such as fetching label trees,
    filtering labels, and updating label statuses.
    """
    def __init__(self):
        """
        Initializes the LabelService with a database connection and sets initial
        attributes for web dimensions, tree nodes, and label dimensions to None.
        """
        # self.conn = sqlserver_utils
        self.conn=postgres_utils
        self._all_web_dims = None
        self._all_tree_nodes = None
        self._all_label_dims = None

    def _fetch_all_web_dims(self, tenant_id):
        """
        Fetches all web dimensions for a given tenant ID and stores them in the instance variable.
        Only includes dimensions where the corresponding label is active (Status == 1) and not deleted (IsDelete != 1).
        Uses JOIN to filter at database level for better performance.
        """
        logger.debug(f"Fetching web dimensions for tenant ID: {tenant_id}")
        try:
            with self.conn.Session() as session:
                # 使用 INNER JOIN 关联查询，确保只返回两个表都匹配且标签状态为启用的记录
                # 同时匹配 LabelDimCode 和 TenantId，确保数据一致性
                query = session.query(LabelDimesionWebEntity).join(
                    LabelDimensionEntity,
                    (LabelDimesionWebEntity.LabelDimCode == LabelDimensionEntity.LabelDimCode) &
                    (LabelDimesionWebEntity.TenantId == LabelDimensionEntity.TenantId)
                ).filter(
                    LabelDimesionWebEntity.TenantId == tenant_id,
                    LabelDimensionEntity.Status == 1,  # 只查询启用的标签
                    LabelDimensionEntity.IsDelete != 1  # 只查询未删除的标签
                ).distinct()  # 去重，防止同一 LabelDimCode 有多条记录
                
                self._all_web_dims = query.all()
                logger.debug(f"Fetched {len(self._all_web_dims)} active web dimensions for tenant ID: {tenant_id}")
                
                # 调试：记录查询到的 LabelDimCode
                if self._all_web_dims:
                    codes = [dim.LabelDimCode for dim in self._all_web_dims]
                    logger.debug(f"Active label codes: {codes}")
        except Exception as e:
            logger.error(f"Failed to fetch web dimensions: {str(e)}")
            raise

    def _fetch_all_tree_nodes(self, tenant_id):
        """
        Fetches all tree nodes for a given tenant ID and stores them in the instance variable.
        """
        logger.debug(f"Fetching tree nodes for tenant ID: {tenant_id}")
        condition = [LabelTreeEntity.TenantId == tenant_id]
        self._all_tree_nodes = self.conn.filter(LabelTreeEntity, condition)

    def _fetch_all_label_dims(self, tenant_id):
        """
        Fetches all label dimensions for a given tenant ID and stores them in the instance variable.
        Only includes labels that are active (Status == 1) and not deleted (IsDelete != 1).
        """
        logger.debug(f"Fetching label dimensions for tenant ID: {tenant_id}")
        condition = [
            LabelDimensionEntity.TenantId == tenant_id,
            LabelDimensionEntity.Status == 1,  # 只查询启用的标签
            LabelDimensionEntity.IsDelete != 1  # 只查询未删除的标签
        ]
        self._all_label_dims = self.conn.filter(LabelDimensionEntity, condition)

    def get_child_nodes(self, pnode_key):
        """
        Recursively retrieves child nodes for a given parent node key.
        """
        child_nodes = [node for node in self._all_tree_nodes if node.ParentId == pnode_key]
        if not child_nodes:
            return None
        childs = []
        for t in child_nodes:
            c = LabelTreeView()
            c.key = str(t.Id)
            c.parent_id = pnode_key
            c.title = t.LabelLevelName
            c.level = t.Level
            c.value = t.LabelLevelName
            c.children = self.get_child_nodes(str(t.Id))
            childs.append(c)
        return childs

    def get_filter_child_nodes(self, pnode_key, level):
        """
        Recursively retrieves child nodes for filtering based on a parent node key and level.
        """
        child_nodes = [node for node in self._all_tree_nodes if node.ParentId == pnode_key]
        if not child_nodes and level == "3":
            child_nodes = [node for node in self._all_label_dims if node.LabelDimParent == pnode_key]
            childs = []
            for t in child_nodes:
                c = LabelFilterTreeView()
                c.key = str(t.Id)
                c.label = t.LabelDimName
                c.value = t.LabelDimCode
                childs.append(c)
            return childs
        childs = []
        for t in child_nodes:
            c = LabelFilterTreeView()
            c.key = str(t.Id)
            c.label = t.LabelLevelName
            c.level = t.Level
            c.value = t.LabelLevelName
            c.children = self.get_filter_child_nodes(str(t.Id), t.Level)
            childs.append(c)
        return childs

    def get_label_tree_options(self, tenant_id):
        """
        Retrieves and returns the label tree options for a given tenant ID.
        """
        logger.debug(f"Fetching label tree options for tenant ID: {tenant_id}")
        self._fetch_all_tree_nodes(tenant_id)
        roots = [node for node in self._all_tree_nodes if node.ParentId is None]
        root_views = []
        for root in roots:
            dto = LabelTreeView()
            dto.key = str(root.Id)
            dto.parent_id = None
            dto.title = root.LabelLevelName
            dto.level = root.Level
            dto.value = root.LabelLevelName
            dto.children = self.get_child_nodes(str(root.Id))
            root_views.append(dto)
        logger.info(f"Fetched {len(root_views)} root nodes for label tree options for tenant ID: {tenant_id}")
        return RespData().success(root_views)

    def get_label_filter_tree(self, tenant_id):
        """
        Retrieves and returns the label filter tree for a given tenant ID.
        """
        logger.debug(f"Fetching label filter tree for tenant ID: {tenant_id}")
        self._fetch_all_tree_nodes(tenant_id)
        self._fetch_all_label_dims(tenant_id)
        roots = [node for node in self._all_tree_nodes if node.ParentId is None]
        root_views = []
        for root in roots:
            dto = LabelFilterTreeView()
            dto.key = str(root.Id)
            dto.label = root.LabelLevelName
            dto.level = root.Level
            dto.value = root.LabelLevelName
            dto.children = self.get_filter_child_nodes(str(root.Id), root.Level)
            root_views.append(dto)
        logger.info(f"Fetched {len(root_views)} root nodes for label filter tree for tenant ID: {tenant_id}")
        return root_views

    def getLabelFilterOptions(self, tenant_id: str, user_id: int):
        """
        Retrieves and returns the label filter options for a given tenant ID and user ID.
        """
        logger.debug(f"Fetching label filter options for tenant ID: {tenant_id}, user ID: {user_id}")
        self._fetch_all_web_dims(tenant_id)
        children = {}
        tagList = []
        for entity in self._all_web_dims:
            usetype = {'type': entity.UseType}
            children[entity.LabelDimCode] = usetype
            tagList.append(entity.LabelDimCode)
        options = self.get_label_filter_tree(tenant_id)
        tags = ','.join(tagList)
        webResp = LabelFilterOptionView(children=children, options=options, tags=tags)
        logger.info(f"Fetched label filter options for tenant ID: {tenant_id}, user ID: {user_id}")
        return RespData().success(webResp)

    def search_label_value(self, tenant_id,code,name,curPage,pageSize):
        """
        Searches for label values based on tenant ID, code, name, and pagination parameters.
        """
        logger.debug(f"Searching label values for tenant ID: {tenant_id}, code: {code}, name: {name}")
        resp = RespData()
        condition = [LabelDimensionEntity.TenantId == tenant_id]
        if code:
            condition.append(LabelDimensionEntity.LabelDimCode.ilike(f'%{code}%'))
        if name:
            condition.append(LabelDimensionEntity.LabelDimName.ilike(f'%{name}%'))

        total = self.conn.count(LabelDimensionEntity, condition)

        label_main_list = self.conn.filter_paged(LabelDimensionEntity, curPage, pageSize,
                                                 LabelDimensionEntity.CreatedAt.desc(), condition)

        # 批量查询 UseType
        use_type_map = {}
        if label_main_list:
            label_codes = [label.LabelDimCode for label in label_main_list]
            web_dims = self.conn.filter(LabelDimesionWebEntity, [
                LabelDimesionWebEntity.TenantId == tenant_id,
                LabelDimesionWebEntity.LabelDimCode.in_(label_codes)
            ])
            use_type_map = {web_dim.LabelDimCode: web_dim.UseType for web_dim in web_dims}

        labellist = LabelResponseView.toViewList(label_main_list, use_type_map=use_type_map)
        resp = resp.pagination(labellist, curPage, pageSize, total)
        logger.info(f"Found {total} label values for tenant ID: {tenant_id}, code: {code}, name: {name}")
        return resp

    def update_label_status(self, labelCode: str, tenant_id: str, status: int, user_id: int = None):
        """
        Updates the status of a label based on the label code, tenant ID, and new status.
        """
        logger.debug(f"Updating label status for label code: {labelCode}, tenant ID: {tenant_id}, status: {status}")
        condition = [LabelDimensionEntity.TenantId == tenant_id, LabelDimensionEntity.LabelDimCode == labelCode]

        oldItem = self.conn.get_unique(LabelDimensionEntity, condition)
        
        if not oldItem:
            logger.warning(f"Label not found for label code: {labelCode}, tenant ID: {tenant_id}")
            return RespData().fail(errorCode='404', errorMessage=f"标签 {labelCode} 不存在")

        old_status = oldItem.Status
        oldItem.__setattr__("Status", status)
        oldItem.__setattr__("UpdatedAt", DateUtils.new_to_yyyy_mm_ddhhmmss())
        self.conn.update(oldItem)
        
        # 如果禁用标签，同时禁用所有使用该标签的人群和绑定这些人群的策略
        # 如果启用标签，恢复人群但不恢复策略
        disabled_segments = []
        disabled_strategies = []
        restored_segments = []
        
        try:
            # 查找所有未删除的人群
            segment_condition = [
                UserSegmentEntity.TenantId == tenant_id,
            ]
            all_segments = self.conn.filter(UserSegmentEntity, segment_condition)
            
            # 递归检查 filters 中是否包含该标签代码
            def check_filter_data(data):
                if isinstance(data, dict):
                    if 'filters' in data:
                        for filter_group in data['filters']:
                            if 'filter' in filter_group:
                                for single_filter in filter_group['filter']:
                                    if single_filter.get('dim') == labelCode:
                                        return True
                elif isinstance(data, list):
                    for item in data:
                        if check_filter_data(item):
                            return True
                return False
            
            # 检查每个人群是否使用了该标签
            for segment in all_segments:
                uses_label = False
                
                # 方法1：从 ConditionFilter (JSON) 中检查（最准确）
                if segment.ConditionFilter:
                    try:
                        filter_data = json.loads(segment.ConditionFilter)
                        if check_filter_data(filter_data):
                            uses_label = True
                    except (json.JSONDecodeError, Exception) as e:
                        logger.debug(f"Failed to parse ConditionFilter for segment {segment.SegmentId}: {str(e)}")
                
                # 方法2：从 ConditionSql (SQL字符串) 中检查（使用正则表达式精确匹配）
                if not uses_label and segment.ConditionSql:
                    # 使用正则表达式匹配单词边界，避免误判（如 recency_paidcard_receive 包含 recency）
                    # 匹配 labelCode 作为独立的单词（前后不能是字母、数字或下划线）
                    pattern = r'\b' + re.escape(labelCode) + r'\b'
                    if re.search(pattern, segment.ConditionSql):
                        uses_label = True
                
                logger.info(f"uses_label: {uses_label}")
                if uses_label:
                    if status != 1:  # 标签被禁用
                        # 禁用人群：使用 IsDelete 字段
                        if segment.IsDelete != int(SegmentIsDelete.deleted.value):
                            segment.IsDelete = int(SegmentIsDelete.deleted.value)
                            segment.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
                            if user_id:
                                segment.UpdatedUserId = user_id
                            self.conn.update(segment)
                            disabled_segments.append(segment.SegmentId)
                            logger.info(f"Disabled segment {segment.SegmentId} ({segment.SegmentName}) due to label {labelCode} being disabled")
                        
                        # 禁用绑定该人群的策略（只处理当前启用状态的策略，Status=0表示禁用/无效）
                        strategy_condition = [
                            StrategyEntity.TenantId == tenant_id,
                            StrategyEntity.SegmentId == segment.SegmentId,
                            StrategyEntity.IsDelete == 0,  # 未删除
                            StrategyEntity.Status == 1  # 当前启用状态（Status=1启用，Status=0禁用/无效）
                        ]
                        strategies = self.conn.filter(StrategyEntity, strategy_condition)
                        for strategy in strategies:
                            strategy.Status = 0  # 禁用策略（Status=0表示禁用/无效）
                            strategy.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
                            if user_id:
                                strategy.UpdatedUserId = user_id
                            self.conn.update(strategy)
                            disabled_strategies.append(strategy.StrategyId)
                            logger.info(f"Disabled strategy {strategy.StrategyId} ({strategy.StrategyName}) due to segment {segment.SegmentId} being disabled")
                    
                    else:  # 标签被启用
                        # 恢复人群（但不恢复策略）：使用 IsDelete 字段
                        logger.info(f"segment.IsDelete: {segment.IsDelete}")
                        if segment.IsDelete == int(SegmentIsDelete.deleted.value):
                            segment.IsDelete = int(SegmentIsDelete.undeleted.value)
                            segment.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
                            if user_id:
                                segment.UpdatedUserId = user_id
                            self.conn.update(segment)
                            restored_segments.append(segment.SegmentId)
                            logger.info(f"Restored segment {segment.SegmentId} ({segment.SegmentName}) due to label {labelCode} being enabled")
            
            if disabled_segments:
                logger.info(f"Disabled {len(disabled_segments)} segments that use label {labelCode}: {disabled_segments}")
            if disabled_strategies:
                logger.info(f"Disabled {len(disabled_strategies)} strategies bound to segments using label {labelCode}: {disabled_strategies}")
            if restored_segments:
                logger.info(f"Restored {len(restored_segments)} segments that use label {labelCode}: {restored_segments}")
        except Exception as e:
            logger.error(f"Failed to update segments/strategies using label {labelCode}: {str(e)}")
        
        # 记录操作日志
        try:
            # 获取用户名
            user_name = "系统"
            if user_id:
                from models.entity.user_entity import UserEntity
                user_condition = [UserEntity.UserId == user_id, UserEntity.TenantId == tenant_id]
                user = self.conn.get_one(UserEntity, user_condition)
                if user:
                    user_name = user.UserName
            
            # 构建操作详情
            status_text = "启用" if status == 1 else "禁用"
            operation_details = f'{status_text}标签: {oldItem.LabelDimName} (代码: {labelCode})'
            if disabled_segments:
                operation_details += f'，同时禁用了 {len(disabled_segments)} 个使用该标签的人群'
            if disabled_strategies:
                operation_details += f'，禁用了 {len(disabled_strategies)} 个绑定这些人群的策略'
            if restored_segments:
                operation_details += f'，恢复了 {len(restored_segments)} 个使用该标签的人群（策略不恢复）'
            
            # 创建操作记录
            label_record = LabelDimensionRecord(
                LabelID=oldItem.Id,
                SubmittedUser=user_name,
                OperationDetails=operation_details
            )
            self.conn.insert(label_record)
            logger.info(f"Recorded label status change: {operation_details}")
        except Exception as e:
            # 如果记录日志失败，记录警告但不影响主流程
            logger.warning(f"Failed to record label status change to log: {str(e)}")
        
        res = RespData().success({})
        logger.info(f"Updated label status for label code: {labelCode}, tenant ID: {tenant_id}, status: {status}")
        if disabled_segments:
            logger.info(f"Also disabled {len(disabled_segments)} segments: {disabled_segments}")
        if disabled_strategies:
            logger.info(f"Also disabled {len(disabled_strategies)} strategies: {disabled_strategies}")
        if restored_segments:
            logger.info(f"Also restored {len(restored_segments)} segments: {restored_segments}")
        return res

    def get_label_listByLevel(self, tenant_id: str, levelid: str, curPage: int, pageSize: int):
        """
        Retrieves a list of labels by level for a given tenant ID, level ID, and pagination parameters.
        """
        logger.debug(f"Fetching label list by level for tenant ID: {tenant_id}, level ID: {levelid}")
        resp = RespData()
        condition = [LabelDimensionEntity.LabelDimParent == levelid, LabelDimensionEntity.TenantId == tenant_id]

        total = self.conn.count(LabelDimensionEntity, condition)

        label_main_list = self.conn.filter_paged(LabelDimensionEntity, curPage, pageSize,
                                                 LabelDimensionEntity.CreatedAt.desc(), condition)

        # 批量查询 UseType
        use_type_map = {}
        if label_main_list:
            label_codes = [label.LabelDimCode for label in label_main_list]
            web_dims = self.conn.filter(LabelDimesionWebEntity, [
                LabelDimesionWebEntity.TenantId == tenant_id,
                LabelDimesionWebEntity.LabelDimCode.in_(label_codes)
            ])
            use_type_map = {web_dim.LabelDimCode: web_dim.UseType for web_dim in web_dims}

        respList = LabelResponseView.toViewList(label_main_list, use_type_map=use_type_map)

        resp = resp.pagination(respList, curPage, pageSize, total)
        logger.info(f"Fetched {total} labels for tenant ID: {tenant_id}, level ID: {levelid}")
        return resp

    # 查找单个标签
    def get_label_by_code(self, tenant_id: str, id: int):
        logger.info(f"Fetching label by id: {id} for tenant ID: {tenant_id}")
        condition = [LabelDimensionEntity.Id == id,
                     LabelDimensionEntity.TenantId == tenant_id,
                     LabelDimensionEntity.IsDelete != 1]
        label_entity = self.conn.get_unique(LabelDimensionEntity, condition)
        if label_entity:
            label_view = LabelResponseView.toViewObj(label_entity)
            logger.info(f"Found label: {label_view} for id: {id} and tenant ID: {tenant_id}")
            return RespData().success(label_view)
        else:
            logger.warning(f"No label found for id: {id} and tenant ID: {tenant_id}")
            return RespData().fail(errorCode='404', errorMessage=f"标签 {id} 不存在")

    # 新增标签
    def create_label(self, item: CreateLabelInput):
        logger.info(f"Creating label: {item.LabelDimName}")
        
        try:
            fliter_list = [
                LabelDimensionEntity.LabelDimName == item.LabelDimCode,
                LabelDimensionEntity.IsDelete != 1]
            # 检查标签代码是否已存在
            existing_label = self.conn.get_one(LabelDimensionEntity,fliter_list)
            
            if existing_label:
                return RespData().fail(404,"标签代码已存在")

            # 获取当前时间
            now_time = datetime.now()
            
            # 初始化层级字段
            label_dim_level1 = None
            label_dim_level2 = None
            label_dim_level3 = None
            
            # 处理父级标签和层级关系
            if item.LabelDimParent:
                # 查询三级标签名称
                parent_label_3 = self.conn.get_one(LabelTreeEntity,[
                    LabelTreeEntity.Id == item.LabelDimParent,
                    LabelTreeEntity.TenantId == item.tenantId])
                if not parent_label_3:
                    return RespData().fail(404,"三级标签名称不存在")
                label_dim_level3 = parent_label_3.LabelLevelName
                logger.info(f"三级层级: {label_dim_level3} (ID: {parent_label_3.Id}, ParentId: {parent_label_3.ParentId})")
                
                # 查询二级标签名称（使用ParentId查找父级）
                parent_id_2_str = parent_label_3.ParentId if parent_label_3.ParentId else None
                if not parent_id_2_str:
                    return RespData().fail(404,"三级标签的父级ID为空")
                try:
                    parent_id_2 = int(parent_id_2_str)
                except (ValueError, TypeError):
                    return RespData().fail(404,f"三级标签的父级ID格式错误: {parent_id_2_str}")
                
                parent_label_2 = self.conn.get_one(LabelTreeEntity,[
                        LabelTreeEntity.Id == parent_id_2,
                        LabelTreeEntity.TenantId == item.tenantId])
                if not parent_label_2:
                    return RespData().fail(404,"二级标签名称不存在") 
                label_dim_level2 = parent_label_2.LabelLevelName
                logger.info(f"二级层级: {label_dim_level2} (ID: {parent_label_2.Id}, ParentId: {parent_label_2.ParentId})")
                
                # 查询一级标签名称（使用ParentId查找父级）
                parent_id_1_str = parent_label_2.ParentId if parent_label_2.ParentId else None
                if not parent_id_1_str:
                    return RespData().fail(404,"二级标签的父级ID为空")
                try:
                    parent_id_1 = int(parent_id_1_str)
                except (ValueError, TypeError):
                    return RespData().fail(404,f"二级标签的父级ID格式错误: {parent_id_1_str}")
                
                parent_label_1 = self.conn.get_one(LabelTreeEntity,[
                        LabelTreeEntity.Id == parent_id_1,
                        LabelTreeEntity.TenantId == item.tenantId])
                if not parent_label_1:
                        return RespData().fail(404,"一级标签名称不存在") 
                label_dim_level1 = parent_label_1.LabelLevelName
                logger.info(f"一级层级: {label_dim_level1} (ID: {parent_label_1.Id}, ParentId: {parent_label_1.ParentId})")
            else:
                return RespData().fail(404,"三级标签名称不存在")
            
            # 构造新标签实体（ID 由数据库自增生成）
            new_label = LabelDimensionEntity(
                TenantId=item.tenantId,
                LabelDimCode=item.LabelDimCode,
                LabelDimName=item.LabelDimName,
                LabelDimType=item.LabelDimType,
                LabelDimLevel1=label_dim_level1,
                LabelDimLevel2=label_dim_level2,
                LabelDimLevel3=label_dim_level3,
                LabelDimParent=item.LabelDimParent,
                LabelSample=None,
                CreatedAt=now_time,
                UpdatedAt=now_time,
                Status=1,
                IsDelete=0,
                LabelDimNameEN=item.LabelDimNameEN
            )  
            self.conn.insert(new_label)
            new_id = new_label.Id
            logger.info(f"成功添加标签: {item.LabelDimName}, 层级: L1={label_dim_level1}, L2={label_dim_level2}, L3={label_dim_level3}")
            # 添加新增标签记录
            label_record = LabelDimensionRecord(
                LabelID = new_id,
                SubmittedUser = item.UserName,
                OperationDetails = f'成功添加标签: {item.LabelDimName}, 层级: L1={label_dim_level1}, L2={label_dim_level2}, L3={label_dim_level3}'
            )
            self.conn.insert(label_record)
            if item.UseType:
                new_web_dim = item.UseType
            else:   
                if item.LabelDimType == 'date':
                    new_web_dim = 'date'
                elif item.LabelDimType in ['integer', 'float']:
                    new_web_dim = 'value'
                else:
                    new_web_dim = 'list'
            new_lable_web  = LabelDimesionWebEntity(
                TenantId=item.tenantId,
                LabelDimCode=item.LabelDimCode,
                UseType=new_web_dim
            )
            self.conn.insert(new_lable_web)
            return RespData().success("添加标签成功")
            
        except Exception as e:
            logger.error(f"添加标签失败: {str(e)}")
            return RespData().fail(errorCode='500',errorMessage = f"添加标签失败: {str(e)}")

    # 修改标签
    def update_label(self, item: UpdateLabelTempInput):
        logger.info(f"Updating label: {item.Id}")
        try:
            # 查找要更新的标签
            label = self.conn.get_one(LabelDimensionEntity, [
                LabelDimensionEntity.Id == item.Id,
                LabelDimensionEntity.TenantId == item.tenantId,
                LabelDimensionEntity.IsDelete != 1
            ])

            if not label:
                return RespData().fail(errorCode='500', errorMessage=f"标签 {item.Id} 不存在")

            # 获取当前时间
            now_time = datetime.now()
            
            # 初始化层级字段
            label_dim_level1 = None
            label_dim_level2 = None
            label_dim_level3 = None
            
            # 处理父级标签和层级关系
            if item.LabelDimParent:
                # 查询三级标签名称
                parent_label_3 = self.conn.get_one(LabelTreeEntity,[
                    LabelTreeEntity.Id == item.LabelDimParent,
                    LabelTreeEntity.TenantId == item.tenantId])
                if not parent_label_3:
                    return RespData().fail(404,"三级标签名称不存在")
                label_dim_level3 = parent_label_3.LabelLevelName
                logger.info(f"三级层级: {label_dim_level3} (ID: {parent_label_3.Id}, ParentId: {parent_label_3.ParentId})")
                
                # 查询二级标签名称（使用ParentId查找父级）
                parent_id_2_str = parent_label_3.ParentId if parent_label_3.ParentId else None
                if not parent_id_2_str:
                    return RespData().fail(404,"三级标签的父级ID为空")
                try:
                    parent_id_2 = int(parent_id_2_str)
                except (ValueError, TypeError):
                    return RespData().fail(404,f"三级标签的父级ID格式错误: {parent_id_2_str}")
                
                parent_label_2 = self.conn.get_one(LabelTreeEntity,[
                        LabelTreeEntity.Id == parent_id_2,
                        LabelTreeEntity.TenantId == item.tenantId])
                if not parent_label_2:
                        return RespData().fail(404,"二级标签名称不存在") 
                label_dim_level2 = parent_label_2.LabelLevelName
                logger.info(f"二级层级: {label_dim_level2} (ID: {parent_label_2.Id}, ParentId: {parent_label_2.ParentId})")
                
                # 查询一级标签名称（使用ParentId查找父级）
                parent_id_1_str = parent_label_2.ParentId if parent_label_2.ParentId else None
                if not parent_id_1_str:
                    return RespData().fail(404,"二级标签的父级ID为空")
                try:
                    parent_id_1 = int(parent_id_1_str)
                except (ValueError, TypeError):
                    return RespData().fail(404,f"二级标签的父级ID格式错误: {parent_id_1_str}")
                
                parent_label_1 = self.conn.get_one(LabelTreeEntity,[
                        LabelTreeEntity.Id == parent_id_1,
                        LabelTreeEntity.TenantId == item.tenantId])
                if not parent_label_1:
                        return RespData().fail(404,"一级标签名称不存在") 
                label_dim_level1 = parent_label_1.LabelLevelName
                logger.info(f"一级层级: {label_dim_level1} (ID: {parent_label_1.Id}, ParentId: {parent_label_1.ParentId})")
            else:
                return RespData().fail(404,"三级标签名称不存在")

            # 构造更新标签实体
            new_label = LabelDimensionEntity(
                Id = label.Id,
                TenantId=item.tenantId,
                LabelDimCode=item.LabelDimCode,
                LabelDimName=item.LabelDimName,
                LabelDimType=item.LabelDimType,
                LabelDimLevel1=label_dim_level1,
                LabelDimLevel2=label_dim_level2,
                LabelDimLevel3=label_dim_level3,
                LabelDimParent=item.LabelDimParent,
                LabelSample=None,
                CreatedAt=label.CreatedAt,
                UpdatedAt=now_time,
                Status=label.Status,
                IsDelete=0,
                LabelDimNameEN=item.LabelDimNameEN
            )
            # 记录修改前的值，用于详细的操作日志
            changes = []
            
            # 对比并记录各个字段的变化
            if label.LabelDimCode != item.LabelDimCode:
                changes.append(f"标签代码: {label.LabelDimCode} → {item.LabelDimCode}")
            if label.LabelDimName != item.LabelDimName:
                changes.append(f"标签名称: {label.LabelDimName} → {item.LabelDimName}")
            if label.LabelDimNameEN != item.LabelDimNameEN:
                old_name_en = label.LabelDimNameEN or "空"
                new_name_en = item.LabelDimNameEN or "空"
                changes.append(f"标签英文名称: {old_name_en} → {new_name_en}")
            if str(label.LabelDimType) != str(item.LabelDimType):
                changes.append(f"标签类型: {label.LabelDimType} → {item.LabelDimType}")
            if str(label.LabelDimParent) != str(item.LabelDimParent):
                old_parent = label.LabelDimParent or "无"
                new_parent = item.LabelDimParent or "无"
                changes.append(f"父级标签ID: {old_parent} → {new_parent}")
            
            # 层级信息变化
            level_changes = []
            if label.LabelDimLevel1 != label_dim_level1:
                old_l1 = label.LabelDimLevel1 or "空"
                new_l1 = label_dim_level1 or "空"
                level_changes.append(f"一级层级: {old_l1} → {new_l1}")
            if label.LabelDimLevel2 != label_dim_level2:
                old_l2 = label.LabelDimLevel2 or "空"
                new_l2 = label_dim_level2 or "空"
                level_changes.append(f"二级层级: {old_l2} → {new_l2}")
            if label.LabelDimLevel3 != label_dim_level3:
                old_l3 = label.LabelDimLevel3 or "空"
                new_l3 = label_dim_level3 or "空"
                level_changes.append(f"三级层级: {old_l3} → {new_l3}")
            
            self.conn.update(new_label)
            new_id = label.Id
            
            # 处理 UseType 的变化
            if item.UseType:
                new_web_dim = item.UseType
            else:       
                if item.LabelDimType == 'date':
                    new_web_dim = 'date'
                elif item.LabelDimType in ['integer', 'float']:
                    new_web_dim = 'value'
                else:
                    new_web_dim = 'list'
            
            # 查询并更新标签的web维度
            label_web = self.conn.get_one(LabelDimesionWebEntity, [
                LabelDimesionWebEntity.LabelDimCode == item.LabelDimCode,
                LabelDimesionWebEntity.TenantId == item.tenantId
            ])
            
            web_dim_changed = False
            old_web_dim = None
            if label_web:
                old_web_dim = label_web.UseType
                if label_web.UseType != new_web_dim:
                    web_dim_changed = True
                    label_web.UseType = new_web_dim
                    self.conn.update(label_web)
            else:
                old_web_dim = "未设置"
                web_dim_changed = True
                new_lable_web = LabelDimesionWebEntity(
                    TenantId=item.tenantId,
                    LabelDimCode=item.LabelDimCode,
                    UseType=new_web_dim
                )
                self.conn.insert(new_lable_web)
            
            if web_dim_changed:
                changes.append(f"使用类型(UseType): {old_web_dim} → {new_web_dim}")
            
            # 构建详细的操作记录
            operation_parts = [f"成功修改标签 (ID: {new_id}, 代码: {item.LabelDimCode})"]
            
            if changes:
                operation_parts.append("修改内容:")
                for change in changes:
                    operation_parts.append(f"  - {change}")
            
            if level_changes:
                operation_parts.append("层级变化:")
                for level_change in level_changes:
                    operation_parts.append(f"  - {level_change}")
            
            if not changes and not level_changes:
                operation_parts.append("(未检测到字段变化)")
            
            operation_details = "\n".join(operation_parts)
            
            logger.info(f"成功修改标签: {item.LabelDimName} (ID: {new_id}), 共修改 {len(changes) + len(level_changes)} 个字段")
            
            # 添加详细的操作记录
            label_record = LabelDimensionRecord(
                LabelID = new_id,
                SubmittedUser = item.UserName,
                OperationDetails = operation_details
            )
            self.conn.insert(label_record)
            return RespData().success(data='标签更新成功')

        except Exception as e:
            logger.error(f"Error occurred while updating label: {str(e)}")
            return RespData().fail(errorCode='500', errorMessage=f"标签更新失败")

    # 获取标签操作记录
    def get_log_label_records(self, tenant_id: str, curPage: int, pageSize: int):
        """
        Retrieves label operation records for a given tenant ID with pagination.
        """
        logger.debug(f"Fetching label operation records for tenant ID: {tenant_id}")
        resp = RespData()
        # condition = [LabelDimensionRecord.TenantId == tenant_id]

        total = self.conn.count(LabelDimensionRecord)

        record_list = self.conn.filter_paged(LabelDimensionRecord, curPage, pageSize,
                                                 LabelDimensionRecord.SubmissionTime.desc())

        respList = []
        for record in record_list:
            dto = {
                "ID": record.ID,
                "LabelID": record.LabelID,
                "SubmittedUser": record.SubmittedUser,
                "OperationDetails": record.OperationDetails,
                "SubmittedAt": record.SubmissionTime.strftime("%Y-%m-%d %H:%M:%S") if record.SubmissionTime else None
            }
            respList.append(dto)

        resp = resp.pagination(respList, curPage, pageSize, total)
        logger.info(f"Fetched {total} label operation records for tenant ID: {tenant_id}")
        return resp

    # 下载标签导入模板
    def download_import_template(self) -> tuple[BytesIO, str]:
        """
        下载批量导入标签的Excel模板
        
        模板包含以下列：
        - LabelDimCode: 标签代码（必填）
        - LabelDimName: 标签名称（必填）
        - LabelDimNameEN: 标签英文名称（可选）
        - LabelDimType: 标签类型（必填，如：string, integer, float, date, datetime）
        - LabelDimParent: 父级标签ID或名称（必填，可以是三级标签的ID或名称）
        - UseType: 使用类型（可选，如：list, value, date）
        """
        logger.info("开始创建标签导入模板")
        output = BytesIO()
        
        # 定义列名（带说明）
        columns = [
            "LabelDimCode/标签代码(必填)",
            "LabelDimName/标签名称(必填)",
            "LabelDimNameEN/标签英文名称(可选)",
            "LabelDimType/标签类型(必填: string/integer/float/date)",
            "LabelDimParent/父级标签ID或名称(必填，可以是ID或名称)",
            "UseType/使用类型(可选: list/value/date)"
        ]
        
        # 创建示例数据
        sample_data = {
            "LabelDimCode/标签代码(必填)": ["user_age", "user_gender", "purchase_amount"],
            "LabelDimName/标签名称(必填)": ["用户年龄", "用户性别", "购买金额"],
            "LabelDimNameEN/标签英文名称(可选)": ["User Age", "User Gender", "Purchase Amount"],
            "LabelDimType/标签类型(必填: string/integer/float/date)": ["integer", "string", "float"],
            "LabelDimParent/父级标签ID或名称(必填，可以是ID或名称)": ["用户属性", "用户属性", "消费行为"],
            "UseType/使用类型(可选: list/value/date)": ["value", "list", "value"]
        }
        
        # 创建DataFrame
        logger.info("创建示例数据DataFrame")
        df = pd.DataFrame(sample_data)
        logger.info(f"DataFrame创建成功，共 {len(df)} 行数据")
        
        # 使用xlsxwriter引擎写入Excel
        logger.info("开始写入Excel文件")
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            df.to_excel(writer, sheet_name="标签导入", index=False)
            
            # 获取workbook和worksheet对象，用于设置列宽
            workbook = writer.book
            worksheet = writer.sheets["标签导入"]
            
            # 设置列宽
            worksheet.set_column('A:A', 25)  # LabelDimCode
            worksheet.set_column('B:B', 20)  # LabelDimName
            worksheet.set_column('C:C', 25)  # LabelDimNameEN
            worksheet.set_column('D:D', 40)  # LabelDimType
            worksheet.set_column('E:E', 35)  # LabelDimParent
            worksheet.set_column('F:F', 25)  # UseType
            
            # 添加说明行（在第一行之前插入）
            # 注意：由于pandas写入后无法直接插入行，我们在数据上方添加说明
            # 可以通过冻结首行来改善用户体验
        
        output.seek(0)
        filename = f"label_import_template_{DateUtils.new_to_yyyymmddhhmmss()}.xlsx"
        file_size = len(output.getvalue())
        logger.info(f"模板文件生成成功: {filename}, 文件大小: {file_size} 字节")
        return output, filename

    # 批量导入标签
    def import_labels_from_file(
        self,
        tenant_id: str,
        user_name: str,
        file_content: bytes,
        filename: str
    ) -> RespData:
        """
        从 Excel 或 CSV 文件批量导入标签
        
        参数:
        - tenant_id: 租户ID
        - user_name: 操作用户名
        - file_content: 文件内容（字节）
        - filename: 文件名
        
        文件格式要求:
        Excel/CSV 必须包含以下列（列名不区分大小写）:
        - LabelDimCode: 标签代码（必填）
        - LabelDimName: 标签名称（必填）
        - LabelDimNameEN: 标签英文名称（可选）
        - LabelDimType: 标签类型（必填，如：string, integer, float, date）
        - LabelDimParent: 父级标签ID或名称（必填，可以是三级标签的ID或名称）
          * 通过ID指定：填写父级标签的数字ID（如：123）
          * 通过名称指定：填写父级标签的名称（如："用户属性"）
        - UseType: 使用类型（可选，如：list, value, date）
        """
        logger.info(f"开始导入标签文件: {filename}, 租户ID: {tenant_id}")
        
        # 检查文件类型
        if not filename.lower().endswith(('.xlsx', '.xls', '.csv')):
            return RespData().fail(errorCode='400', errorMessage='仅支持 Excel 文件(.xlsx/.xls) 或 CSV 文件')
        
        try:
            # 解析文件
            if filename.lower().endswith('.csv'):
                df = self._parse_csv_file(file_content)
            else:
                df = self._parse_excel_file(file_content)
            
            if df.empty:
                return RespData().fail(errorCode='400', errorMessage='文件内容为空')
            
            # 标准化列名（支持模板格式：提取 "/" 之前的部分，不区分大小写，去除空格）
            def normalize_column_name(col_name):
                """标准化列名，支持多种格式：
                - "LabelDimCode/标签代码(必填)" -> "labeldimcode"
                - "LabelDimCode" -> "labeldimcode"
                - "labeldimcode" -> "labeldimcode"
                """
                if not col_name:
                    return ""
                # 提取 "/" 之前的部分（如果有）
                if '/' in col_name:
                    col_name = col_name.split('/')[0]
                # 去除括号和说明文字（如果有）
                if '(' in col_name:
                    col_name = col_name.split('(')[0]
                # 转换为小写并去除空格
                return col_name.strip().lower()
            
            # 创建列名映射：原始列名 -> 标准化列名
            column_mapping = {}
            normalized_columns = []
            for col in df.columns:
                normalized = normalize_column_name(col)
                normalized_columns.append(normalized)
                column_mapping[normalized] = col  # 保存原始列名，用于后续访问
            
            df.columns = normalized_columns
            
            # 检查必需列
            required_columns = ['labeldimcode', 'labeldimname', 'labeldimtype', 'labeldimparent']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                return RespData().fail(
                    errorCode='400',
                    errorMessage=f'文件缺少必需列: {", ".join(missing_columns)}'
                )
            
            # 数据验证和清洗
            validation_result = self._validate_and_clean_label_data(df, tenant_id)
            if not validation_result['valid']:
                return RespData().fail(
                    errorCode='400',
                    errorMessage=f'数据验证失败: {validation_result["error"]}'
                )
            
            cleaned_df = validation_result['data']
            
            # 批量创建标签
            result = self._batch_create_labels(cleaned_df, tenant_id, user_name)
            
            return result
            
        except Exception as e:
            logger.error(f"导入标签失败: {str(e)}")
            return RespData().fail(errorCode='500', errorMessage=f'导入失败: {str(e)}')
    
    def _parse_csv_file(self, file_content: bytes) -> pd.DataFrame:
        """解析 CSV 文件"""
        try:
            # 尝试不同的编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']
            df = None
            for encoding in encodings:
                try:
                    text_content = file_content.decode(encoding)
                    df = pd.read_csv(BytesIO(text_content.encode('utf-8')))
                    break
                except (UnicodeDecodeError, Exception):
                    continue
            
            if df is None:
                raise ValueError("无法解析 CSV 文件编码")
            
            return df
        except Exception as e:
            logger.error(f"CSV 文件解析失败: {str(e)}")
            raise
    
    def _parse_excel_file(self, file_content: bytes) -> pd.DataFrame:
        """解析 Excel 文件"""
        try:
            excel_io = BytesIO(file_content)
            df = pd.read_excel(excel_io, engine='openpyxl')
            return df
        except Exception as e:
            logger.error(f"Excel 文件解析失败: {str(e)}")
            raise
    
    def _validate_and_clean_label_data(
        self,
        df: pd.DataFrame,
        tenant_id: str
    ) -> Dict[str, Any]:
        """
        验证和清洗标签数据
        
        返回:
        {
            'valid': bool,
            'data': pd.DataFrame or None,
            'error': str or None
        }
        """
        errors = []
        cleaned_rows = []
        
        # 获取所有已存在的标签代码（用于检查重复）
        existing_labels = self.conn.filter(LabelDimensionEntity, [
            LabelDimensionEntity.TenantId == tenant_id,
            LabelDimensionEntity.IsDelete != 1
        ])
        existing_codes = {label.LabelDimCode for label in existing_labels}
        
        # 获取所有有效的三级标签（用于验证父级标签）
        # 支持通过ID或名称查找
        valid_parent_labels = self.conn.filter(LabelTreeEntity, [
            LabelTreeEntity.TenantId == tenant_id
        ])
        valid_parent_ids = {label.Id for label in valid_parent_labels}
        # 构建名称到ID的映射（用于通过名称查找）
        parent_name_to_id = {label.LabelLevelName: label.Id for label in valid_parent_labels}
        
        # 验证每一行数据
        for idx, row in df.iterrows():
            row_num = idx + 2  # Excel/CSV 行号（从2开始，因为第1行是表头）
            row_errors = []
            
            # 提取字段值（处理空值）
            def get_value(key: str, default=None):
                if key not in row:
                    return default
                value = row[key]
                if pd.isna(value) or (isinstance(value, str) and value.strip() == ''):
                    return default
                return value
            
            # 验证必需字段
            label_code = get_value('labeldimcode')
            if not label_code:
                row_errors.append(f"第 {row_num} 行：标签代码不能为空")
            else:
                label_code = str(label_code).strip()
                # 检查标签代码是否已存在
                if label_code in existing_codes:
                    row_errors.append(f"第 {row_num} 行：标签代码 '{label_code}' 已存在")
            
            label_name = get_value('labeldimname')
            if not label_name:
                row_errors.append(f"第 {row_num} 行：标签名称不能为空")
            else:
                label_name = str(label_name).strip()
            
            label_type = get_value('labeldimtype')
            if not label_type:
                row_errors.append(f"第 {row_num} 行：标签类型不能为空")
            else:
                label_type = str(label_type).strip().lower()
                # 验证标签类型
                valid_types = ['string', 'integer', 'float', 'date', 'datetime']
                if label_type not in valid_types:
                    row_errors.append(
                        f"第 {row_num} 行：标签类型 '{label_type}' 无效，必须是: {', '.join(valid_types)}"
                    )
            
            label_parent = get_value('labeldimparent')
            if label_parent is None:
                row_errors.append(f"第 {row_num} 行：父级标签（ID或名称）不能为空")
            else:
                # 支持通过ID或名称查找父级标签
                label_parent_str = str(label_parent).strip()
                parent_id = None
                
                # 尝试1：按ID查找（如果是数字）
                try:
                    if isinstance(label_parent, float):
                        parent_id = int(label_parent)
                    else:
                        parent_id = int(label_parent_str)
                    
                    # 验证父级标签ID是否存在
                    if parent_id not in valid_parent_ids:
                        parent_id = None  # ID不存在，尝试按名称查找
                except (ValueError, TypeError):
                    # 不是数字，尝试按名称查找
                    parent_id = None
                
                # 尝试2：按名称查找
                if parent_id is None:
                    if label_parent_str in parent_name_to_id:
                        parent_id = parent_name_to_id[label_parent_str]
                    else:
                        row_errors.append(
                            f"第 {row_num} 行：父级标签 '{label_parent_str}' 不存在（既不是有效的ID也不是有效的名称）"
                        )
                        label_parent = None
                        continue
                
                label_parent = parent_id
            
            # 可选字段
            label_name_en = get_value('labeldimnameen', '')
            if label_name_en:
                label_name_en = str(label_name_en).strip()
            
            use_type = get_value('usetype', '')
            if use_type:
                use_type = str(use_type).strip().lower()
                # 验证使用类型
                valid_use_types = ['list', 'value', 'date']
                if use_type not in valid_use_types:
                    row_errors.append(
                        f"第 {row_num} 行：使用类型 '{use_type}' 无效，必须是: {', '.join(valid_use_types)}"
                    )
            
            # 如果有错误，记录但不处理该行
            if row_errors:
                errors.extend(row_errors)
                continue
            
            # 数据清洗：添加到清理后的数据列表
            # label_parent 此时已经是有效的ID（整数）
            cleaned_rows.append({
                'LabelDimCode': label_code,
                'LabelDimName': label_name,
                'LabelDimNameEN': label_name_en if label_name_en else '',
                'LabelDimType': label_type,
                'LabelDimParent': label_parent,  # 这里已经是转换后的ID
                'UseType': use_type if use_type else None
            })
        
        if errors:
            return {
                'valid': False,
                'data': None,
                'error': '; '.join(errors[:10])  # 最多显示10个错误
            }
        
        if not cleaned_rows:
            return {
                'valid': False,
                'data': None,
                'error': '没有有效的数据行'
            }
        
        return {
            'valid': True,
            'data': pd.DataFrame(cleaned_rows),
            'error': None
        }
    
    def _batch_create_labels(
        self,
        df: pd.DataFrame,
        tenant_id: str,
        user_name: str
    ) -> RespData:
        """批量创建标签"""
        success_count = 0
        fail_count = 0
        fail_details = []
        created_labels = []
        
        now_time = datetime.now()
        
        for idx, row in df.iterrows():
            try:
                label_code = row['LabelDimCode']
                label_name = row['LabelDimName']
                label_name_en = row['LabelDimNameEN']
                label_type = row['LabelDimType']
                label_parent = row['LabelDimParent']
                use_type = row.get('UseType')
                
                # 检查标签代码是否已存在（双重检查）
                existing_label = self.conn.get_one(LabelDimensionEntity, [
                    LabelDimensionEntity.TenantId == tenant_id,
                    LabelDimensionEntity.LabelDimCode == label_code,
                    LabelDimensionEntity.IsDelete != 1
                ])
                
                if existing_label:
                    fail_count += 1
                    fail_details.append(f"标签代码 '{label_code}' 已存在")
                    continue
                
                # 查询层级信息
                parent_label_3 = self.conn.get_one(LabelTreeEntity, [
                    LabelTreeEntity.Id == label_parent,
                    LabelTreeEntity.TenantId == tenant_id
                ])
                
                if not parent_label_3:
                    fail_count += 1
                    fail_details.append(f"标签 '{label_code}': 父级标签ID {label_parent} 不存在")
                    continue
                
                label_dim_level3 = parent_label_3.LabelLevelName
                
                # 查询二级标签（注意：ParentId是String类型，Id是BigInteger类型）
                parent_id_2_str = parent_label_3.ParentId if parent_label_3.ParentId else None
                if not parent_id_2_str:
                    fail_count += 1
                    fail_details.append(f"标签 '{label_code}': 三级标签的父级ID为空")
                    continue
                
                # 将ParentId转换为BigInteger进行比较
                try:
                    parent_id_2 = int(parent_id_2_str)
                except (ValueError, TypeError):
                    fail_count += 1
                    fail_details.append(f"标签 '{label_code}': 三级标签的父级ID格式错误: {parent_id_2_str}")
                    continue
                
                parent_label_2 = self.conn.get_one(LabelTreeEntity, [
                    LabelTreeEntity.Id == parent_id_2,
                    LabelTreeEntity.TenantId == tenant_id
                ])
                
                if not parent_label_2:
                    fail_count += 1
                    fail_details.append(f"标签 '{label_code}': 二级标签不存在 (ID: {parent_id_2})")
                    continue
                
                label_dim_level2 = parent_label_2.LabelLevelName
                
                # 查询一级标签
                parent_id_1_str = parent_label_2.ParentId if parent_label_2.ParentId else None
                if not parent_id_1_str:
                    fail_count += 1
                    fail_details.append(f"标签 '{label_code}': 二级标签的父级ID为空")
                    continue
                
                try:
                    parent_id_1 = int(parent_id_1_str)
                except (ValueError, TypeError):
                    fail_count += 1
                    fail_details.append(f"标签 '{label_code}': 二级标签的父级ID格式错误: {parent_id_1_str}")
                    continue
                
                parent_label_1 = self.conn.get_one(LabelTreeEntity, [
                    LabelTreeEntity.Id == parent_id_1,
                    LabelTreeEntity.TenantId == tenant_id
                ])
                
                if not parent_label_1:
                    fail_count += 1
                    fail_details.append(f"标签 '{label_code}': 一级标签不存在")
                    continue
                
                label_dim_level1 = parent_label_1.LabelLevelName
                
                # 创建标签实体
                new_label = LabelDimensionEntity(
                    TenantId=tenant_id,
                    LabelDimCode=label_code,
                    LabelDimName=label_name,
                    LabelDimType=label_type,
                    LabelDimLevel1=label_dim_level1,
                    LabelDimLevel2=label_dim_level2,
                    LabelDimLevel3=label_dim_level3,
                    LabelDimParent=label_parent,
                    LabelSample=None,
                    CreatedAt=now_time,
                    UpdatedAt=now_time,
                    Status=1,
                    IsDelete=0,
                    LabelDimNameEN=label_name_en if label_name_en else None
                )
                
                self.conn.insert(new_label)
                new_id = new_label.Id
                
                # 确定 UseType
                if use_type:
                    new_web_dim = use_type
                else:
                    if label_type == 'date' or label_type == 'datetime':
                        new_web_dim = 'date'
                    elif label_type in ['integer', 'float']:
                        new_web_dim = 'value'
                    else:
                        new_web_dim = 'list'
                
                # 创建 Web 维度实体
                new_label_web = LabelDimesionWebEntity(
                    TenantId=tenant_id,
                    LabelDimCode=label_code,
                    UseType=new_web_dim
                )
                self.conn.insert(new_label_web)
                
                # 记录操作日志（详细格式）
                operation_parts = [f"批量导入添加标签 (ID: {new_id}, 代码: {label_code})"]
                operation_parts.append(f"标签名称: {label_name}")
                if label_name_en:
                    operation_parts.append(f"标签英文名称: {label_name_en}")
                operation_parts.append(f"标签类型: {label_type}")
                operation_parts.append(f"使用类型(UseType): {new_web_dim}")
                operation_parts.append(f"父级标签ID: {label_parent}")
                operation_parts.append("层级信息:")
                operation_parts.append(f"  - 一级层级: {label_dim_level1 or '空'}")
                operation_parts.append(f"  - 二级层级: {label_dim_level2 or '空'}")
                operation_parts.append(f"  - 三级层级: {label_dim_level3 or '空'}")
                
                operation_details = "\n".join(operation_parts)
                
                label_record = LabelDimensionRecord(
                    LabelID=new_id,
                    SubmittedUser=user_name,
                    OperationDetails=operation_details
                )
                self.conn.insert(label_record)
                
                success_count += 1
                created_labels.append({
                    'code': label_code,
                    'name': label_name,
                    'id': new_id
                })
                
            except Exception as e:
                fail_count += 1
                error_msg = f"标签 '{row.get('LabelDimCode', '未知')}': {str(e)}"
                fail_details.append(error_msg)
                logger.error(f"创建标签失败: {error_msg}")
        
        # 构建返回结果
        result_data = {
            'total': len(df),
            'success': success_count,
            'failed': fail_count,
            'created_labels': created_labels
        }
        
        if fail_details:
            result_data['fail_details'] = fail_details[:20]  # 最多返回20个失败详情
        
        if success_count > 0:
            message = f'成功导入 {success_count} 个标签'
            if fail_count > 0:
                message += f'，失败 {fail_count} 个'
            logger.info(message)
            # 将 message 添加到 result_data 中
            result_data['message'] = message
            return RespData().success(result_data)
        else:
            return RespData().fail(
                errorCode='400',
                errorMessage=f'导入失败: 所有标签创建失败。详情: {"; ".join(fail_details[:5])}'
            )