import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone, timedelta
from services.unsubcribe_service import unSubcribeService
from models.entity.unsubscribe_entity import UnSubscribeEntity
from models.view.unsubscribe_view import UnSubscribeListView, AddUnSubscribeByFileView
from models.input.unsubsrcibe_input import AddUnSubscribeInput,UnSubscribeErrorInput
from lib.db.sqlserver_orm import SQLServerORM
from lib.db.clickhouse_orm import ClickHouseORM
from models.response import RespData

from io import BytesIO
from lib.utils.utils import read_content

class TestUnSubcribeService(unittest.TestCase):
    def setUp(self):
        self.service = unSubcribeService()
        self.service.db = MagicMock(spec=SQLServerORM)
        self.service.ck_db = MagicMock(spec=ClickHouseORM)

    @patch('services.unsubcribe_service.datetime')
    def test_get_unsubscribe_list(self, mock_datetime):
        mock_datetime.now.return_value = datetime(2023, 10, 1, 12, 0, 0)
        
        # Mock data
        mock_user = UnSubscribeEntity(
            TenantId='1',
            SubscribeValue="TestValue",
            ValueType="Type1",
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0"
        )
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_order_by = MagicMock()
        mock_limit = MagicMock()
        mock_offset = MagicMock()

        mock_limit.all.return_value = [mock_user]
        mock_offset.limit.return_value = mock_limit
        mock_order_by.offset.return_value = mock_offset
        mock_filter.order_by.return_value = mock_order_by
        mock_query.filter.return_value = mock_filter
        mock_session.query.return_value = mock_query

        self.service.db.session = mock_session
        self.service.db.count.return_value = 1

        result = self.service.get_unsubscribe_list(tenant_id='1', cur_page=1, page_size=10)
        expected_data = [{
            "id": str(mock_user.Id),
            "effective_date":str(mock_user.UnSubscribeStartTime),
            "expiring_date":str(mock_user.UnSubscribeEndTime),
            # "tenant_id": str(mock_user.TenantId),
            "unsubscribe_value": mock_user.SubscribeValue,
            "value_type": mock_user.ValueType,
            "create_time": str(mock_user.CreatedAt),
            "update_time": str(mock_user.UpdatedAt),
            "deleted": mock_user.IsDelete
        }]
        print(f'resultlast {result}')
        expected_response = RespData().pagination(expected_data, 1, 10, 1)
        print(f'expected_response {expected_response}')
        self.assertEqual(result, expected_response)

    @patch('services.unsubcribe_service.datetime')
    def test_add_item(self, mock_datetime):
        mock_datetime.now.return_value = datetime(2023, 10, 1, 12, 0, 0)
        add_input = AddUnSubscribeInput(
            unSubscribeValue="TestValue",
            valueType="Type1",
            effectiveDate=None,
            expiringDate=None
        )

        condition = [
            UnSubscribeEntity.IsDelete == 0,
            UnSubscribeEntity.TenantId == '1',
            UnSubscribeEntity.SubscribeValue == "TestValue",
            UnSubscribeEntity.ValueType == "Type1"
        ]
        self.service.db.filter.return_value = []

        success, response = self.service._add_unsubscribe_item(
            tenant_id='1',
            user_id=1,
            unsubscribe_value=add_input.unSubscribeValue,
            value_type=add_input.valueType,
            effective_date=add_input.effectiveDate,
            expiring_date=add_input.expiringDate
        )
        self.assertTrue(success)
        self.assertEqual(response['data'],'')

    @patch('services.unsubcribe_service.datetime')
    def test_insert_item(self, mock_datetime):
        mock_datetime.now.return_value = datetime(2023, 10, 1, 12, 0, 0)
        add_input = AddUnSubscribeInput(
            unSubscribeValue="TestValue",
            valueType="Type1",
            effectiveDate=None,
            expiringDate=None
        )

        condition = [
            UnSubscribeEntity.IsDelete == 0,
            UnSubscribeEntity.TenantId == '1',
            UnSubscribeEntity.SubscribeValue == "TestValue",
            UnSubscribeEntity.ValueType == "Type1"
        ]
        self.service.db.filter.return_value = []

        result = self.service.insert_item(
            tenant_id='1',
            user_id=1,
            add_input=add_input
        )
        self.assertEqual(result, 1)

    @patch('services.unsubcribe_service.datetime')
    def test_delete_item(self, mock_datetime):
        mock_datetime.now.return_value = datetime(2023, 10, 1, 12, 0, 0)
        mock_entity = UnSubscribeEntity(
            Id=1,
            TenantId='1',
            SubscribeValue="TestValue",
            ValueType="Type1",
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            IsDelete="0"
        )
        self.service.db.filter.return_value = [mock_entity]

        result = self.service.delete_item(tenant_id='1', user_id=1, id=1)
        self.assertEqual(result['data'], 1)

    @patch('services.unsubcribe_service.read_content')
    def test_upload_file_count(self, mock_read_content):
        content = b"TestContent"
        filename = "test.csv"
        mock_read_content.return_value = [['TestValue1', 'Type1'], ['TestValue2', 'Type2']]

        result = self.service.upload_file_count(content, filename)
        self.assertEqual(result['data'], 2)

    @patch('services.unsubcribe_service.read_content')
    def test_upload_file_add(self, mock_read_content):
        content = b"TestContent"
        filename = "test.csv"
        mock_read_content.return_value = [['TestValue1', 'Type1'], ['TestValue2', 'Type2']]
        add_input = AddUnSubscribeInput(
            unSubscribeValue="TestValue",
            valueType="Type1",
            effectiveDate=None,
            expiringDate=None
        )

        condition = [
            UnSubscribeEntity.IsDelete == 0,
            UnSubscribeEntity.TenantId == '1',
            UnSubscribeEntity.SubscribeValue == "TestValue",
            UnSubscribeEntity.ValueType == "Type1"
        ]
        self.service.db.filter.return_value = []

        result = self.service.upload_file_add(tenant_id='1', user_id=1, content=content, filename=filename)
        expected_data = {
            'success_value_list': [['TestValue1', 'Type1'], ['TestValue2', 'Type2']],
            'failed_value_list': [],
            'success_count': 2,
            'failed_count': 0,
            'all_count': 2
        }
        self.assertEqual(result['data'], expected_data)

    def test_download_unsubscribe_error(self):
        error_input = {'failedValueList': [['TestValue1', 'Type1'], ['TestValue2', 'Type2']]}
        error_input = UnSubscribeErrorInput(**error_input)
        result = self.service.download_unsubscribe_error(error_input)
        df = pd.DataFrame(error_input.failedValueList, columns=['unSubscribeValue', 'valueType'])
        bytesio = BytesIO()
        df.to_csv(bytesio, index=False, header=True, encoding='utf-8-sig')
        excel_bytes = bytesio.getvalue()
        self.assertEqual(result, excel_bytes)

    def test_download_unsubscribe_template(self):
        result = self.service.download_unsubscribe_template()
        df = pd.DataFrame({'value': [12689345453, 'test@email.com'], 'value_type': ['phone', 'email']})
        bytesio = BytesIO()
        df.to_csv(bytesio, index=False, header=True, encoding='utf-8-sig')
        excel_bytes = bytesio.getvalue()
        self.assertEqual(result, excel_bytes)

if __name__ == '__main__':
    unittest.main()