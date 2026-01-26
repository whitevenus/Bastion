from lib.db.pg_orm import postgres_utils
# from lib.db.sqlserver_orm import sqlserver_utils
from lib.db.clickhouse_orm import ClickHouseORM
from loguru import logger
from models.response import RespData
from datetime import datetime
from models.entity.unsubscribe_entity import UnSubscribeEntity
from models.view.unsubscribe_view import UnSubscribeListView, AddUnSubscribeByFileView
from models.input.unsubsrcibe_input import AddUnSubscribeInput
from io import BytesIO
import pandas as pd
from lib.utils.utils import read_content
from lib.config import default_timezone
import pytz
from fastapi import HTTPException

timezone = pytz.timezone(default_timezone)

# db = sqlserver_utils
db = postgres_utils


class unSubcribeService:

    def __init__(self):
        self.db = db
        self.ck_db = ClickHouseORM()

    def get_unsubscribe_list(self, tenant_id, cur_page: int, page_size: int, unsubscribe_Value=None, value_type=None,
                             create_user=None, order_by=None):
        """
        Retrieve a paginated list of unsubscribe items based on the provided filters.

        Args:
            tenant_id (str): The ID of the tenant.
            cur_page (int): The current page number for pagination.
            page_size (int): The number of items per page.
            unsubscribe_Value (str, optional): The value to filter unsubscribe items by. Defaults to None.
            value_type (str, optional): The type of the unsubscribe value to filter by. Defaults to None.
            create_user (int, optional): The ID of the user who created the unsubscribe items to filter by. Defaults to None.
            order_by (sqlalchemy.sql.elements.BinaryExpression, optional): The order criteria for the results. Defaults to descending order by creation time.

        Returns:
            RespData: The response data containing the list of unsubscribe items.
        """
        condition = [UnSubscribeEntity.IsDelete == '0', UnSubscribeEntity.TenantId == tenant_id]
        if unsubscribe_Value:
            condition.append(
                UnSubscribeEntity.SubscribeValue.ilike(f'%{unsubscribe_Value}%'))
        if value_type:
            condition.append(UnSubscribeEntity.ValueType.ilike(f'%{value_type}%'))
        if not order_by:
            order_by = UnSubscribeEntity.CreatedAt.desc()
        try:
            with self.db.Session() as session:
                query = session.query(UnSubscribeEntity)
                if len(condition) > 0:
                    query = query.filter(*condition).order_by(order_by)

                unsubcribe_list = query.offset((cur_page - 1) * page_size).limit(page_size).all()

                data = []
                for unsubcribe_item in unsubcribe_list:
                    output_ele = UnSubscribeListView.from_entity(unsubcribe_item)
                    if output_ele.block_type:
                        # 先检查是否是字符串，如果是才进行解析
                        if isinstance(output_ele.block_type, str):
                            if output_ele.block_type.startswith('{') and output_ele.block_type.endswith('}'):
                                # 去除大括号并按逗号分割
                                block_type_str = output_ele.block_type.strip('{}')
                                output_ele.block_type = block_type_str.split(',') if block_type_str else []
                            else:
                                # 尝试JSON格式解析或其他格式
                                try:
                                    import json
                                    output_ele.block_type = json.loads(output_ele.block_type)
                                except:
                                    # 如果不是JSON格式，保持原样
                                    output_ele.block_type = [output_ele.block_type]
                        # 如果已经是列表，就不需要再处理
                        elif isinstance(output_ele.block_type, list):
                            # 确保列表中的元素都是字符串
                            output_ele.block_type = [str(item) for item in output_ele.block_type]
                        
                        print(output_ele.block_type)
                        
                    data.append(output_ele.dict())
                totalCount = query.count()  # 应该查询总记录数，而不是当前页的数据数量
                res = RespData().pagination(data, cur_page, page_size, totalCount)
                return res
        except Exception as e:
            logger.error(e)
            return RespData().fail(errorCode=500, errorMessage='Failed to retrieve unsubscribe items')

    def _add_unsubscribe_item(self, tenant_id, user_id, unsubscribe_value, value_type, block_type,effective_date=None,
                              expiring_date=None):
        """
        Helper function to add an unsubscribe item to the database.

        Args:
            tenant_id (int): The ID of the tenant.
            user_id (int): The ID of the user performing the operation.
            unsubscribe_value (str): The value to unsubscribe.
            value_type (str): The type of the unsubscribe value.
            effective_date (datetime, optional): The start date of the unsubscribe period. Defaults to None.
            expiring_date (datetime, optional): The end date of the unsubscribe period. Defaults to None.

        Returns:
            tuple: A tuple containing a boolean indicating success and a response message.
        """
        condition = [
            UnSubscribeEntity.IsDelete == 0,
            UnSubscribeEntity.TenantId == tenant_id,
            UnSubscribeEntity.SubscribeValue == unsubscribe_value,
            UnSubscribeEntity.ValueType == value_type
        ]
        data = self.db.filter(UnSubscribeEntity, filters=condition)
        if len(data) > 0:
            logger.info(data[0].as_dict())
            logger.info(f'Save failed, error reason: the valid {value_type} {unsubscribe_value} already exists')
            return False, RespData().fail(errorCode=402,
                                          errorMessage='Save failed, error reason: the valid mobile phone number already exists')

        update_time = datetime.now(timezone)
        if effective_date is None:
            effective_date = update_time
        if expiring_date is None:
            expiring_date = datetime.max

        entity = UnSubscribeEntity(
            TenantId=tenant_id,
            UnSubscribeStartTime=effective_date,
            UnSubscribeEndTime=expiring_date,
            SubscribeValue=unsubscribe_value,
            IsDelete=0,
            CreatedAt=update_time,
            UpdatedAt=update_time,
            CreatedUserId=user_id,
            UpdatedUserId=user_id,
            ValueType=value_type,
            BlockType=block_type
        )
        logger.info(f"entity:{entity.as_dict()}")
        self.db.insert(entity)
        return True, RespData().success(data='')
    # 通过手机号去查询member_id，映射表：mid_phone_mapping,黑名单表：BlackList,在把member_id插入到BlackList表中
    def add_unsubscribe_ck(self, unsubscribe_value, block_type):
        """
        使用ORM封装的方法添加黑名单
        支持一个手机号对应多个member_id的情况
        block_type: 黑名单类型数字列表，如 [1,2,3] 对应不同的黑名单类型
        1: is_sms_blacklist (提醒)
        2: is_email_blacklist (邮件)
        4: is_coupon_blacklist (塞券)
        5: is_qiwei_blacklist (企微)
        6: is_dingyuehao_blacklist (订阅号)
        7: is_media_blacklist (媒体投放)
        """
        try:
            # 查询所有对应的member_id
            result = self.ck_db.select('mid_phone_mapping', 'mid', f"phone = '{unsubscribe_value}'")
            
            if result:
                member_ids = [row[0] for row in result]  # 提取所有member_id
                logger.info(f"找到手机号 {unsubscribe_value} 对应的member_id: {member_ids}")
                
                added_count = 0  # 记录成功添加的数量
                already_exist_count = 0  # 记录已存在的数量
                
                # 定义数字到字段的映射
                block_type_mapping = {
                    '1': 'is_sms_blacklist',
                    '2': 'is_email_blacklist', 
                    '4': 'is_coupon_blacklist',
                    '5': 'is_qiwei_blacklist',
                    '6': 'is_dingyuehao_blacklist',
                    '7': 'is_media_blacklist'
                }
                
                # 遍历所有找到的member_id
                for member_id in member_ids:
                    # 检查是否已在黑名单中
                    count = self.ck_db.count('BlackList', f"member_id = '{member_id}'")
                    logger.info(f"member_id: {member_id} 在黑名单中的数量: {count} (type: {type(count).__name__})")
                    
                    if count == 0:
                        # 构建插入数据 - 只设置member_id和对应的黑名单类型字段
                        data = {'member_id': member_id}
                        
                        # 设置所有黑名单类型字段的默认值
                        for field in block_type_mapping.values():
                            data[field] = 0
                        
                        # 根据传入的block_type设置对应的字段为1
                        for bt in block_type:
                            if bt in block_type_mapping:
                                field_name = block_type_mapping[bt]
                                data[field_name] = 1
                        
                        self.ck_db.insert('BlackList', [data])
                        logger.info(f"成功将member_id: {member_id} 添加到黑名单，设置类型: {block_type}")
                        added_count += 1
                    else:
                        logger.info(f"member_id: {member_id} 已经在黑名单中")
                        already_exist_count += 1
                
                # 根据处理结果返回不同的消息
                if added_count > 0:
                    if already_exist_count > 0:
                        return True, f"成功添加 {added_count} 个member_id到黑名单，{already_exist_count} 个已存在"
                    else:
                        return True, f"成功添加 {added_count} 个member_id到黑名单"
                else:
                    return False, RespData().fail(
                        errorCode=402, 
                        errorMessage=f"所有找到的 {len(member_ids)} 个member_id都已存在于黑名单中"
                    )
                    
            else:
                logger.warning(f"未找到手机号: {unsubscribe_value} 对应的member_id")
                return False, RespData().fail(
                    errorCode=402, 
                    errorMessage=f"未找到手机号: {unsubscribe_value} 对应的member_id"
                )
                
        except Exception as e:
            logger.error(f"添加黑名单时发生错误: {str(e)}")
            return False, RespData().fail(
                errorCode=500,
                errorMessage=f"添加黑名单时发生错误: {str(e)}"
            )

    def add_item(self, tenant_id, user_id, add_input):
        """
        Add a new unsubscribe item using the provided input.

        Args:
            tenant_id (int): The ID of the tenant.
            user_id (int): The ID of the user performing the operation.
            add_input (AddUnSubscribeInput): The input data for the unsubscribe item.

        Returns:
            RespData: The response data indicating the success or failure of the operation.
        """
        success, response = self._add_unsubscribe_item(
            tenant_id,
            user_id,
            add_input.unSubscribeValue,
            add_input.valueType,
            add_input.block_type,
            add_input.effectiveDate,
            add_input.expiringDate
        )
        return response

    def insert_item(self, tenant_id, user_id, add_input: AddUnSubscribeInput):
        """
        Insert a new unsubscribe item with the specified parameters.

        Args:
            tenant_id (int): The ID of the tenant.
            user_id (int): The ID of the user performing the operation.
            unsubscribe_value (str): The value to unsubscribe.
            value_type (str): The type of the unsubscribe value.
            effective_date (datetime, optional): The start date of the unsubscribe period. Defaults to None.
            expiring_date (datetime, optional): The end date of the unsubscribe period. Defaults to None.

        Returns:
            int: 1 if the operation was successful, 0 if it failed.
        """
        success, response = self._add_unsubscribe_item(
            tenant_id,
            user_id,
            add_input.unSubscribeValue,
            add_input.valueType,
            add_input.effectiveDate,
            add_input.expiringDate
        )
        return 1 if success else 0
    

    def update_item(self, tenant_id, user_id, update_input):
        """
        Update an existing unsubscribe item using the provided input.

        Args:
            tenant_id (int): The ID of the tenant.
            user_id (int): The ID of the user performing the operation.
            update_input (UpdateUnSubscribeInput): The input data for updating the unsubscribe item.

        Returns:
            RespData: The response data indicating the success or failure of the operation.
        """
        try:
            # 首先检查要更新的记录是否存在
            condition = [
                UnSubscribeEntity.IsDelete == 0,
                UnSubscribeEntity.TenantId == tenant_id,
                UnSubscribeEntity.SubscribeValue == update_input.unSubscribeValue,
            ]
            existing_data = self.db.filter(UnSubscribeEntity, filters=condition)
            
            if len(existing_data) == 0:
                logger.warning(f"Update failed, error reason: the {update_input.valueType} {update_input.unSubscribeValue} does not exist")
                return RespData().fail(
                    errorCode=404,
                    errorMessage='Update failed, error reason: the record does not exist'
                )
            
            # 获取要更新的实体
            entity_to_update = existing_data[0]
            
            # 更新实体属性
            update_time = datetime.now(timezone)
            entity_to_update.UnSubscribeStartTime = existing_data[0].UnSubscribeStartTime
            entity_to_update.UnSubscribeEndTime = existing_data[0].UnSubscribeEndTime
            entity_to_update.SubscribeValue = update_input.unSubscribeValue
            entity_to_update.UpdatedAt = update_time
            entity_to_update.UpdatedUserId = user_id
            entity_to_update.ValueType = update_input.valueType
            entity_to_update.BlockType = update_input.block_type
            
            # 使用与原实现一致的update方法（session.merge方式）
            updated_entity = self.db.update(entity_to_update)
            logger.info(f"Successfully updated unsubscribe item: {updated_entity}")
            
            return RespData().success(data='Update successful')
            
        except Exception as e:
            logger.error(f"Error updating unsubscribe item: {str(e)}")
            return RespData().fail(
                errorCode=500,
                errorMessage=f'Update failed due to internal error: {str(e)}'
            )
    
    def update_unsubscribe_ck(self, unsubscribe_value, block_type):
        """
        更新CK黑名单表中的黑名单类型
        支持更新一个手机号对应的所有member_id的黑名单类型
        
        Args:
            unsubscribe_value (str): 手机号码
            block_type (list): 黑名单类型数字列表，如 [1,2,3] 对应不同的黑名单类型
        
        Returns:
            tuple: (成功与否, 响应消息)
        """
        try:
            # 查询所有对应的member_id
            result = self.ck_db.select('mid_phone_mapping', 'mid', f"phone = '{unsubscribe_value}'")
            
            if not result:
                logger.warning(f"未找到手机号: {unsubscribe_value} 对应的member_id")
                return False, RespData().fail(
                    errorCode=402, 
                    errorMessage=f"未找到手机号: {unsubscribe_value} 对应的member_id"
                )
            
            member_ids = [row[0] for row in result]
            logger.info(f"找到手机号 {unsubscribe_value} 对应的member_id: {member_ids}")
            
            # 定义数字到字段的映射
            block_type_mapping = {
                '1': 'is_sms_blacklist',
                '2': 'is_email_blacklist', 
                '4': 'is_coupon_blacklist',
                '5': 'is_qiwei_blacklist',
                '6': 'is_dingyuehao_blacklist',
                '7': 'is_media_blacklist'
            }
            
            updated_count = 0  # 记录成功更新的数量
            not_found_count = 0  # 记录未在黑名单中找到的数量
            
            # 遍历所有找到的member_id
            for member_id in member_ids:
                # 检查是否在黑名单中
                count = self.ck_db.count('BlackList', f"member_id = '{member_id}'")
                
                if count > 0:
                    # 构建更新数据
                    update_data = {}
                    
                    if block_type is not None:
                        # 先重置所有黑名单类型字段为0
                        for field in block_type_mapping.values():
                            update_data[field] = 0
                        
                        # 根据新的block_type设置对应的字段为1
                        for bt in block_type:
                            if bt in block_type_mapping:
                                field_name = block_type_mapping[bt]
                                update_data[field_name] = 1
                    
                    # 执行更新
                    condition = f"member_id = '{member_id}'"
                    self.ck_db.update('BlackList', update_data, condition)
                    logger.info(f"成功更新member_id: {member_id} 的黑名单类型，新类型: {block_type}")
                    updated_count += 1
                else:
                    logger.info(f"member_id: {member_id} 不在黑名单中，无法更新")
                    not_found_count += 1
            
            # 根据处理结果返回不同的消息
            if updated_count > 0:
                if not_found_count > 0:
                    return True, f"成功更新 {updated_count} 个member_id的黑名单类型，{not_found_count} 个不在黑名单中"
                else:
                    return True, f"成功更新 {updated_count} 个member_id的黑名单类型"
            else:
                return False, RespData().fail(
                    errorCode=402, 
                    errorMessage=f"所有找到的 {len(member_ids)} 个member_id都不在黑名单中，无法更新"
                )
                
        except Exception as e:
            logger.error(f"更新黑名单时发生错误: {str(e)}")
            return False, RespData().fail(
                errorCode=500,
                errorMessage=f"更新黑名单时发生错误: {str(e)}"
            )

    def remove_unsubscribe_ck(self, unsubscribe_value):
        """
        使用ORM的delete方法删除黑名单
        支持一个手机号对应多个member_id的情况
        """
        try:
            # 查询所有对应的member_id
            result = self.ck_db.select('mid_phone_mapping', 'mid', f"phone = '{unsubscribe_value}'")
            
            if not result:
                logger.warning(f"未找到手机号: {unsubscribe_value} 对应的member_id")
                return False, f"未找到手机号: {unsubscribe_value} 对应的member_id"
            
            member_ids = [row[0] for row in result]  # 提取所有member_id
            logger.info(f"找到手机号 {unsubscribe_value} 对应的member_id: {member_ids}")
            
            deleted_count = 0  # 记录成功删除的数量
            not_exist_count = 0  # 记录不存在的数量
            
            # 遍历所有找到的member_id
            for member_id in member_ids:
                # 检查是否在黑名单中
                count = self.ck_db.count('BlackList', f"member_id = '{member_id}'")
                
                if count > 0:
                    # 使用ORM的delete方法删除
                    self.ck_db.delete('BlackList', f"member_id = '{member_id}'")
                    logger.info(f"成功将member_id: {member_id} 从黑名单中删除")
                    deleted_count += 1
                else:
                    logger.info(f"member_id: {member_id} 不在黑名单中，无需删除")
                    not_exist_count += 1
            
            # 根据处理结果返回不同的消息
            if deleted_count > 0:
                if not_exist_count > 0:
                    return True, f"成功删除 {deleted_count} 个member_id的黑名单记录，{not_exist_count} 个不在黑名单中"
                else:
                    return True, f"成功删除 {deleted_count} 个member_id的黑名单记录"
            else:
                return False, f"所有找到的 {len(member_ids)} 个member_id都不在黑名单中，无需删除"
                
        except Exception as e:
            logger.error(f"删除黑名单时发生错误: {str(e)}")
            return False, f"删除黑名单时发生错误: {str(e)}"

    def delete_item(self, tenant_id, user_id, id):
        """
        Delete an unsubscribe item by marking it as deleted.

        Args:
            tenant_id (str): The ID of the tenant.
            user_id (int): The ID of the user performing the deletion.
            id (int): The ID of the unsubscribe item to delete.

        Returns:
            RespData: The response data indicating the success of the operation.
        """
        condition = [UnSubscribeEntity.Id == int(id), UnSubscribeEntity.TenantId == tenant_id]
        entity = self.db.filter(UnSubscribeEntity, condition)
        entity = entity[0]
        success, message = self.remove_unsubscribe_ck(entity.SubscribeValue)
        if not success:
            return RespData().fail(errorCode=402, errorMessage=message)
        update_time = datetime.now(timezone)
        entity.UpdatedAt = update_time
        entity.IsDelete = 1
        entity.UpdatedUserId = user_id
        self.db.update(entity)
        res = RespData().success(data=id)
        return res

    def upload_file_count(self, content, filename):
        data = read_content(content, filename, min_row=2)
        logger.info("uploadUnSubscribeFileRouter")
        logger.info(data)
        res = RespData().success(data=len(data))
        return res

    def upload_file_add(self, tenant_id, user_id, content, filename):
        data = read_content(content, filename, min_row=2)
        data_len = len(data)
        if data_len == 0:
            res = RespData().success(data=data_len)
            return res
        failed_value_list = []
        success_value_list = []
        for row in data:
            add_input = {'unSubscribeValue': str(row[0]),
                         'valueType': str(row[1]),
                         'effectiveDate': None,
                         'expiringDate': None}
            add_input = AddUnSubscribeInput.model_validate(add_input)
            flag = self.insert_item(tenant_id, user_id, add_input)
            if flag == 0:
                failed_value_list.append(row)
            else:
                success_value_list.append(row)

        data = {'success_value_list': success_value_list
            , 'failed_value_list': failed_value_list
            , 'success_count': len(success_value_list)
            , 'failed_count': len(failed_value_list)
            , 'all_count': data_len
                }
        data = AddUnSubscribeByFileView.model_validate(data).dict()
        res = RespData().success(data)
        return res

    def download_unsubscribe_error(self, error_input):
        failed_value_list = error_input.failedValueList
        # value_type = error_input.valueType
        logger.info(f"failed_value_list:{failed_value_list}")
        logger.info(f"failed_value_list:{type(failed_value_list)}")
        df = pd.DataFrame(failed_value_list, columns=['unSubscribeValue', 'valueType'])
        bytesio = BytesIO()
        df.to_csv(bytesio, index=False, header=True, encoding='utf-8-sig')

        excel_bytes = bytesio.getvalue()
        return excel_bytes

    def download_unsubscribe_template(self):
        df = pd.DataFrame({
            '手机号': ["12689345453", "22222222222"],  # 改为字符串类型，避免数值精度问题
            '提醒': [0, 1],
            '邮件': [0, 1],
            '塞券': [0, 1],
            '企微': [0, 1],
            '订阅号': [0, 1],
            '媒体投放': [0, 1]
        })
        
        bytesio = BytesIO()
        # 使用正确的换行符和编码
        df.to_csv(bytesio, index=False, header=True, encoding='utf-8-sig', lineterminator='\n')
        bytesio.seek(0)
        
        excel_bytes = bytesio.getvalue()
        bytesio.close()
        
        return excel_bytes
    


    @staticmethod
    def parse_block_type_string(block_type_str):
            """
            解析数据库中的blockType字符串格式 {1,2,6} -> ['1', '2', '6']
            """
            if not block_type_str or block_type_str == '{}':
                    return []

            # 移除花括号和空格，然后按逗号分割
            cleaned = block_type_str.strip('{}').replace(' ', '')
            if not cleaned:
                    return []

            return cleaned.split(',')
    

    async def create_batch_unsubscribe(self,request, file):
        """
        从Excel批量导入退订信息
        """

        BLOCK_TYPE_MAPPING = {
        "提醒": "1",  # is_sms_blacklist
        "邮件": "2",  # is_email_blacklist
        "塞券": "4",  # is_coupon_blacklist
        "企微": "5",  # is_qiwei_blacklist
        "订阅号": "6",  # is_dingyuehao_blacklist
        "媒体投放": "7"  # is_media_blacklist
}
        try:
                # 检查文件类型
                if not file.filename.endswith(('.xlsx', '.xls')):
                        raise HTTPException(status_code=400, detail="只支持Excel文件(.xlsx, .xls)")

                # 读取Excel文件
                contents = await file.read()
                df = pd.read_excel(BytesIO(contents))

                # 检查必要的列是否存在
                required_columns = ["手机号", "提醒", "邮件", "塞券", "企微", "订阅号", "媒体投放"]
                if not all(col in df.columns for col in required_columns):
                        raise HTTPException(status_code=400, detail="Excel文件缺少必要的列")

                tenant_id = request.state.tenantId
                user_id = request.state.userId

                # 处理结果统计
                success_count = 0
                fail_count = 0
                fail_details = []

                # 遍历每一行数据
                for index, row in df.iterrows():
                        phone_number = str(row["手机号"]).strip()

                        # 跳过空手机号
                        if not phone_number or phone_number == "nan":
                                continue

                        # 收集需要处理的block_type（字符串列表）
                        block_types_to_process = []

                        # 检查每一列的值
                        for col_name, block_type_str in BLOCK_TYPE_MAPPING.items():
                                if col_name in row and row[col_name] == 1:
                                        block_types_to_process.append(block_type_str)

                        # 如果没有需要处理的block_type，跳过
                        if not block_types_to_process:
                                continue

                        try:
                                # 先检查记录是否已存在
                                condition = [
                                        UnSubscribeEntity.IsDelete == 0,
                                        UnSubscribeEntity.TenantId == tenant_id,
                                        UnSubscribeEntity.SubscribeValue == phone_number,
                                        UnSubscribeEntity.ValueType == "phone"
                                ]
                                existing_data = self.db.filter(UnSubscribeEntity,
                                                               filters=condition)

                                if len(existing_data) > 0:
                                        # 记录已存在，执行更新操作
                                        try:
                                                # 更新现有记录
                                                entity = existing_data[0]
                                                update_time = datetime.now()

                                                # 解析现有的blockType字符串格式
                                                existing_block_types = self.parse_block_type_string(entity.BlockType)
                                                logger.info(f"解析后的现有黑名单类型: {existing_block_types}")

                                                # 合并黑名单类型（去重）
                                                merged_block_types = list(
                                                        set(existing_block_types + block_types_to_process))
                                                logger.info(f"合并后的黑名单类型: {merged_block_types}")

                                                # 更新CK表接口
                                                ck_success, ck_message = self.update_unsubscribe_ck(
                                                        phone_number,
                                                        merged_block_types
                                                )

                                                if not ck_success:
                                                        raise Exception(f"CK表更新失败: {ck_message}")
                                                from models.input.unsubsrcibe_input import UpdateUnSubscribeInput
                                                update_input = UpdateUnSubscribeInput(
                                                        id=entity.Id,
                                                        unSubscribeValue=phone_number,
                                                        valueType="phone",
                                                        block_type=merged_block_types
                                                )

                                                # 调用PG数据库新增接口
                                                res = self.update_item(tenant_id, user_id, update_input)

                                                # 检查更新结果
                                                if hasattr(res, 'code') and res.code == "200":
                                                        success_count += 1
                                                        logger.info(
                                                                f"成功更新手机号 {phone_number} 的黑名单类型: {merged_block_types}")
                                                elif isinstance(res, dict) and res.get('code', False) == "200":
                                                        success_count += 1
                                                        logger.info(
                                                                f"成功更新手机号 {phone_number} 的黑名单类型: {merged_block_types}")
                                                else:
                                                        raise Exception(f"PG数据库更新失败: {res}")

                                        except Exception as update_error:
                                                fail_count += 1
                                                fail_details.append({
                                                        "phone": phone_number,
                                                        "block_types": block_types_to_process,
                                                        "error": f"更新记录时发生错误: {str(update_error)}",
                                                        "stage": "update"
                                                })
                                else:
                                        # 记录不存在，执行新增操作
                                        try:
                                                # 调用CK表新增接口
                                                ck_success, ck_message = self.add_unsubscribe_ck(
                                                        phone_number,
                                                        block_types_to_process
                                                )

                                                if not ck_success:
                                                        raise Exception(f"CK表新增失败: {ck_message}")

                                                # 创建AddUnSubscribeInput对象
                                                add_input = AddUnSubscribeInput(
                                                        unSubscribeValue=phone_number,
                                                        valueType="phone",
                                                        block_type=block_types_to_process,
                                                        effectiveDate=None,
                                                        expiringDate=None
                                                )

                                                # 调用PG数据库新增接口
                                                res = self.add_item(tenant_id, user_id, add_input)

                                                # 根据add_item的结果判断最终是否成功
                                                if hasattr(res, 'code') and res.code == "200":
                                                        success_count += 1
                                                elif isinstance(res, dict) and res.get('code', False) == '200':
                                                        success_count += 1
                                                else:
                                                        raise Exception(f"PG数据库新增失败: {res}")

                                        except Exception as add_error:
                                                fail_count += 1
                                                fail_details.append({
                                                        "phone": phone_number,
                                                        "block_types": block_types_to_process,
                                                        "error": f"新增记录时发生错误: {str(add_error)}",
                                                        "stage": "add"
                                                })

                        except Exception as e:
                                fail_count += 1
                                fail_details.append({
                                        "phone": phone_number,
                                        "block_types": block_types_to_process,
                                        "error": str(e),
                                        "stage": "exception"
                                })
                return RespData().success({
                        "data":  f"处理完成，成功: {success_count}条，失败: {fail_count}条",                        
                        "total_processed": success_count + fail_count,
                        "success_count": success_count,
                        "fail_count": fail_count,
                        "fail_details": fail_details if fail_details else "无失败记录"})
                # 返回处理结果
                # return JSONResponse({
                #         "status": "success",
                #         "message": f"处理完成，成功: {success_count}条，失败: {fail_count}条",
                #         "total_processed": success_count + fail_count,
                #         "success_count": success_count,
                #         "fail_count": fail_count,
                #         "fail_details": fail_details if fail_details else "无失败记录"
                # })

        except HTTPException:
                raise
        except Exception as e:
                logger.error(f"处理Excel文件时发生错误: {str(e)}")
                raise HTTPException(status_code=500, detail=f"处理文件时发生错误: {str(e)}")
        

    async def delete_batch_unsubscribe(self, request, file):
        """
        从Excel批量删除退订信息
        渠道值为0表示删除该渠道，1表示保留
        """

        BLOCK_TYPE_MAPPING = {
            "提醒": "1",  # is_sms_blacklist
            "邮件": "2",  # is_email_blacklist
            "塞券": "4",  # is_coupon_blacklist
            "企微": "5",  # is_qiwei_blacklist
            "订阅号": "6",  # is_dingyuehao_blacklist
            "媒体投放": "7"  # is_media_blacklist
        }
        
        try:
            # 检查文件类型
            if not file.filename.endswith(('.xlsx', '.xls')):
                raise HTTPException(status_code=400, detail="只支持Excel文件(.xlsx, .xls)")

            # 读取Excel文件
            contents = await file.read()
            df = pd.read_excel(BytesIO(contents))

            # 检查必要的列是否存在
            required_columns = ["手机号", "提醒", "邮件", "塞券", "企微", "订阅号", "媒体投放"]
            if not all(col in df.columns for col in required_columns):
                raise HTTPException(status_code=400, detail="Excel文件缺少必要的列")

            tenant_id = request.state.tenantId
            user_id = request.state.userId

            # 处理结果统计
            success_count = 0
            fail_count = 0
            fail_details = []

            # 遍历每一行数据
            for index, row in df.iterrows():
                phone_number = str(row["手机号"]).strip()

                # 跳过空手机号
                if not phone_number or phone_number == "nan":
                    continue

                # 收集需要删除的block_type（值为0的渠道）
                block_types_to_remove = []

                # 检查每一列的值，0表示删除该渠道
                for col_name, block_type_str in BLOCK_TYPE_MAPPING.items():
                    if col_name in row and row[col_name] == 0:
                        block_types_to_remove.append(block_type_str)

                # 如果没有需要删除的block_type，跳过
                if not block_types_to_remove:
                    continue

                try:
                    # 先检查记录是否已存在
                    condition = [
                        UnSubscribeEntity.IsDelete == 0,
                        UnSubscribeEntity.TenantId == tenant_id,
                        UnSubscribeEntity.SubscribeValue == phone_number,
                        UnSubscribeEntity.ValueType == "phone"
                    ]
                    existing_data = self.db.filter(UnSubscribeEntity, filters=condition)

                    if len(existing_data) == 0:
                        # 记录不存在，跳过
                        continue

                    # 记录存在，执行删除操作
                    try:
                        entity = existing_data[0]
                        update_time = datetime.now()

                        # 解析现有的blockType字符串格式
                        existing_block_types = self.parse_block_type_string(entity.BlockType)
                        logger.info(f"解析后的现有黑名单类型: {existing_block_types}")

                        # 计算删除后的黑名单类型（移除需要删除的渠道）
                        remaining_block_types = [bt for bt in existing_block_types if bt not in block_types_to_remove]
                        logger.info(f"删除后的剩余黑名单类型: {remaining_block_types}")

                        if remaining_block_types:
                            # 如果还有剩余的渠道，更新记录
                            # 更新CK表接口
                            ck_success, ck_message = self.update_unsubscribe_ck(
                                phone_number,
                                remaining_block_types
                            )

                            if not ck_success:
                                raise Exception(f"CK表更新失败: {ck_message}")

                            from models.input.unsubsrcibe_input import UpdateUnSubscribeInput
                            update_input = UpdateUnSubscribeInput(
                                id=entity.Id,
                                unSubscribeValue=phone_number,
                                valueType="phone",
                                block_type=remaining_block_types
                            )

                            # 调用PG数据库更新接口
                            res = self.update_item(tenant_id, user_id, update_input)

                            # 检查更新结果
                            if hasattr(res, 'code') and res.code == "200":
                                success_count += 1
                                logger.info(f"成功删除手机号 {phone_number} 的黑名单类型: {block_types_to_remove}")
                            elif isinstance(res, dict) and res.get('code', False) == "200":
                                success_count += 1
                                logger.info(f"成功删除手机号 {phone_number} 的黑名单类型: {block_types_to_remove}")
                            else:
                                raise Exception(f"PG数据库更新失败: {res}")

                        else:
                            # 如果没有剩余的渠道，删除整条记录
                            # 删除CK表记录
                            success, message = self.remove_unsubscribe_ck(entity.SubscribeValue)
                            if not success:
                                return RespData().fail(errorCode=402, errorMessage=message)
                            # if not ck_success:
                            #     raise Exception(f"CK表删除失败: {ck_message}")

                            # 软删除PG数据库记录
                            entity.IsDelete = 1
                            entity.UpdatedAt = update_time
                            entity.UpdatedUserId = user_id
                            
                            deleted_entity = self.db.update(entity)
                            
                            success_count += 1
                            logger.info(f"成功删除手机号 {phone_number} 的全部黑名单类型")

                    except Exception as delete_error:
                        fail_count += 1
                        fail_details.append({
                            "phone": phone_number,
                            "block_types": block_types_to_remove,
                            "error": f"删除记录时发生错误: {str(delete_error)}",
                            "stage": "delete"
                        })

                except Exception as e:
                    fail_count += 1
                    fail_details.append({
                        "phone": phone_number,
                        "block_types": block_types_to_remove,
                        "error": str(e),
                        "stage": "exception"
                    })
            
            return RespData().success({
                "data": f"处理完成，成功: {success_count}条，失败: {fail_count}条",                        
                "total_processed": success_count + fail_count,
                "success_count": success_count,
                "fail_count": fail_count,
                "fail_details": fail_details if fail_details else "无失败记录"
            })
        
        except Exception as e:
            logger.error(f"批量删除退订信息时发生错误: {str(e)}")
            return RespData().fail(errorCode=500, errorMessage=f"批量删除失败: {str(e)}")