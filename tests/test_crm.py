from unittest import TestCase
from unittest.mock import Mock

import httpx

from crm_client import sync_one


class TestCRM(TestCase):
    def setUp(self):
        self.client = Mock(spec=httpx.Client)
        self.client.get.return_value.status_code = 404
        self.data = dict(operation_id=7, source_matrix_id=1,
                         result_matrix_id=2, min_row=0, max_row=1,
                         created_at="2026-12-18 12:00:00")

    def test_create(self):
        self.client.post.return_value.status_code = 201
        self.assertEqual(sync_one(self.client, self.data), "создана")
        self.client.get.assert_called_once_with("deals/7")
        self.client.post.assert_called_once_with("deals", json=self.data)

    def test_duplicate(self):
        self.client.get.return_value.status_code = 200
        self.assertEqual(sync_one(self.client, self.data), "пропущена")
        self.client.post.assert_not_called()

    def test_conflict(self):
        self.client.post.return_value.status_code = 409
        self.assertEqual(sync_one(self.client, self.data), "пропущена")

    def test_unavailable(self):
        request = httpx.Request("GET", "http://localhost/deals/7")
        self.client.get.side_effect = httpx.ConnectError("offline",
                                                         request=request)
        with self.assertLogs("crm", level="ERROR"):
            status = sync_one(self.client, self.data)
            self.assertIn("ошибка соединения", status)
        self.client.post.assert_not_called()

    def test_server_error(self):
        self.client.get.return_value.status_code = 500
        self.assertEqual(sync_one(self.client, self.data), "ошибка HTTP 500")
        self.client.post.assert_not_called()
