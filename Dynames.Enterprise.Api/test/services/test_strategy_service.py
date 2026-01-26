import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# file: tests/test_strategy_service.py
import unittest
from unittest.mock import MagicMock, patch
from services.strategy_service import StrategyService
from models.entity.strategy.strategy_entity import StrategyEntity
from models.entity.strategy.strategy_action_entity import StrategyActionEntity


from datetime import datetime

from loguru import logger

class TestStrategyService(unittest.TestCase):

    def setUp(self):
        # Initialize StrategyService with a mock SQLServerORM
        self.mock_conn = MagicMock()
        self.mock_content_service = MagicMock()
        self.strategy_service = StrategyService()
        self.strategy_service.conn = self.mock_conn
        self.strategy_service.contentService = self.mock_content_service

    @patch('lib.utils.date_util.DateUtils.new_to_yyyy_mm_ddhhmmss')
    def test_get_strategy_list(self, mock_date_utils):
        """
        Test the get_strategy_list method.
        """
        # Mock data
        tenant_id = 'test_tenant'
        tab_name = 'run'
        cur_page = 1
        page_size = 10
        mock_date_utils.return_value = '2023-10-01 12:34:56'

        # Mock filter_paged and count methods
        mock_strategy_main_list = [
            StrategyEntity(Id=1, TenantId=tenant_id, StrategyName='TestStrategy', StartDate=datetime(2023, 9, 1), EndDate=datetime(2023, 10, 31), Status=1),
            StrategyEntity(Id=2, TenantId=tenant_id, StrategyName='TestStrategy2', StartDate=datetime(2023, 8, 1), EndDate=datetime(2023, 9, 30), Status=1)
        ]
        self.mock_conn.filter_paged.return_value = mock_strategy_main_list
        self.mock_conn.count.return_value = 2

        # Call the method
        response = self.strategy_service.get_strategy_list(tenant_id, tab_name, cur_page=cur_page, page_size=page_size)

        # Assertions
        self.assertEqual(response['totalCount'], 2)
        self.assertEqual(len(response['data']), 2)
        self.assertEqual(response['data'][0].strategy_name, 'TestStrategy')


    @patch('lib.utils.id_util.IDUtils.generate')
    def test_create_strategy(self, mock_id_utils):
        """
        Test the create_strategy method.
        """
        # Mock data
        tenant_id = 'test_tenant'
        user_id = 1
        strategy_input = MagicMock()
        strategy_input.strategyMain.strategy_name = 'TestStrategy'
        strategy_input.strategyMain.expiry_start_date = datetime(2023, 10, 1)
        strategy_input.strategyMain.expiry_end_date = datetime(2023, 10, 31)
        strategy_input.strategyMain.status = 1
        strategy_input.strategyMain.job_rate_info = "{\"interval_type\":\"daily\",\"interval_value\":1}"
        mock_id_utils.return_value = 12345

        strategyEntity = StrategyEntity()
        strategyEntity.StrategyId = 12345
        strategyEntity.StrategyName = 'TestStrategy'
        strategyEntity.ExpiryStartDate = datetime(2023, 10, 1)
        strategyEntity.ExpiryEndDate = datetime(2023, 10, 31)
        strategyEntity.Status = 1
        strategyEntity.JobRateInfo = "{\"interval_type\":\"daily\",\"interval_value\":1}"
        strategyEntity.tenantId = 'test_tenant'
        strategyEntity.UserId = 1
        strategyEntity.Id = 3
        self.strategy_service.conn.insert.return_value = strategyEntity

        # Call the method
        response = self.strategy_service.create_strategy(strategy_input, tenant_id, user_id)
        logger.info(f"responselast0305:{response['data']}")
        # Assertions
        self.mock_conn.insert.assert_called_once()
        self.assertEqual(response['data'], 3)

    def test_update_strategy(self):
        """
        Test the update_strategy method.
        """
        # Mock data
        tenant_id = 'test_tenant'
        user_id = 1
        strategy_input = MagicMock()
        strategy_input.strategyMain.id = 1
        strategy_input.strategyMain.strategy_name = 'UpdatedStrategy'
        strategy_input.strategyMain.job_rate_info = "{\"interval_type\":\"daily\",\"interval_value\":1}"
        mock_strategy_entity = StrategyEntity(Id=1, TenantId=tenant_id, StrategyName='OldStrategy')
        self.mock_conn.get_by_id.return_value = mock_strategy_entity

        # Call the method
        response = self.strategy_service.update_strategy(strategy_input, tenant_id, user_id)

        # Assertions
        self.mock_conn.update.assert_called_once()
        self.assertEqual(mock_strategy_entity.StrategyName, 'UpdatedStrategy')

    def test_create_strategy_action(self):
        """
        Test the create_strategy_action method.
        """
        # Mock data
        tenant_id = 'test_tenant'
        user_id = 1
        action_input = MagicMock()
        action_input.id = 0
        action_input.action_name = 'TestAction'
        mock_content = MagicMock(ContentId=1, ContentName='TestContent')
        self.mock_content_service.query_content_by_id.return_value = mock_content

        # Call the method
        response = self.strategy_service.create_strategy_action(action_input, tenant_id, user_id)

        # Assertions
        self.mock_conn.insert.assert_called_once()
        self.assertIsNotNone(response['data'])

    def test_del_strategy_by_id(self):
        """
        Test the del_strategy_by_id method.
        """
        # Mock data
        tenant_id = 'test_tenant'
        user_id = 1
        strategy_id = 1
        mock_strategy = StrategyEntity(Id=strategy_id, TenantId=tenant_id, IsDelete=0)
        self.mock_conn.get_by_id.return_value = mock_strategy
        self.mock_conn.filter.return_value = []

        # Call the method
        response = self.strategy_service.del_strategy_by_id(strategy_id, tenant_id, user_id)

        # Assertions
        self.mock_conn.update.assert_called_once()
        self.assertEqual(mock_strategy.IsDelete, 1)

    def test_del_strategy_action_by_id(self):
        """
        Test the del_strategy_action_by_id method.
        """
        # Mock data
        tenant_id = 'test_tenant'
        user_id = 1
        action_id = 1
        mock_action = StrategyActionEntity(Id=action_id, TenantId=tenant_id)
        self.mock_conn.get_by_id.return_value = mock_action

        # Call the method
        response = self.strategy_service.del_strategy_action_by_id(action_id, tenant_id, user_id)

        # Assertions
        self.mock_conn.insert.assert_called_once()
        self.mock_conn.delete.assert_called_once()


    def test_create_strategy_success(self):
        """测试创建策略"""
        # Mock输入
        strategy_input = MagicMock()
        strategy_input.strategyMain = MagicMock(
            is_today_push=0,
            strategy_type=2,
            job_rate_info='{"interval_type":"day","interval_value":3}',
            strategy_name="New Strategy",
            expiry_start_date=datetime(2023, 1, 1),
            expiry_end_date=datetime(2023, 12, 31),
            priority_rank=1,
            control_rate=0.2,
            status=1,
            segment_id=5
        )

        # Mock数据库操作
        mock_entity = MagicMock(Id=100)
        self.mock_conn.insert.return_value = mock_entity
        tenant_id = 'test_tenant'
        user_id = 1
        # 执行测试
        result = self.strategy_service.create_strategy(strategy_input, tenant_id, user_id)
        logger.info("result['message']")
        print(result)
        # 验证返回结果
        self.assertTrue(result['message']=='SUCCESS')
        self.assertEqual(result['data'], 100)

        # 验证字段映射
        inserted_entity = self.mock_conn.insert.call_args[0][0]
        self.assertEqual(inserted_entity.StrategyName, "New Strategy")
        self.assertEqual(inserted_entity.ScheduleType, "cycle")

    def test_delete_strategy_with_actions(self):
        """测试删除有子动作的策略"""
        # Mock关联数据
        mock_strategy = MagicMock(StrategyId=1)
        self.mock_conn.get_by_id.return_value = mock_strategy
        self.mock_conn.filter.return_value = [MagicMock()]  # 存在关联动作
        tenant_id = 'test_tenant'
        user_id = 1
        # 执行测试
        result = self.strategy_service.del_strategy_by_id(1, tenant_id, user_id)
        logger.info('result')
        logger.info(result)
        # 验证错误返回
        self.assertFalse(result['message']=='SUCCESS')
        self.assertIn("Associated actions", result['message'])


if __name__ == '__main__':
    unittest.main()