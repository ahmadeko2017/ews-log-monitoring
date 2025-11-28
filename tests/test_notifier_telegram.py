import unittest
from unittest.mock import MagicMock, patch

from src.notifier.telegram_notifier import TelegramNotifier


class TelegramNotifierTest(unittest.TestCase):
    @patch("src.notifier.telegram_notifier.requests.post")
    def test_send_success(self, mock_post: MagicMock) -> None:
        mock_post.return_value.status_code = 200
        notifier = TelegramNotifier("token", "chat")

        notifier.send("hello")

        mock_post.assert_called_once_with(
            "https://api.telegram.org/bottoken/sendMessage",
            json={"chat_id": "chat", "text": "hello"},
            timeout=10,
        )

    @patch("src.notifier.telegram_notifier.requests.post")
    def test_send_handles_exception(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = Exception("network")
        notifier = TelegramNotifier("token", "chat")

        # Should not raise
        notifier.send("hello")


if __name__ == "__main__":
    unittest.main()
