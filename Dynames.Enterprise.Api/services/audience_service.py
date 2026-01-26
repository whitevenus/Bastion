from lib.db.pg_orm import postgres_utils
# from lib.db.sqlserver_orm import sqlserver_utils
from lib.db.clickhouse_orm import ClickHouseORM
from models.entity.user_segment import UserSegmentEntity
from models.entity.strategy.strategy_entity import StrategyEntity
from models.entity.strategy.strategy_ext_entity import StrategyExtEntity
from models.view.segment.segment_view import SegmentListView, SegmentOptionListView
from models.entity.user_entity import UserEntity
from models.input.audience_input import UploadSegmentInput, UpdateSegmentInput
from lib.utils.utils import verify_email
from lib.utils.aes_util import aesUtil
from loguru import logger
from models.response import RespData
from lib.utils.sql_util import sqlConditionUtil, PreviewSegmentInput
from sqlalchemy import and_
from datetime import datetime
import random
from lib.config import ck_tag_tbl, ck_segment_tbl, VUE_AES_KEY, AES_KEY,ck_db,MYAI
from lib.config import CKConfig
import json
import re
from lib.constants import SegmentCalcType, SegmentType, SegmentStatus, SegmentIsDelete, UploadSegmentInfoType
from lib.utils.date_util import DateUtils
from models.entity.tenant.tenant_entity import TenantEntity
from dataclasses import dataclass
from lib.thirdparty.myai_wecom_sdk import MyAiWeComClient

from typing import List,Optional
from io import BytesIO
import pandas as pd
# db = sqlserver_utils
pg = postgres_utils
ck = ClickHouseORM()

cli = MyAiWeComClient(
        client_id=MYAI.get("client_id"),
        client_secret=MYAI.get("client_secret"),
        base_url=MYAI.get("url")
    )

@dataclass
class TagValueDTO:
    tag_id: str
    dim_code: str
    tag_name: str
    tag_val: str
    label: str
