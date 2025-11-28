import logging
from typing import Any, Dict

import requests

from .base_notifier import BaseNotifier

logger = logging.getLogger(__name__)


class TelegramNotifier(BaseNotifier):
    def __init__(
        self,
        token: str,
        chat_id: str,
        parse_mode: str | None = None,
        timeout: int = 10,
    ) -> None:
        self.token = token.strip()
        self.chat_id = chat_id.strip()
        self.parse_mode = parse_mode
        self.timeout = timeout

    def send(self, message: str) -> None:
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload: Dict[str, Any] = {"chat_id": self.chat_id, "text": message}
        if self.parse_mode:
            payload["parse_mode"] = self.parse_mode

        try:
            resp = requests.post(url, json=payload, timeout=self.timeout)
        except Exception:
            logger.exception("Gagal mengirim alert ke Telegram")
            return

        if resp.status_code != 200:
            logger.warning(
                "Gagal mengirim alert ke Telegram (status %s): %s",
                resp.status_code,
                resp.text,
            )
