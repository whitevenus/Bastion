import unittest
from datetime import datetime
from unittest.mock import patch, MagicMock
from services.content_service import ContentService
from models.view.content_view import ContentDetailView
from models.entity.content.content_entity import ContentSMSEntity, ContentEmailEntity


class TestContentService(unittest.TestCase):
    def setUp(self):
        self.service = ContentService()
        self.service.conn = MagicMock()

    @patch('services.content_service.logger')
    def test_get_content_list(self, mock_logger):
        mock_result = MagicMock()
        mock_result._mapping = {
            'Id': 1,
            'TenantId': 'tenant1',
            'ContentId': 1,
            'ContentName': 'Test Content',
            'CreatedAt': '2023-01-01',
            'CreatedUserName': 'User1'
        }
        self.service.conn.session.execute.return_value.fetchall.return_value = [mock_result]

        resp = self.service.get_content_list('tenant1', '1')

        self.assertEqual(resp['code'], "200")
        self.assertEqual(len(resp['data']), 1)
        self.assertEqual(resp['data'][0].content_name, 'Test Content')
        self.assertEqual(resp['data'][0].created_user_name, 'User1')
        self.assertEqual(resp['data'][0].content_id, "1")
        mock_logger.info.assert_called()

    @patch('models.view.content_view.ContentDetailView.toView')
    def test_get_content_detail(self, mock_toView):
        mock_content_entity = ContentSMSEntity(
            Id=1,
            TenantId='test_tenant',
            ContentId=1,
            ContentName='Test Content',
            Content='Test content detail',
            Link='http://example.com',
            ChannelId="1",
            Type='video',
            CreatedAt=datetime.now(),
            CreatedUserId=1,
            UpdatedAt=datetime.now(),
            UpdatedUserId=1,
            IsDelete='N'
        )
        self.service.conn.get_unique.return_value = mock_content_entity

        mock_content_view = ContentDetailView(
            content_id='1',
            content_name='Test Content',
            content='Test content detail',
            link='http://example.com'
        )
        mock_toView.return_value = [mock_content_view]

        result = self.service.get_content_detail('test_tenant', 1, "1")

        self.assertEqual(result["code"], "200")
        self.assertEqual(result["data"], mock_content_view)

    @patch('services.content_service.IDUtils')
    @patch('services.content_service.DateUtils')
    def test_create_sms_content(self, mock_date_utils, mock_id_utils):
        mock_id_utils.return_value.generate.return_value = "mock_content_id"

        mock_date_utils.new_to_yyyy_mm_ddhhmmss.return_value = "2023-10-01 12:00:00"

        result = self.service.create_sms_content(
            tenantId="mock_tenant_id",
            contentName="mock_content_name",
            content="mock_content",
            link="mock_link",
            channelId=1,
            loginId="mock_login_id"
        )

        self.service.conn.insert.assert_called_once()
        inserted_content = self.service.conn.insert.call_args[0][0]

        self.assertEqual(result["code"], "200")
        self.assertEqual(result["data"], [])
        self.assertEqual(inserted_content.Content, "mock_content")
        self.assertEqual(inserted_content.ContentName, "mock_content_name")
        self.assertEqual(inserted_content.ChannelId, 1)
        self.assertEqual(inserted_content.Status, 1)

    @patch('services.content_service.IDUtils')
    @patch('services.content_service.DateUtils')
    def test_create_email_content(self, mock_date_utils, mock_id_utils):
        mock_id_utils.return_value.generate.return_value = "mock_content_id"

        mock_date_utils.new_to_yyyy_mm_ddhhmmss.return_value = "2023-10-01 12:00:00"

        self.service.conn.insert.return_value = None

        result = self.service.create_email_content(
            tenantId="mock_tenant_id",
            contentName="mock_content_name",
            subject="mock_subject",
            content="mock_content",
            channelId="mock_channel_id",
            loginId="mock_login_id",
            contentValue="mock_content_value",
            templateId="mock_template_id"
        )

        self.service.conn.insert.assert_called_once()
        inserted_content = self.service.conn.insert.call_args[0][0]

        self.assertTrue(result["code"], "200")
        self.assertEqual(result["data"], [])
        self.assertEqual(inserted_content.Content, "mock_content")
        self.assertEqual(inserted_content.ContentName, "mock_content_name")
        self.assertEqual(inserted_content.ChannelId, 2)
        self.assertEqual(inserted_content.Status, 1)
        self.assertEqual(inserted_content.ContentValue, "mock_content_value")

    @patch('services.content_service.logger')
    def test_del_content(self, mock_logger):
        mock_content = ContentSMSEntity(
            TenantId="1",
            ContentId=1,
            ContentName="mock_content_name",
            Content="mock_content",
            Link="mock_link",
            ChannelId=1,
            Type="mock_type",
            Status=1,
            CreatedAt=datetime(2023, 1, 1),
            CreatedUserId=1,
            UpdatedAt=datetime(2023, 1, 1),
            UpdatedUserId=1,
            IsDelete="0"
        )

        self.service.conn.get_unique.return_value = mock_content

        result = self.service.del_content(
            tenantId="tenant1",
            channelId="1",
            contentId=1,
            loginId=2
        )

        self.assertEqual(mock_content.IsDelete, "1")
        self.assertEqual(mock_content.UpdatedUserId, 2)
        self.assertEqual(result["code"], "200")
        self.assertEqual(result["data"], [])

        mock_logger.info.assert_any_call("Deleting content")
        mock_logger.info.assert_any_call("Content deleted successfully")

    @patch('services.content_service.logger')
    def test_update_email_content(self, mock_logger):
        mock_content = ContentEmailEntity(
            TenantId="1",
            ContentId=1,
            ContentName="mock_content_name",
            Content="mock_content",
            ChannelId=1,
            Type="mock_type",
            Status=1,
            CreatedAt=datetime(2023, 1, 1),
            CreatedUserId=1,
            UpdatedAt=datetime(2023, 1, 1),
            UpdatedUserId=1,
            IsDelete="0",
            ContentValue="{}",
            TemplateId=1,
            Subject="mock subject"
        )

        self.service.conn.get_unique.return_value = mock_content

        result = self.service.update_email_content(
            tenantId="tenant1",
            contentId="content1",
            contentName="New Content",
            subject="New Subject",
            content="New Content Body",
            channelId="2",
            loginId="user1",
            contentValue="{}",
            templateId=2
        )

        self.assertEqual(mock_content.ContentName, "New Content")
        self.assertEqual(mock_content.Content, "New Content Body")
        self.assertEqual(mock_content.Subject, "New Subject")
        self.assertEqual(mock_content.TemplateId, 2)
        self.assertEqual(result["code"], "200")
        self.assertEqual(result["data"], [])

        mock_logger.info.assert_any_call("Updating email content")
        mock_logger.info.assert_any_call("Email content updated successfully")

    @patch('services.content_service.logger')
    def test_update_sms_content(self, mock_logger):

        mock_content = ContentSMSEntity(
            TenantId="1",
            ContentId=1,
            ContentName="mock_content_name",
            Content="mock_content",
            ChannelId=1,
            Type="mock_type",
            Status=1,
            CreatedAt=datetime(2023, 1, 1),
            CreatedUserId=1,
            UpdatedAt=datetime(2023, 1, 1),
            UpdatedUserId=1,
            IsDelete="0",
        )

        self.service.conn.get_unique.return_value = mock_content

        result = self.service.update_sms_content(
            tenantId="1",
            contentId="content1",
            contentName="New Content",
            content="New Content Body",
            link="http://example.com",
            loginId=99
        )

        self.assertEqual(mock_content.ContentName, "New Content")
        self.assertEqual(mock_content.Content, "New Content Body")
        self.assertEqual(mock_content.Link, "http://example.com")
        self.assertEqual(mock_content.UpdatedUserId, 99)
        self.assertEqual(result["code"], "200")
        self.assertEqual(result["data"], [])

        mock_logger.info.assert_any_call("Updating SMS Content")
        mock_logger.info.assert_any_call("Content updated successfully")