class audienceService:
    def __init__(self):
        self.db = pg
        self.ck_db = ck
        self.convert_sql_util = sqlConditionUtil()
        self.ck_tag_tbl = CKConfig.ck_tag_tbl.value
        self.ck_segment_tbl = CKConfig.ck_segment_tbl.value
        self.aes_util = aesUtil(VUE_AES_KEY, AES_KEY)

    def generate_segment_id(self):
        """
        Generate a unique segment ID.

        This function generates a unique segment ID by combining the current timestamp with a random suffix.
        The ID format is YYYYMMDDHHMMSSXX, where YYYYMMDDHHMMSS is the current date and time, and XX is a two-digit random suffix.

        Returns:
            int: The generated unique segment ID.
        """
        id_pre = datetime.now().strftime("%Y%m%d%H%M%S")
        a = random.random()
        id_suffix = str(a * 100).split('.')[0].zfill(2)
        id = int(id_pre + id_suffix)
        return id
    
    def get_user_segment_list(self, tenant_id, cur_page: int, page_size: int, segment_type=None, segment_name=None,
                            create_user=None, order_by=None):
        # 构建查询条件
        conditions = [UserSegmentEntity.IsDelete == int(SegmentIsDelete.undeleted.value)]
        conditions.append(UserSegmentEntity.TenantId == tenant_id)
        ck_dbname = self.get_ckdbname(tenant_id)
        
        if segment_type is not None:
            conditions.append(UserSegmentEntity.SegmentType.ilike(f'%{segment_type}%'))
        if segment_name is not None:
            conditions.append(UserSegmentEntity.SegmentName.ilike(f'%{segment_name}%'))
        
        # 先获取分页数据
        segments = self.db.filter_paged(
            model=UserSegmentEntity, 
            page=cur_page,
            page_size=page_size, 
            order_by=order_by,
            filters=conditions
        )
        
        # 如果没有数据，直接返回空结果
        if not segments:
            total_count = self.db.count(UserSegmentEntity, conditions)
            return RespData().pagination([], cur_page, page_size, total_count)
        
        # 批量获取用户信息
        created_user_ids = list(set(segment.CreatedUserId for segment in segments))
        users_conditions = [UserEntity.UserId.in_(created_user_ids)]
        users = self.db.filter(UserEntity, users_conditions)
        user_dict = {user.UserId: user for user in users}
        
        # 批量执行CK查询
        data = []
        count_dict = {}
        
        # 构建所有CK查询
        sql_queries = []
        
        for segment in segments:
            if segment.ConditionSql:
                sql = f"SELECT count(*) FROM {ck_dbname}.{self.ck_tag_tbl} WHERE {segment.ConditionSql}"
                sql_queries.append((segment.SegmentId, sql))
        
        # 执行批量CK查询
        if sql_queries:
            for segment_id, sql in sql_queries:
                try:
                    segment_count = ck.execute(sql)
                    count_dict[segment_id] = segment_count[0][0] if segment_count else 0
                except Exception as e:
                    logger.error(f"CK query failed for segment {segment_id}: {str(e)}")
                    count_dict[segment_id] = 0
        
        # 组装结果 - 使用原来的from_entity方法，不手动创建对象
        for segment in segments:
            user = user_dict.get(segment.CreatedUserId)
            segment_count = count_dict.get(segment.SegmentId, 0)
            
            # 设置用户计数到segment对象
            segment.UserCount = segment_count
            
            # 使用原来的from_entity方法
            segment_data = SegmentListView.from_entity(user, segment)
            data.append(segment_data)
        
        # 获取总记录数
        total_count = self.db.count(UserSegmentEntity, conditions)
        res = RespData().pagination(data, cur_page, page_size, total_count)
        return res
    
    def get_user_segment_option_list(self, TenantId):

        condition1 = [UserSegmentEntity.IsDelete == SegmentIsDelete.undeleted.value
            , UserSegmentEntity.TenantId == TenantId
            , UserSegmentEntity.Status == SegmentStatus.enable.value]

        data = self.db.filter(UserSegmentEntity, condition1)
        list_view = SegmentOptionListView.toViewList(data)
        resp = RespData().success(list_view)
        return resp

    def get_json_result(self, paged_segments, ck_dbname):
        data = []
        for user, segment in paged_segments:
            segment_data = SegmentListView.from_entity(user, segment)
            logger.info(f"segment_data:{segment_data.dict()}")
            if segment.CalcType == SegmentCalcType.dynamics.value:  # non static segment
                sql_cond = segment.ConditionSql
                user_count = self.count_segment_ck(ck_dbname, where=sql_cond)
                segment_data.user_count = str(user_count)
                logger.info(f"segment_data:{segment_data.dict()}")
            data.append(segment_data.dict())
        return data

    # def _get_segment_query(self, conditions, order_by=None):
    #     # with self.db.Session() as session:
    #         # query = session.query(UserEntity, UserSegmentEntity).join(
    #         #     UserSegmentEntity, and_(UserEntity.TenantId == UserSegmentEntity.TenantId,
    #         #                             UserEntity.UserId == UserSegmentEntity.CreatedUserId))
    #     if len(conditions) > 0:
    #         query = self.db.filter(*conditions)
    #     if order_by is not None:
    #         query = self.db.filter(*conditions,order_by)
    #     else:
    #         query =  self.db.filter(*conditions,UserSegmentEntity.SegmentId.desc())
    #     return query

    def count_segment_ck(self, ck_dbname, where=None):
        logger.info(f'where:{where} ck_dbname: {ck_dbname}')
        ck_tag_tbl = ck_dbname + '.' + self.ck_tag_tbl
        try:
            cnt = self.ck_db.count(ck_tag_tbl, where=where)
            return cnt
        except Exception as e:
            # 任何异常都返回 0
            error_msg = str(e)
            logger.warning(f"ClickHouse查询失败，表: {ck_tag_tbl}，条件: {where}，错误: {error_msg}，返回 0")
            return 0
    
  

    # 若需要 TagDim 其他信息可自行补充
    # def fetch_tag_dim(...)

    # ─────────────────── 主函数 ───────────────────
    def get_dim_tag_value(self,tenant_id:str,dim_code: str) -> RespData:
        """
        根据维度字段 dim_code，返回
        • obj: {"isKeyword": bool}
        • data: List[TagValueDTO]（至多 50 条去重值）
        """
        logger.info(f"[get_dim_tag_value] 方法开始执行 - tenant_id: {tenant_id}, dim_code: {dim_code}")
        ret = RespData()
      
        try:
            logger.info(f"[get_dim_tag_value] 步骤1: 获取ClickHouse数据库名 - tenant_id: {tenant_id}")
            ck_dbname = self.get_ckdbname(tenant_id)
            logger.info(f"[get_dim_tag_value] 步骤1完成 - ck_dbname: {ck_dbname}")
        
            logger.info(f"[get_dim_tag_value] 步骤2: 构建表名 - ck_tag_tbl配置: {self.ck_tag_tbl}")
            ck_tag_tbl = ck_dbname + '.' + self.ck_tag_tbl
            logger.info(f"[get_dim_tag_value] 步骤2完成 - 完整表名: {ck_tag_tbl}")
            
            logger.info(f"[get_dim_tag_value] 步骤3: 构建SQL查询语句 - dim_code: {dim_code}")
           
           

            sql = (
                f"SELECT DISTINCT {dim_code} "
                f"FROM {ck_tag_tbl} "
                f"LIMIT 50"
            )
            logger.info(f"[get_dim_tag_value] 步骤3完成 - SQL语句: {sql}")
            
            logger.info(f"[get_dim_tag_value] 步骤4: 执行ClickHouse查询 - 开始执行SQL")
            logger.info(f"[get_dim_tag_value] 步骤4.1: 检查ClickHouse连接状态 - ck_db对象类型: {type(self.ck_db)}")
            
            try:
                # 检查连接是否存在
                if hasattr(self.ck_db, 'client'):
                    logger.info(f"[get_dim_tag_value] 步骤4.2: ClickHouse客户端存在 - 客户端类型: {type(self.ck_db.client)}")
                else:
                    logger.warning(f"[get_dim_tag_value] 步骤4.2: ClickHouse客户端不存在")
                
                logger.info(f"[get_dim_tag_value] 步骤4.3: 准备执行SQL查询")
                rows = self.ck_db.execute(sql)
                logger.info(f"[get_dim_tag_value] 步骤4完成 - 查询返回行数: {len(rows) if rows else 0}, 原始结果类型: {type(rows)}, SQL: {sql}")
                
                if rows is None:
                    logger.warning(f"[get_dim_tag_value] 警告: SQL查询返回None - SQL: {sql}")
                    rows = []
                    
            except EOFError as eof_err:
                logger.error(f"[get_dim_tag_value] EOFError: ClickHouse连接被意外关闭 - 错误: {str(eof_err)}")
                logger.error(f"[get_dim_tag_value] 这可能是因为: 1)网络连接中断 2)ClickHouse服务器关闭连接 3)查询超时")
                logger.error(f"[get_dim_tag_value] SQL语句: {sql}")
                logger.error(f"[get_dim_tag_value] 表名: {ck_tag_tbl}")
                raise
            except ConnectionError as conn_err:
                logger.error(f"[get_dim_tag_value] ConnectionError: ClickHouse连接错误 - 错误: {str(conn_err)}")
                logger.error(f"[get_dim_tag_value] SQL语句: {sql}")
                logger.error(f"[get_dim_tag_value] 表名: {ck_tag_tbl}")
                raise
            except Exception as query_err:
                logger.error(f"[get_dim_tag_value] 查询执行异常 - 异常类型: {type(query_err).__name__}, 错误: {str(query_err)}")
                logger.error(f"[get_dim_tag_value] SQL语句: {sql}")
                logger.error(f"[get_dim_tag_value] 表名: {ck_tag_tbl}")
                logger.error(f"[get_dim_tag_value] 异常详情:", exc_info=query_err)
                raise

            logger.info(f"[get_dim_tag_value] 步骤5: 处理查询结果 - 开始构建TagValueDTO列表")
            tag_list: List[TagValueDTO] = []
            for idx, row in enumerate(rows, start=0):
                try:
                    logger.debug(f"[get_dim_tag_value] 处理第{idx}行 - 原始行数据: {row}, 类型: {type(row)}")
                    # 处理不同的返回格式
                    if isinstance(row, (list, tuple)):
                        val = row[0] if len(row) > 0 else None
                    else:
                        val = row
                    
                    label = str(val) if val is not None else ""
                    if not label:
                        label = str(val)
                    
                    tag_dto = TagValueDTO(
                        tag_id=f"{dim_code}_{idx}",
                        dim_code=dim_code,
                        tag_name=dim_code,
                        tag_val=str(val),
                        label=label
                    )
                    tag_list.append(tag_dto)
                    logger.debug(f"[get_dim_tag_value] 第{idx}行处理完成 - tag_val: {str(val)}, label: {label}")
                except Exception as row_exc:
                    logger.error(f"[get_dim_tag_value] 处理第{idx}行数据时出错 - 行数据: {row}, 错误: {str(row_exc)}", exc_info=row_exc)
                    continue

            logger.info(f"[get_dim_tag_value] 步骤5完成 - 共生成{len(tag_list)}个TagValueDTO对象")
            logger.info(f"[get_dim_tag_value] 步骤6: 构建成功响应")
            response = ret.success(tag_list)
            logger.info(f"[get_dim_tag_value] 步骤6完成 - TagDim返回结果数量: {len(tag_list)}")
            logger.info(f"[get_dim_tag_value] 方法执行成功 - tenant_id: {tenant_id}, dim_code: {dim_code}")
            return response

        except EOFError as eof_exc:
            logger.error(f"[get_dim_tag_value] EOFError异常 - tenant_id: {tenant_id}, dim_code: {dim_code}")
            logger.error(f"[get_dim_tag_value] 错误详情: {str(eof_exc)}")
            logger.error(f"[get_dim_tag_value] EOFError通常表示: ClickHouse连接被意外中断")
            logger.error(f"[get_dim_tag_value] 可能原因: 网络问题、服务器关闭连接、查询超时、表不存在或字段不存在")
            logger.error(f"[get_dim_tag_value] 请检查: 1)ClickHouse服务状态 2)网络连接 3)表名和字段名是否正确")
            response = ret.fail(errorCode='500', errorMessage=f"ClickHouse连接错误: 连接被中断，请检查网络或表字段是否存在 - {dim_code}")
            return response
        except ConnectionError as conn_exc:
            logger.error(f"[get_dim_tag_value] ConnectionError异常 - tenant_id: {tenant_id}, dim_code: {dim_code}")
            logger.error(f"[get_dim_tag_value] 错误详情: {str(conn_exc)}")
            logger.error(f"[get_dim_tag_value] ConnectionError通常表示: ClickHouse连接问题")
            response = ret.fail(errorCode='500', errorMessage=f"ClickHouse连接错误: 无法连接到数据库 - {dim_code}")
            return response
        except Exception as exc:
            logger.error(f"[get_dim_tag_value] 方法执行失败 - tenant_id: {tenant_id}, dim_code: {dim_code}", exc_info=exc)
            logger.error(f"[get_dim_tag_value] 异常类型: {type(exc).__name__}, 异常消息: {str(exc)}")
            logger.error(f"[get_dim_tag_value] 异常堆栈:", exc_info=True)
            error_msg = f"标签库查询失败：{str(exc)}"
            if "EOF" in str(exc) or "connection" in str(exc).lower():
                error_msg = f"ClickHouse连接错误，请检查网络连接和数据库状态"
            response = ret.fail(errorCode='500', errorMessage=error_msg)
            return response

    # ─────────────────── 主函数 ───────────────────
    def search_tag_val(self,tenant_id:str,dim_code: str, keyword: str) -> RespData:
        """
        在 ClickHouse 中模糊查询 dim_code 字段，返回至多 50 条去重结果
        :param dim_code: 维度字段名
        :param keyword:  关键词
        """
        resp = RespData()
        ck_dbname = self.get_ckdbname(tenant_id)
    
        ck_tag_tbl = ck_dbname + '.' + self.ck_tag_tbl
        where_clause = f"{dim_code} LIKE %(kw)s "
        params = {"kw": f"%{keyword}%"}

        sql = (
            f"SELECT DISTINCT {dim_code} "
            f"FROM {ck_tag_tbl} "
            f"WHERE {where_clause} "
            f"LIMIT 50"
        )

        try:
            logger.debug("SQL → %s  %s", sql, params)
            rows = self.ck_db.execute(sql, params)

            tag_list: List[TagValueDTO] = []
            for idx, (tag_val,) in enumerate(rows, start=1):
                tag_list.append(
                    TagValueDTO(
                        tag_id=f"{dim_code}_{idx}",
                        dim_code=dim_code,
                        tag_name=dim_code,
                        tag_val=str(tag_val),
                        label=str(tag_val),
                    )
                )
            response = resp.success(tag_list)
            logger.info(f"search_tag_val 返回结果: {tag_list}")
            return response

        except Exception as exc:
            logger.error("search_tag_val 查询失败", exc_info=exc)
            return resp
    

    def convert2sql_cond(self, preview_input: PreviewSegmentInput, tenant_id: str = None):
        logger.info(f'preview_input:{preview_input}')
        
        # 验证标签状态：如果提供了 tenant_id，检查所有使用的标签是否启用
        if tenant_id:
            from models.entity.label.label_dimension_entity import LabelDimensionEntity
            # 提取所有使用的标签代码
            label_codes = set()
            for filter_group in preview_input.filters:
                for single_filter in filter_group.filter:
                    if single_filter.dim:
                        label_codes.add(single_filter.dim)
            
            # 检查标签状态：查找禁用或删除的标签
            if label_codes:
                from sqlalchemy import or_
                conditions = [
                    LabelDimensionEntity.TenantId == tenant_id,
                    LabelDimensionEntity.LabelDimCode.in_(list(label_codes)),
                    or_(
                        LabelDimensionEntity.Status != 1,
                        LabelDimensionEntity.IsDelete == 1
                    )
                ]
                disabled_labels = self.db.filter(LabelDimensionEntity, conditions)
                if disabled_labels:
                    disabled_codes = [label.LabelDimCode for label in disabled_labels]
                    logger.warning(f"Found disabled or deleted labels in query: {disabled_codes}")
                    raise ValueError(f"查询条件中包含已禁用或已删除的标签: {', '.join(disabled_codes)}")
        
        sql_condition = self.convert_sql_util.process_filters(preview_input)
        logger.info(f'sql_condition:{sql_condition}')
        return sql_condition

    def preview_count(self, preview_input: PreviewSegmentInput, tenant_id):
        ck_dbname = self.get_ckdbname(tenant_id)
        try:
            sql_condition = self.convert2sql_cond(preview_input, tenant_id)
            logger.info(f"sql_condition:{sql_condition}")
            cnt = self.count_segment_ck(ck_dbname, where=sql_condition)
            res = RespData().success(cnt)
            return res
        except ValueError as e:
            # 标签验证失败
            logger.error(f"Label validation failed: {str(e)}")
            return RespData().fail(errorCode='400', errorMessage=str(e))
        except Exception as e:
            logger.error(f"preview_count failed: {str(e)}")
            return RespData().fail(errorCode='500', errorMessage=f"查询失败: {str(e)}")

    def get_segment_rule_by_id(self, tenant_id, segment_id):
        data = self.get_segment_entity(tenant_id, segment_id)
        logger.info(f'data:{data}')
        if len(data) == 0:
            res = RespData().fail(errorCode='400', errorMessage='segment not exist')
            return res
        tag_cnd = data[0].ConditionFilter
        res = RespData().success(tag_cnd)
        return res

    def get_segment_entity(self, tenant_id, segment_id)->UserSegmentEntity:
        condition = [UserSegmentEntity.SegmentId == segment_id, UserSegmentEntity.TenantId == tenant_id]
        data = self.db.filter(UserSegmentEntity, condition)
        return data

    def del_segment(self, tenant_id, user_id, segment_id):
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
        data = self.get_segment_entity(tenant_id, segment_id)
        if len(data) == 0:
            res = RespData().fail(errorCode='400', errorMessage='segment not exist')
            return res
        entity = data[0]
        logger.info(f' entity before {entity}')
        entity.IsDelete = SegmentIsDelete.deleted.value
        entity.UpdatedAt = now_date
        entity.UpdatedUserId = user_id
        logger.info(entity)
        self.db.update(entity)
        res = RespData().success('delete segment successfully')
        return res

    def get_ckdbname(self, tenant_id):
        """
        Retrieves the ClickHouse database name based on the tenant ID.
        This method fetches the tenant entity from the database and returns the ClickHouse database name.
        Args:
            tenant_id (str): The ID of the tenant.
        Returns:
            str: The ClickHouse database name if found, otherwise None.
        Raises:
            None:This method does not raise any exceptions but logs an error if the tenant is not
        """
        # filters = [
        #     TenantEntity.TenantId == tenant_id
        # ]
        # strategy = self.db.filter(TenantEntity, filters)

        return ck_db

    def update_or_create_segment(self, tenant_id, user_id, update_segment_input: UpdateSegmentInput):
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
        upd_type = update_segment_input.upd
        sql_cnd = json.loads(update_segment_input.filter_group)
        logger.info(f'sql_cnd:{sql_cnd}')
        sql_cnd = PreviewSegmentInput.model_validate(sql_cnd)
        
        # 使用 convert2sql_cond 验证标签状态
        try:
            sql_condition = self.convert2sql_cond(sql_cnd, tenant_id)
        except ValueError as e:
            # 标签验证失败
            logger.error(f"Label validation failed in update_or_create_segment: {str(e)}")
            return RespData().fail(errorCode='400', errorMessage=str(e))
        
        tag_cnd = update_segment_input.tag_cnd

        ck_dbname = self.get_ckdbname(tenant_id)
        user_count = self.count_segment_ck(ck_dbname, where=sql_condition)

        logger.info(f'upd_type:{upd_type}')
        if str(upd_type) == "0":  # add new
            logger.info('start to add a new segment')
            segment_id = self.generate_segment_id()
            entity = UserSegmentEntity(
                SegmentId=segment_id,
                SegmentName=update_segment_input.group_name,
                SegmentType=SegmentType.normal.value,  # 1:normal segment
                TenantId=tenant_id,
                CalcType=update_segment_input.calc_type,
                ConditionFilter=tag_cnd,
                ConditionSql=sql_condition,
                UserCount=user_count,
                Status=int(SegmentStatus.enable.value),
                CreatedUserId=user_id,
                CreatedAt=now_date,
                UpdatedUserId=user_id,
                UpdatedAt=now_date,
                IsDelete=int(SegmentIsDelete.undeleted.value),
                Sync3Party=update_segment_input.Sybc3Party 
            )
            print(f'update_segment_input.Sybc3Party:{update_segment_input.Sybc3Party}')
            self.db.insert(entity)
            if update_segment_input.Sybc3Party == 1:
                audience_service.sync_3_party(tenant_id,user_id,segment_id)
        else:  # update
            segment_id = update_segment_input.group_id
            entity_lst = self.get_segment_entity(tenant_id, segment_id)
            logger.info(f'entity_lst:{entity_lst}')
            if len(entity_lst) > 0:
                entity = entity_lst[0]
            else:
                raise Exception('segment not exist')

            new_entity = UserSegmentEntity(
                Id=entity.Id,
                SegmentId=entity.SegmentId,
                TenantId=tenant_id,
                SegmentName=update_segment_input.group_name,
                SegmentType=entity.SegmentType,  # 1:normal segment # 2: upload
                CalcType=update_segment_input.calc_type,
                ConditionSql=sql_condition,
                ConditionFilter=tag_cnd,
                UserCount=user_count,
                CreatedAt=entity.CreatedAt,
                UpdatedAt=now_date,
                Status=entity.Status,
                IsDelete=entity.IsDelete,
                CreatedUserId=entity.CreatedUserId,
                ValueType=entity.ValueType,
                UpdatedUserId=user_id,
                Sync3Party=update_segment_input.Sybc3Party 
            )
            logger.info(f'start to update segment')
            self.db.update(new_entity)
            if update_segment_input.Sybc3Party == 1:
                audience_service.sync_3_party(tenant_id,user_id,segment_id)
            logger.info(f'finish to update segment')
            try:
                strategy_entities = self.db.filter(
                    StrategyEntity, 
                    filters=[StrategyEntity.SegmentId == segment_id]
                )
                if not strategy_entities:
                    logger.info(f'No StrategyEntity found for segment_id: {segment_id}')
                else:
                    logger.info(f'Found {len(strategy_entities)} StrategyEntity records for segment_id: {segment_id}')
                    
                    for strategy_entity in strategy_entities:
                        strategy_id = strategy_entity.StrategyId
                        logger.info(f'Processing StrategyId: {strategy_id}')
                        
                        # 查询对应的StrategyExt记录
                        strategy_exts = self.db.filter(
                            StrategyExtEntity,
                            filters=[StrategyExtEntity.StrategyId == strategy_id]
                        )
                        
                        if not strategy_exts:
                            logger.warning(f'No StrategyExt found for StrategyId: {strategy_id}')
                            continue
                        
                        # 更新每个StrategyExt记录的Constraint字段
                        for strategy_ext in strategy_exts:
                            strategy_ext.Constraint = sql_condition
                            strategy_ext.UpdatedAt = now_date
                            
                            # 使用update方法更新记录
                            self.db.update(strategy_ext)
                            logger.info(f'Updated StrategyExt Constraint for StrategyId: {strategy_id}')
                
                            logger.info('Successfully updated all related StrategyExt constraints')
            except Exception as e:
                logger.error(f"Error querying StrategyEntity: {e}")
                strategy_entities = []
        
        if update_segment_input.calc_type == SegmentCalcType.static.value:  # static segment
            ck_segment_tbl = ck_dbname + '.' + self.ck_segment_tbl
            ck_tag_tbl = ck_dbname + '.' + self.ck_tag_tbl
            self.ck_db.delete(ck_segment_tbl, where=segment_id)
            member_id_lst = self.ck_db.select(ck_tag_tbl, columns='member_id', where=sql_condition)
            data = []
            for id_val in member_id_lst:
                ck_output = {'segment_id': segment_id,
                             'member_id': str(id_val[0]),
                             'data_type': 'static',
                             'dt': datetime.today().date()}
                data.append(ck_output)
            self.ck_db.insert(ck_segment_tbl, data=data)

        res = RespData().success('update segment successfully')
        return res

    def disable_segment(self, tenant_id, user_id, segment_disable_input):
        logger.info(f'disable_segment in service')
        logger.info(segment_disable_input)
        segment_id = segment_disable_input.segmentId
        status = segment_disable_input.is_disabled

        logger.info(f"segment_id:{segment_id}")
        data = self.get_segment_entity(tenant_id, segment_id)
        if len(data) == 0:
            res = RespData().fail(errorCode='400', errorMessage='segment not exist')
            return res
        else:
            entity = data[0]
        
        # 如果启用人群，需要检查使用的标签是否都被启用
        if str(status) == SegmentStatus.enable.value:  # 启用人群
            from models.entity.label.label_dimension_entity import LabelDimensionEntity
            from sqlalchemy import or_
            
            # 提取人群使用的所有标签代码
            label_codes = set()
            
            # 从 ConditionFilter (JSON) 中提取
            if entity.ConditionFilter:
                try:
                    filter_data = json.loads(entity.ConditionFilter)
                    def extract_labels(data):
                        if isinstance(data, dict):
                            if 'filters' in data:
                                for filter_group in data['filters']:
                                    if 'filter' in filter_group:
                                        for single_filter in filter_group['filter']:
                                            if single_filter.get('dim'):
                                                label_codes.add(single_filter.get('dim'))
                        elif isinstance(data, list):
                            for item in data:
                                extract_labels(item)
                    extract_labels(filter_data)
                except (json.JSONDecodeError, Exception) as e:
                    logger.debug(f"Failed to parse ConditionFilter for segment {segment_id}: {str(e)}")
            
            # 从 ConditionSql (SQL字符串) 中提取（使用正则表达式）
            if entity.ConditionSql:
                # 匹配所有可能的标签代码（单词边界）
                # 这里需要先获取所有标签代码，然后检查哪些在 SQL 中
                all_labels = self.db.filter(LabelDimensionEntity, [
                    LabelDimensionEntity.TenantId == tenant_id
                ])
                for label in all_labels:
                    pattern = r'\b' + re.escape(label.LabelDimCode) + r'\b'
                    if re.search(pattern, entity.ConditionSql):
                        label_codes.add(label.LabelDimCode)
            
            # 检查是否有标签被禁用或删除
            if label_codes:
                conditions = [
                    LabelDimensionEntity.TenantId == tenant_id,
                    LabelDimensionEntity.LabelDimCode.in_(list(label_codes)),
                    or_(
                        LabelDimensionEntity.Status != 1,
                        LabelDimensionEntity.IsDelete == 1
                    )
                ]
                disabled_labels = self.db.filter(LabelDimensionEntity, conditions)
                if disabled_labels:
                    disabled_codes = [label.LabelDimCode for label in disabled_labels]
                    logger.warning(f"Found disabled or deleted labels in segment {segment_id}: {disabled_codes}")
                    return RespData().fail(
                        errorCode='400', 
                        errorMessage=f"无法启用人群：使用的标签中有已禁用或已删除的标签: {', '.join(disabled_codes)}"
                    )
        
        entity.Status = status
        entity.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
        entity.UpdatedUserId = user_id
        if str(status) == SegmentStatus.enable.value:
            comment = 'undisable'
        else:
            comment = 'disable'
        logger.info(f'start to {comment} the segment {segment_id}')
        self.db.update(entity)
        logger.info(f'finish to {comment} the segment {segment_id}')
        res = RespData().success(f'{comment} segment successfully {segment_id}')
        return res
    
    def sync_3_party(self, tenant_id: str, user_id: int, segment_id: str):
        """
        调用三方接口创建人群包 → 回写本地 Segment.CrowdPackId。
        """
        logger.info("segment_id: %s", segment_id)

        # 1) 查分群
        rows = self.get_segment_entity(tenant_id, segment_id)
        if not rows:
            return RespData().fail(errorCode="400", errorMessage="segment not exist")
        entity = rows[0]

        # 2) 调三方接口
        try:
            resp: dict = cli.create_crowd_package(
                name=entity.SegmentName,
                period_type="DAILY",
            )
            logger.info(resp)
            crowd_pack_id = resp.get("crowdPackId")
        except Exception as exc:
            error_msg = str(exc)
            logger.error("create_crowd_package failed: {}", error_msg)
            logger.exception("create_crowd_package exception details")
            # 如果是认证错误，提供更详细的错误信息
            if "Token error" in error_msg or "invalid_client" in error_msg:
                return RespData().fail(
                    errorCode="401", 
                    errorMessage=f"第三方API认证失败: {error_msg}。请检查 MYAI_CLIENT_ID 和 MYAI_CLIENT_SECRET 配置"
                )
            return RespData().fail(
                errorCode="500", 
                errorMessage=f"创建人群包失败: {error_msg}"
            )

        if not crowd_pack_id:  # 理论上不会走到，但防御一下
            logger.error("create_crowd_package returned no crowdPackId: %s", resp)
            return RespData().fail(errorCode="500", errorMessage="no crowdPackId")

        # 3) 回写本地
        entity.Sync3Party = 1
        entity.CrowdPackId = crowd_pack_id          # ★ 赋值关键字段
        entity.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
        entity.UpdatedUserId = user_id

        logger.info("start set Sync3Party/CrowdPackId for segment %s", segment_id)
        self.db.update(entity)
        logger.info("finish set Sync3Party=1, CrowdPackId=%s for segment %s", crowd_pack_id, segment_id)

        # 4) 返回成功
        data = {"segmentId": segment_id, "crowdPackId": crowd_pack_id}
        return RespData().success(data)



    def upload_segment(self, tenantId, UserId, upload_input: UploadSegmentInput):
        """
        Upload user segment data.

        This function processes the uploaded user information including encryption, verification, and storage.
        After successful upload, it returns the segment ID.

        Parameters:
        - tenantId (str): Tenant ID.
        - UserId (int): User ID.
        - upload_input (UploadSegmentInput): Input object containing the list of user information and type.

        Returns:
        - RespData: Response with the generated segment ID upon successful upload.
        """
        logger.info(f"start to upload_input:{upload_input}")
        segment_id = self.generate_segment_id()
        data = []
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
        dt = DateUtils.new_date()
        for id_val in upload_input.info_val_list:
            verify_flag = True
            if upload_input.info_type == UploadSegmentInfoType.phone.value:
                # verify_flag = verify_phone_number(id_val)
                pass
            elif upload_input.info_type == UploadSegmentInfoType.email.value:
                verify_flag = verify_email(id_val.strip())

            if verify_flag:
                id_val = self.aes_util.encrypt_backend(id_val.strip())
                ck_output = {'segment_id': segment_id,
                             'member_id': str(id_val),
                             'data_type': 'upload',
                             'dt': dt}
                data.append(ck_output)
        # insert into ck
        logger.info("start to insert the upload segment into ck")
        logger.info(data)
        if len(data) > 0:
            ck_dbname = self.get_ckdbname(tenantId)
            ck_segment_tbl = ck_dbname + '.' + self.ck_segment_tbl
            self.ck_db.insert(ck_segment_tbl, data)
            logger.info(f"finished to insert the upload segment into ck")
        else:
            res = RespData().fail(errorCode='400', errorMessage='upload segment is empty please check the input')
            return res
        logger.info(f"start to insert the upload segment into usersegment")
        # insert into usersegment default is '0' for status meaning not available
        segment_entity = UserSegmentEntity(
            TenantId=tenantId,
            CreatedUserId=UserId,
            UpdatedUserId=UserId,
            SegmentId=segment_id,
            SegmentName=upload_input.group_name,
            SegmentType=SegmentType.upload.value,  # upload people
            CreatedAt=now_date,
            Status=SegmentStatus.enable.value,
            CalcType=SegmentCalcType.static.value,  # static
            UserCount=len(upload_input.info_val_list),
            UpdatedAt=now_date,
            IsDelete=SegmentIsDelete.undeleted.value,
            ValueType=upload_input.info_type
        )
        self.db.insert(segment_entity)
        logger.info(f"finished to insert the upload segment into usersegment")
        res = RespData().success(segment_id)
        return res

    def check_segment_usedcnt(self, tenant_id, segment_id):
        logger.info(f"segment_id:{segment_id}")
        condition = [StrategyEntity.SegmentId == segment_id, StrategyEntity.TenantId == tenant_id,
                     StrategyEntity.IsDelete == 0]
        cnt = self.db.count(StrategyEntity, condition)
        res = RespData().success(cnt)
        logger.info(f"get used segment {res}")
        return res
    
    def CopySegment(self, segment_id: int, segment_name: str):
        """
        复制人群
        """
        logger.info(f"Copying segment {segment_id} with new name '{segment_name}'")
        # Retrieve the original segment entity
        original_segment = self.db.get_unique(UserSegmentEntity, [UserSegmentEntity.SegmentId == segment_id])
        logger.info(f"original_segment:{original_segment}")
        # Check if the original segment exists
        if not original_segment:
            return RespData().fail(errorCode='400', errorMessage='Segment not found')
        # Create a new segment entity with the same properties
        new_segment_id = self.generate_segment_id()
        new_segment = UserSegmentEntity(
            SegmentId=new_segment_id,       
            SegmentName=segment_name,
            SegmentType=original_segment.SegmentType,  # Keep the same type
            TenantId=original_segment.TenantId,  # Keep the same tenant ID
            CalcType=original_segment.CalcType,  # Keep the same calculation type
            ConditionFilter=original_segment.ConditionFilter,  # Keep the same filter
            ConditionSql=original_segment.ConditionSql,  # Keep the same SQL condition
            UserCount=original_segment.UserCount,  # Keep the same user count
            Status=original_segment.Status,  # Keep the same status
            CreatedUserId=original_segment.CreatedUserId,  # Set the user who created the copy
            CreatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),  # Set the current time as created time
            UpdatedUserId=original_segment.UpdatedUserId,  # Set the user who updated the copy
            UpdatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),  # Set the current time as updated time
            IsDelete=original_segment.IsDelete,  # Set as not deleted
            ValueType=original_segment.ValueType,  # Keep the same value type
            Sync3Party=original_segment.Sync3Party,  # Keep the same sync status
            CrowdPackId=original_segment.CrowdPackId  # Keep the same crowd pack ID
        )
        # 确保新实体的 Id 属性为 None，让数据库自动生成
        if hasattr(new_segment, 'Id'):
            new_segment.Id = None
        # Insert the new segment entity into the database
        self.db.insert(new_segment)
        logger.info(f"Segment {segment_id} copied successfully to new segment {new_segment_id}")
        # Return the new segment ID
        return RespData().success(new_segment_id)
        
    def export_segments(
        self,
        tenant_id: str,
        status: int | None = None,
    ) -> tuple[BytesIO, str]:
        """导出人群包信息及 where 条件。"""
        filters = [
            UserSegmentEntity.TenantId == tenant_id,
            UserSegmentEntity.IsDelete == '0',
        ]
        if status not in (None, "", "null"):
            filters.append(UserSegmentEntity.Status == int(status))

        segments = self.db.filter(
            UserSegmentEntity,
            filters,
            UserSegmentEntity.CreatedAt.desc(),
        )

        rows = []
        for segment in segments:
            rows.append(
                {
                    "SegmentId": segment.SegmentId,
                    "SegmentName": segment.SegmentName,
                    "SegmentType": segment.SegmentType,
                    "CalcType": segment.CalcType,
                    "Status": segment.Status,
                    "UserCount": segment.UserCount,
                    "ConditionSql": segment.ConditionSql or "",
                    "CreatedAt": DateUtils.convert_to_yyyy_mm_ddhhmmss(segment.CreatedAt),
                    "UpdatedAt": DateUtils.convert_to_yyyy_mm_ddhhmmss(segment.UpdatedAt),
                }
            )

        df = pd.DataFrame(rows, columns=[
            "SegmentId",
            "SegmentName",
            "SegmentType",
            "CalcType",
            "Status",
            "UserCount",
            "ConditionSql",
            "CreatedAt",
            "UpdatedAt",
        ])

        output = BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            df.to_excel(writer, sheet_name="Segments", index=False)
        output.seek(0)

        filename = f"segment_export_{DateUtils.new_to_yyyymmddhhmmss()}.xlsx"
        return output, filename

# 在类定义之后创建实例
audience_service = audienceService()
        
