import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# test_label_service.py
import unittest
from unittest.mock import MagicMock, patch, call
from services.label_service import LabelService
from models.entity.label.label_dimension_entity import LabelDimensionEntity
from models.entity.label.label_tree_entity import LabelTreeEntity
from models.entity.label.label_dimesion_web_entity import LabelDimesionWebEntity
from models.response import RespData
from models.view.label_view import LabelTreeView, LabelFilterTreeView, LabelFilterOptionView
from datetime import datetime
from loguru import logger


import unittest
from unittest.mock import patch, MagicMock
from lib.utils.date_util import DateUtils
from models.entity.label.label_dimension_entity import LabelDimensionEntity
from models.view.label_view import LabelResponseView
from models.response import RespData
from services.label_service import LabelService




class TestLabelService(unittest.TestCase):

    def setUp(self):

        self.service = LabelService()
        self.service.conn = MagicMock()

    @patch.object(DateUtils, 'new_to_yyyy_mm_ddhhmmss')
    def test_update_label_status_success(self, mock_date):
        mock_label = LabelDimensionEntity()
        self.service.conn.get_unique.return_value = mock_label

        mock_date.return_value = "2023-10-01 12:34:56"

        result = self.service.update_label_status("label1", "tenant1", 1)

        self.assertEqual(mock_label.Status, 1)
        self.assertEqual(mock_label.UpdatedAt, "2023-10-01 12:34:56")

        self.service.conn.update.assert_called_once_with(mock_label)

        self.assertEqual(result, RespData().success({}))

    @patch.object(LabelResponseView, 'toViewList')
    @patch.object(RespData, 'pagination')
    def test_get_label_listByLevel_normal(self, mock_pagination, mock_toViewList):
        mock_entity = MagicMock(spec=LabelDimensionEntity)
        mock_entity.CreatedAt = "2023-01-01"
        mock_entity.LabelDimCode = "code"
        mock_entity.LabelDimLevel3 = "level3"
        mock_entity.LabelDimParent = 1
        mock_entity.LabelDimName = "name"
        mock_entity.LabelDimType = "type"
        mock_entity.Id = 1
        mock_entity.Status = "status"

        self.service.conn.count.return_value = 1
        self.service.conn.filter_paged.return_value = [mock_entity]

        mock_toViewList.return_value = [MagicMock()]
        mock_pagination.return_value = RespData()

        result = self.service.get_label_listByLevel("tenant_id", 1, 1, 10)

        self.assertIsInstance(result, RespData)
        self.service.conn.count.assert_called_once()
        self.service.conn.filter_paged.assert_called_once()
        mock_toViewList.assert_called_once()
        mock_pagination.assert_called_once()

        # initialize mock database connection
        self.mock_conn = MagicMock()
        self.service = LabelService()
        self.service.conn = self.mock_conn


    def test_search_label_value(self):
        """test label search"""
        # mock database
        mock_label = LabelDimensionEntity(
            Id=1,
            TenantId="tenant_01",
            LabelDimCode="TEST_001",
            LabelDimName="testlabel",
            LabelDimType="CATEGORY",
            LabelDimLevel1="1",
            LabelDimLevel2="2",
            LabelDimLevel3="3",
            LabelDimParent="1",
            LabelSample="",
            CreatedAt=datetime.strptime("2023-10-01 12:00:00",'%Y-%m-%d %H:%M:%S'),
            UpdatedAt=datetime.strptime("2023-10-01 12:00:00",'%Y-%m-%d %H:%M:%S'),
            Status=1,
            IsDelete=0,
        )
        
        # mock return value
        self.mock_conn.count.return_value = 1
        self.mock_conn.filter_paged.return_value = [mock_label]

        # execute test
        result = self.service.search_label_value("tenant_01", "TEST", "test", 1, 10)
        logger.info('result:')
        logger.info(result)
        # validate assertions
        self.assertEqual(result['totalCount'], 1)
        data = {'create_time': '2023-10-01'
                , 'dim_code': 'TEST_001'
                , 'dim_level_3': '3'
                , 'dim_level_parent': '1'
                , 'dim_name_cn': 'testlabel'
                , 'dim_name_en': ''
                , 'dim_type': 'CATEGORY'
                , 'id': 1
                , 'status': 1
                , 'tag_sample': ''
                , 'use_type': ''}
        expected_response = RespData().pagination([data], 1, 10, 1)
        logger.info('expected_response:')
        logger.info(expected_response)
        self.assertEqual(result, expected_response)

 

    @patch('services.label_service.DateUtils.new_to_yyyy_mm_ddhhmmss')
    def test_update_label_status(self, mock_date):
        """test update label status"""
        # set mock data
        mock_date.return_value = "2023-10-01 12:00:00"
        mock_entity = MagicMock(spec=LabelDimensionEntity)
        self.mock_conn.get_unique.return_value = mock_entity

        # execute test
        result = self.service.update_label_status("TAG_001", "tenant_01", 2)


        # self.mock_conn.update.assert_called_with(mock_entity)
        logger.info('result:')
        logger.info(result)
        self.assertEqual(mock_entity.Status, 2)
        self.assertTrue(result['message'] == 'SUCCESS')


    def test_get_label_tree_options(self):
        """Test label tree generation logic with recursive call mocking"""
        # Mock tree node data
        # Root node
        mock_root = MagicMock(spec=LabelTreeEntity)
        mock_root.Id = 1
        mock_root.LabelLevelName = "根节点"  # Root node
        mock_root.Level = 1
        mock_root.ParentId = None  # Explicitly set parent to None

        # Child node
        mock_child = MagicMock(spec=LabelTreeEntity)
        mock_child.Id = 2
        mock_child.LabelLevelName = "子节点"  # Child node
        mock_child.Level = 2
        mock_child.ParentId = 1

        # Grandchild node
        mock_grandchild = MagicMock(spec=LabelTreeEntity)
        mock_grandchild.Id = 3
        mock_grandchild.LabelLevelName = "孙节点"  # Grandchild node
        mock_grandchild.Level = 3
        mock_grandchild.ParentId = 2

        # Set up mock sequence for recursive calls
        self.service.conn.filter.side_effect = [
            [mock_root],        # First call: get root node
            [mock_child],       # Second call: get child node
            [],                 # Third call: no children for grandchild
            [mock_grandchild],  # Fourth call: get grandchild (for complex structure)
            []                  # Termination
        ]

        # Execute test
        result = self.service.get_label_tree_options("tenant_01")

        # Validate response structure
        self.assertEqual(result['message'], 'SUCCESS')
        
        # Verify tree structure
        root_nodes = result['data']
        self.assertEqual(len(root_nodes), 1)  # Should have 1 root node
        
        # Verify root node properties
        root_node = root_nodes[0]
        self.assertEqual(root_node.title, "根节点")  # Root node title
        self.assertEqual(root_node.level, 1)  # Root node level
        
        # Verify child node
        self.assertEqual(len(root_node.children), 1)  # Root should have 1 child
        child_node = root_node.children[0]
        self.assertEqual(child_node.title, "子节点")  # Child node title
        self.assertEqual(child_node.level, 2)  # Child node level

        # Verify database call count
        self.assertEqual(self.service.conn.filter.call_count, 3)  # Root + child + grandchild

        # Verify first call arguments (root node query)
        first_call_args = self.service.conn.filter.call_args_list[0]
        logger.info(f'first_call_args {first_call_args[0][1][1]}')
        self.assertEqual(first_call_args[0][0], LabelTreeEntity)  # Verify entity type

        # Verify second call arguments (child node query)
        second_call_args = self.service.conn.filter.call_args_list[1]
        logger.info(f'second_call_args {second_call_args[0][1][0]}')
        self.assertEqual(second_call_args[0][0], LabelTreeEntity)  # Verify entity type
        # Uncomment to validate parent ID condition:
        # self.assertEqual(
        #     second_call_args[0][1][0],
        #     [LabelTreeEntity.ParentId == 1]  # Verify parent ID condition
        # )
        
    def test_label_filter_options(self):
        """test label filter options"""
        # mock data
        mock_web_entity = MagicMock(spec=LabelDimesionWebEntity)
        mock_web_entity.LabelDimCode = "FILTER_01"
        mock_web_entity.UseType = "CATEGORY"

        # set mock return value
        self.mock_conn.filter.return_value = [mock_web_entity]
        self.service.get_label_filter_tree = MagicMock(return_value=["mock_tree"])

        # execute test
        result = self.service.getLabelFilterOptions("tenant_01", 123)
        logger.info('resultlast:')
        logger.info(result)
        # validate data structure
        self.assertEqual(result['data'].tags, "FILTER_01")
        self.assertEqual(result['data'].children["FILTER_01"]["type"], "CATEGORY")
        self.assertEqual(result['data'].options, ["mock_tree"])

    def test_label_pagination(self):
        """test_label_pagination"""
        # mock data
        mock_entity = MagicMock(spec=LabelDimensionEntity)
        mock_entity.Id = 1
        mock_entity.LabelDimCode = "PAGE_001"

        mock_label = LabelDimensionEntity(
            Id=1,
            TenantId="tenant_01",
            LabelDimCode="TEST_001",
            LabelDimName="testlabel",
            LabelDimType="CATEGORY",
            LabelDimLevel1="1",
            LabelDimLevel2="2",
            LabelDimLevel3="3",
            LabelDimParent="1",
            LabelSample="",
            CreatedAt=datetime.strptime("2023-10-01 12:00:00",'%Y-%m-%d %H:%M:%S'),
            UpdatedAt=datetime.strptime("2023-10-01 12:00:00",'%Y-%m-%d %H:%M:%S'),
            Status=1,
            IsDelete=0,
        )
        
        # set mock return value 
        self.mock_conn.count.return_value = 100
        self.mock_conn.filter_paged.return_value = [mock_label]

        # execute test 
        result = self.service.get_label_listByLevel("tenant_01", 5, 3, 20)
        logger.info('resultthelast:')
        logger.info(result)
        # validate pagination parameters 
        self.assertEqual(result['curPage'], 3)
        self.assertEqual(result['pageSize'], 20)
        self.assertEqual(result['totalCount'], 100)


if __name__ == '__main__':
    unittest.main()

