import unittest
from datetime import datetime
from unittest.mock import patch, MagicMock
from lib.db.sqlserver_orm import SQLServerORM
from models.entity.button_entity import ButtonEntity
from models.entity.role_entity import RoleEntity, RoleResourceRefEntity, RoleButtonRefEntity
from models.entity.user_entity import UserEntity
from models.view.setting_view import RoleView
from models.response import RespData
from services.setting_service import SettingService


class TestContentService(unittest.TestCase):
    def setUp(self):
        self.service = SettingService()
        self.service.conn = MagicMock(spec=SQLServerORM)

    def test_disable_user(self):
        mock_user = UserEntity(
            TenantId="1",
            UserId=1,
            UserName="test",
            Status=1,
            Email="test@example.com",
        )
        self.service.conn.get_unique.return_value = mock_user

        result = self.service.disable_user(
            tenant_id=1,
            user_id=1,
            status=0,
            login_id=2
        )
        expected_response = RespData().success(data=[])
        self.assertEqual(mock_user.Status, 0)
        self.assertEqual(result, expected_response)

    @patch('services.setting_service.aesUtil')
    @patch('lib.utils.id_util.IDUtils')
    @patch('lib.utils.date_util.DateUtils')
    def test_create_user(
            self, mock_date_utils, mock_id_utils, mock_aes_util_cls
    ):
        # Mock AES utility instance
        mock_aes_util_instance = MagicMock()
        mock_aes_util_cls.return_value = mock_aes_util_instance
        mock_aes_util_instance.decrypt_frontend.return_value = "decrypted_password"
        mock_aes_util_instance.encrypt_backend.return_value = "encrypted_password"

        # Mock IDUtils and DateUtils
        mock_id_utils.return_value.generate.return_value = "generated_user_id"
        mock_date_utils.new_to_yyyy_mm_ddhhmmss.return_value = "2023-10-01 12:34:56"

        # Call the function
        result = self.service.create_user(
            tenant_id="tenant_id",
            user_name="user_name",
            email="email@example.com",
            password="any_base64_string",
            role_id="role_id",
            login_id="login_id"
        )

        # Verify the response
        expected_response = RespData().success(data=[])
        self.assertEqual(result, expected_response)

        # Verify AES utility methods
        mock_aes_util_instance.decrypt_frontend.assert_called_once_with(cipher_text="any_base64_string")
        mock_aes_util_instance.encrypt_backend.assert_called_once_with(plain_text="decrypted_password")

        # Verify UserEntity creation and database insert
        self.service.conn.insert.assert_called_once()
        inserted_user = self.service.conn.insert.call_args[0][0]  # Get the UserEntity passed to insert
        self.assertIsInstance(inserted_user, UserEntity)

        # Verify the values of the inserted UserEntity
        self.assertEqual(inserted_user.TenantId, "tenant_id")
        self.assertEqual(inserted_user.UserName, "user_name")
        self.assertEqual(inserted_user.Email, "email@example.com")
        self.assertEqual(inserted_user.Password, "encrypted_password")
        self.assertEqual(inserted_user.RoleId, "role_id")
        self.assertEqual(inserted_user.CreatedUserId, "login_id")
        self.assertEqual(inserted_user.UpdatedUserId, "login_id")
        self.assertEqual(inserted_user.Status, "1")

    def test_update_user(self):
        mock_user = UserEntity(
            TenantId="1",
            UserId=1,
            UserName="test_user",
            Status=1,
            Email="test@example.com",
        )
        self.service.conn.get_unique.return_value = mock_user

        result = self.service.update_user(
            tenant_id="1",
            user_id=1,
            user_name="test",
            email="test@test.com",
            role_id=1,
            login_id=2
        )
        expected_response = RespData().success(data=[])
        self.assertEqual(mock_user.UserName, "test")
        self.assertEqual(mock_user.Email, "test@test.com")
        self.assertEqual(mock_user.UpdatedUserId, 2)
        self.assertEqual(result, expected_response)

    def test_view_role_list(self):
        mock_rows = [RoleEntity(
            RoleId=1,
            RoleName="test",
            RoleDesc="test",
            CreatedAt=datetime(2023, 1, 1, 12, 34, 56),
            CreatedUserId=1,
            UpdatedAt=datetime(2023, 1, 1, 12, 34, 56),
            UpdatedUserId=1
        )]
        mock_response_list = [
            {
                "role_id": 1,
                "role_name": "test",
                "role_descp": "test",
                "created_user_name": "test",
                "updated_user_name": "test",
                "created_at": "2023-01-01 12:34:56",
                "updated_at": "2023-01-01 12:34:56"
            }
        ]

        self.service.conn.filter_paged.return_value = mock_rows
        self.service.get_output_dict = MagicMock(return_value=mock_response_list)

        condition = [RoleEntity.TenantId == "1", RoleEntity.IsDelete == "0"]
        result = self.service.get_info_list(
            input_model=RoleEntity,
            output_model=RoleView,
            tenant_id="1",
            condition=condition,
            page_num=int(10),
            page_size=int(1),
            get_created=True
        )

        expected_response = RespData().success(data=mock_response_list)
        expected_response["pageSize"] = 1
        expected_response["pageNum"] = 10
        expected_response["totalCount"] = len(mock_response_list)
        self.assertEqual(result, expected_response)

    @patch('services.setting_service.IDUtils')
    @patch('services.setting_service.DateUtils')
    def test_create_role(self, mock_date_utils, mock_id_utils):
        # Mock IDUtils to return a fixed role_id
        mock_id_utils.return_value.generate.return_value = 'mocked_role_id'

        # Mock DateUtils to return a fixed date
        mock_date_utils.new_to_yyyy_mm_ddhhmmss.return_value = '2023-10-01 12:00:00'

        # Mock the insert method to return the new_role object
        self.service.conn.insert.return_value = RoleEntity(
            TenantId='tenant123',
            RoleId='mocked_role_id',
            RoleName='test_role',
            RoleDesc='test description',
            CreatedUserId='user123',
            UpdatedUserId='user123',
            CreatedAt='2023-10-01 12:00:00',
            UpdatedAt='2023-10-01 12:00:00',
            IsDelete='0'
        )
        self.service.create_resources = MagicMock(return_value=None)

        # Call the create_role method
        response = self.service.create_role(
            tenant_id='tenant123',
            role_name='test_role',
            role_desc='test description',
            login_id='user123',
            resource_list=['resource1', 'resource2'],
            button_list=['button1', 'button2']
        )

        # Assert that the response is a success
        self.assertEqual(response["code"], "200")

        # Assert that the insert method was called once
        self.service.conn.insert.assert_called_once()

        # Get the call arguments
        args, _ = self.service.conn.insert.call_args
        new_role = args[0]

        # Assert the properties of new_role
        self.assertEqual(new_role.TenantId, 'tenant123')
        self.assertEqual(new_role.RoleId, 'mocked_role_id')
        self.assertEqual(new_role.RoleName, 'test_role')
        self.assertEqual(new_role.RoleDesc, 'test description')
        self.assertEqual(new_role.CreatedUserId, 'user123')
        self.assertEqual(new_role.UpdatedUserId, 'user123')
        self.assertEqual(new_role.CreatedAt, '2023-10-01 12:00:00')
        self.assertEqual(new_role.UpdatedAt, '2023-10-01 12:00:00')
        self.assertEqual(new_role.IsDelete, '0')

    @patch('services.setting_service.SettingService.update_resource')
    def test_update_role(self, mock_update_resource):
        # Arrange
        tenant_id = "tenant1"
        role_id = "role1"
        role_name = "new_role_name"
        role_desc = "new_role_description"
        login_id = "user1"
        resource_list = ["resource1", "resource2"]
        button_list = ["button1", "button2"]

        # Mock the existing role entity
        existing_role = RoleEntity(
            TenantId=tenant_id,
            RoleId=role_id,
            RoleName="old_role_name",
            RoleDesc="old_role_description",
            CreatedUserId="user1",
            UpdatedUserId="user1",
            CreatedAt="2023-09-01 12:00:00",
            UpdatedAt="2023-09-01 12:00:00",
            IsDelete="0"
        )

        # Mock the conn.filter to return the existing role
        self.service.conn.filter.return_value = [existing_role]

        # Act
        result = self.service.update_role(
            tenant_id, role_id, role_name, role_desc, login_id, resource_list, button_list
        )

        # Assert
        # Verify the role was updated
        self.assertEqual(existing_role.RoleName, role_name)
        self.assertEqual(existing_role.RoleDesc, role_desc)
        self.assertEqual(existing_role.UpdatedUserId, login_id)

        # Verify conn.update was called with the updated role
        self.service.conn.update.assert_called_once_with(existing_role)

        # Verify update_resource was called for resources and buttons
        mock_update_resource.assert_any_call(tenant_id, role_id, resource_list, RoleResourceRefEntity, "resource")
        mock_update_resource.assert_any_call(tenant_id, role_id, button_list, RoleButtonRefEntity, "button")

        # Verify the response is successful
        self.assertEqual(result, RespData().success(data=[]))

    def test_delete_role_not_assigned(self):
        self.service.check_role_assigned = MagicMock(return_value=False)
        self.service.conn.filter.return_value = [
            MagicMock(),
            MagicMock()
        ]

        result = self.service.delete_role(tenant_id="tenant1", role_id="role1", login_id="user1")

        self.service.conn.update.assert_called_once()

        self.assertEqual(self.service.conn.delete.call_count, 4)

        self.assertEqual(result["code"], "200")

    def test_delete_role_assigned(self):
        self.service.check_role_assigned = MagicMock(return_value=True)

        result = self.service.delete_role(tenant_id="tenant1", role_id="role1", login_id="user1")

        self.assertEqual(result["code"], "403")
        self.assertEqual(result["message"], "Unable to delete: The role is assigned to a user")

    def test_create_resources_Resource(self):

        tenant_id = "1"
        role_id = 1
        resource_list = [1, 2]
        input_model = RoleResourceRefEntity

        self.service.create_resources(tenant_id, role_id, resource_list, input_model)
        insert_calls = self.service.conn.insert.call_args_list
        # Assert that the insert method was called twice
        self.assertEqual(len(insert_calls), 2)
        # Assert that the insert method was called with the correct arguments
        first_insert_args = insert_calls[0][0]
        self.assertEqual(first_insert_args[0].ResourceId, 1)
        # Assert that the insert method was called with the correct arguments
        second_insert_args = insert_calls[1][0]
        self.assertEqual(second_insert_args[0].ResourceId, 2)

    def test_update_resource(self):
        tenant_id = 1
        role_id = 1
        resource_list = [1, 2]
        input_model = RoleResourceRefEntity
        resource_type = 'resource'

        self.service.conn.filter.return_value = [
            RoleResourceRefEntity(ResourceId=1), RoleResourceRefEntity(ResourceId=2)
        ]
        self.service.generate_resource_list_diff = MagicMock(return_value=([3], [1]))

        self.service.update_resource(tenant_id, role_id, resource_list, input_model, resource_type)

        insert_calls = self.service.conn.insert.call_args
        self.assertEqual(insert_calls[0][0].ResourceId, 3)

        delete_calls = self.service.conn.delete.call_args
        self.assertEqual(delete_calls[0][0].ResourceId, 1)

    def test_delete_resource_ButtonInDeletionList_ButtonDeleted(self):
        button = ButtonEntity(ButtonId=1)
        self.service.delete_resource([button], [1], resource_type="button")
        self.service.conn.delete.assert_called_once_with(button)