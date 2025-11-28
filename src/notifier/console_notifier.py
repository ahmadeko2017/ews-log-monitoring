from .base_notifier import BaseNotifier


class ConsoleNotifier(BaseNotifier):
    def send(self, message: str) -> None:
        print("[ALERT]", message)
