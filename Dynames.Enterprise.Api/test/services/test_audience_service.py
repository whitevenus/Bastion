import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone, timedelta
from services.audience_service import audienceService
from models.entity.user_segment import UserSegmentEntity
from models.entity.user_entity import UserEntity
from models.input.audience_input import UploadSegmentInput, PreviewSegmentInput, UpdateSegmentInput,DisableSegmentInput
from models.response import RespData
from lib.utils.sql_util import sqlConditionUtil
from lib.utils.utils import verify_phone_number, verify_email
from lib.db.sqlserver_orm import SQLServerORM
from lib.db.clickhouse_orm import ClickHouseORM
import json
from loguru import logger

class TestAudienceService(unittest.TestCase):
    def setUp(self):
        """
        Set up the test environment by initializing the Audience Service and mocking its dependencies.

        This method initializes an instance of `audienceService` and mocks its database and utility 
        dependencies using `MagicMock`. The purpose is to isolate the service from actual database 
        operations and utility functions, ensuring that tests can run in a controlled environment.

        Attributes:
            self.service (audienceService): An instance of the Audience Service.
            self.service.db (MagicMock): Mocked SQL Server ORM dependency.
            self.service.ck_db (MagicMock): Mocked ClickHouse ORM dependency.
            self.service.convert_sql_util (MagicMock): Mocked SQL condition utility dependency.
        """
        # Initialize Audience service and mock its dependencies
        self.service = audienceService()
        self.service.db = MagicMock(spec=SQLServerORM)
        self.service.ck_db = MagicMock(spec=ClickHouseORM)
        self.service.convert_sql_util = MagicMock(spec=sqlConditionUtil)
    
    def test_generate_segment_id(self):
        with patch('services.audience_service.datetime') as mock_datetime:
            mock_datetime.now.return_value = datetime(2023, 10, 1, 12, 0, 0)
            mock_datetime.side_effect = lambda *args, **kw: datetime(2023, 10, 1, 12, 0, 0)
            mock_random = MagicMock()
            mock_random.random.return_value = 0.123456
            with patch('services.audience_service.random', mock_random):
                segment_id = self.service.generate_segment_id()
                self.assertEqual(segment_id, 2023100112000012)

    def test_get_user_segment_list(self):
        mock_user = UserEntity(UserName="TestUser",UserId=1)
        mock_segment = UserSegmentEntity(
            TenantId='1',
            SegmentId=1,
            SegmentName="TestSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CalcType=1,
            ConditionSql = '',
            ConditionFilter = '',
            UserCount='1',
            ValueType=None,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0"
        )
        
        # 模拟 session 和其链式调用方法
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_join = MagicMock()
        mock_filter = MagicMock()
        mock_order_by = MagicMock()
        mock_offset = MagicMock()
        mock_limit = MagicMock()
        
        mock_limit.all.return_value = [(mock_user, mock_segment)]
        
        mock_offset.limit.return_value = mock_limit
        mock_order_by.offset.return_value = mock_offset
        mock_filter.order_by.return_value = mock_order_by
        mock_join.filter.return_value = mock_filter
        mock_query.join.return_value = mock_join
        mock_session.query.return_value = mock_query
        
        self.service.db.session = mock_session
        self.service.db.count.return_value = 1
        self.service.count_segment_ck = MagicMock(return_value=1)
        result = self.service.get_user_segment_list(tenant_id=1, cur_page=1, page_size=10)
        
        # 确保 result 中的整数字段转换为字符串
        expected_data = [{
            "tenant_id": str(mock_segment.TenantId),
            "create_user_id": mock_user.UserId,
            "create_user_name": mock_user.UserName,
            "group_id": mock_segment.SegmentId,
            "group_name": mock_segment.SegmentName,
            "group_type": mock_segment.SegmentType,
            "is_disabled": mock_segment.Status,
            "create_time": mock_segment.CreatedAt.strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": mock_segment.UpdatedAt.strftime("%Y-%m-%d %H:%M:%S"),
            "user_count": str(mock_segment.UserCount),
            "filter_group": mock_segment.ConditionSql,
            "tag_cnd": str( mock_segment.ConditionFilter),
            "calc_type": mock_segment.CalcType,
            "info_type":  mock_segment.ValueType
        }]
        expected_response = RespData().pagination(expected_data, 1, 10, 1)
        logger.info(f'expected_response in router {expected_response}')
        logger.info(f'resp in router {result}')
        self.assertEqual(result, expected_response)

    def test_get_user_segment_option_list(self):
        mock_segment = UserSegmentEntity(
            TenantId=1,
            SegmentId=1,
            SegmentName="TestSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CreatedAt=datetime.now(),
            ConditionSql = '',
            ConditionFilter = '',
            UserCount='1',
            CalcType='1',
            UpdatedAt=datetime.now(),
            IsDelete="0"
        )
        self.service.db.filter.return_value = [mock_segment]

        result = self.service.get_user_segment_option_list(TenantId=1)
        logger.info(result)
        expected_data = [{
            "value": '1',
            "label": "TestSegment",
            "calc_type": '1',
            "user_count": 1
        }]
        expected_response = RespData().pagination(expected_data, 1, 10, 0)

        self.assertEqual(result, expected_response)

    def test_get_json_result(self):
        mock_user = UserEntity(UserName="TestUser",
                               UserId=1)
        mock_segment = UserSegmentEntity(
            TenantId='1',
            SegmentId=1,
            SegmentName="TestSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0",
            CalcType=1,
            ConditionFilter="filter",
            ConditionSql="sql",
            UserCount='10',
            ValueType="type"
        )
        self.service.count_segment_ck = MagicMock(return_value=10)

        result = self.service.get_json_result([(mock_user, mock_segment)])


        expected_data = [{
            "tenant_id": "1",
            "create_user_id": 1,
            "create_user_name": "TestUser",
            "group_id": 1,
            "group_name": "TestSegment",
            "group_type": "Type1",
            "is_disabled": "1",
            "create_time": mock_segment.CreatedAt.strftime("%Y-%m-%d %H:%M:%S"),
            "update_time": mock_segment.UpdatedAt.strftime("%Y-%m-%d %H:%M:%S"),
            "user_count": "10",
            "filter_group": "sql",
            "tag_cnd": "filter",
            "calc_type": 1,
            "info_type": "type"
        }]

        self.assertEqual(result, expected_data)

    def test_convert2sql_cond(self):
        mock_preview_input = PreviewSegmentInput(filters=[], filterAndOr=True)
        self.service.convert_sql_util.process_filters.return_value = "sql_condition"

        result = self.service.convert2sql_cond(mock_preview_input)
        self.assertEqual(result, "sql_condition")

    def test_preview_count(self):
        mock_preview_input = PreviewSegmentInput(filters=[], filterAndOr=True)
        self.service.convert_sql_util.process_filters.return_value = "sql_condition"
        self.service.count_segment_ck = MagicMock(return_value=10)

        result = self.service.preview_count(mock_preview_input)
        expected_response = RespData().success(10)
        self.assertEqual(result, expected_response)

    def test_get_segment_rule_by_id(self):
        mock_segment = UserSegmentEntity(
            TenantId=1,
            SegmentId=1,
            SegmentName="TestSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0",
            ConditionFilter="filter"
        )
        self.service.get_segment_entity = MagicMock(return_value=[mock_segment])

        result = self.service.get_segment_rule_by_id(tenant_id=1, segment_id=1)
        expected_response = RespData().success("filter")
        self.assertEqual(result, expected_response)

    def test_get_segment_entity(self):
        mock_segment = UserSegmentEntity(
            TenantId=1,
            SegmentId=1,
            SegmentName="TestSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0"
        )
        self.service.db.filter.return_value = [mock_segment]

        result = self.service.get_segment_entity(tenant_id=1, segment_id=1)
        self.assertEqual(result, [mock_segment])

    def test_del_segment(self):
        mock_segment = UserSegmentEntity(
            TenantId=1,
            SegmentId=1,
            SegmentName="TestSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            UpdatedUserId=1,
            IsDelete="0"
        )
        self.service.get_segment_entity = MagicMock(return_value=[mock_segment])

        result = self.service.del_segment(tenant_id=1, user_id=1,segment_id=1)
        expected_response = RespData().success('delete segment successfully')
        self.assertEqual(result, expected_response)

    def test_update_segment_add_new(self):
        self.service.convert_sql_util.process_filters.return_value = "sql_condition"
        self.service.count_segment_ck = MagicMock(return_value=10)
        self.service.db.insert = MagicMock(return_value=None)

        update_input = UpdateSegmentInput(
            upd=0,
            group_name="NewSegment",
            group_id=1,
            calc_type=1,
            filter_group=json.dumps({"filters": [], "filterAndOr": True}),
            tag_cnd="new_filter",
            user_count=10
        )

        result = self.service.update_or_create_segment(tenant_id='1', user_id=1, update_segment_input=update_input)
        expected_response = RespData().success('update segment successfully')
        self.assertEqual(result, expected_response)

    def test_update_segment_update_existing(self):
        mock_preview_input = PreviewSegmentInput(filters=[], filterAndOr=True)
        self.service.convert_sql_util.process_filters.return_value = "sql_condition"
        self.service.count_segment_ck = MagicMock(return_value=10)
        self.service.db.update = MagicMock(return_value=None)

        mock_segment = UserSegmentEntity(
            TenantId='1',
            SegmentId=1,
            SegmentName="OldSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0",
            ConditionFilter="old_filter",
            ConditionSql="old_sql",
            UserCount='5',
            ValueType="type"
        )
        self.service.get_segment_entity = MagicMock(return_value=[mock_segment])

        update_input = UpdateSegmentInput(
            upd=1,
            group_id=1,
            group_name="UpdatedSegment",
            calc_type=1,
            filter_group=json.dumps({"filters": [], "filterAndOr": True}),
            tag_cnd="updated_filter",
            user_count=5
        )

        result = self.service.update_or_create_segment(tenant_id=1, user_id=1, update_segment_input=update_input)
        expected_response = RespData().success('update segment successfully')
        self.assertEqual(result, expected_response)

    def test_disable_segment(self):
        mock_segment = UserSegmentEntity(
            TenantId=1,
            SegmentId=1,
            SegmentName="TestSegment",
            SegmentType="Type1",
            Status="1",
            CreatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0"
        )
        self.service.get_segment_entity = MagicMock(return_value=[mock_segment])
        self.service.db.update.return_value = None

        disable_input = {"segmentId": '1', "is_disabled": 0}
        disable_input = DisableSegmentInput(**disable_input)

        result = self.service.disable_segment(tenant_id=1, user_id=1, segment_disable_input=disable_input)
        expected_response = RespData().success('undisable segment successfully 1')
        logger.info(f"result in router {result}")
        logger.info(f"expected_response in router {expected_response}")
        self.assertEqual(result, expected_response)

    def test_upload_segment(self):
        upload_input = UploadSegmentInput(
            info_type="email",
            calc_type="2",
            info_val_list=["test1@example.com", "test2@example.com"],
            group_name="TestUpload"
        )

        self.service.generate_segment_id = MagicMock(return_value=123456789012)
        self.service.ck_db.insert.return_value = None
        self.service.db.insert.return_value = None

        result = self.service.upload_segment(tenantId=1, UserId=1, upload_input=upload_input)
        expected_response = RespData().success(123456789012)
        logger.info(f'result in test {result}')
        logger.info(f'expected_response in test {expected_response}')
        self.assertEqual(result, expected_response)

if __name__ == '__main__':
    unittest.main()