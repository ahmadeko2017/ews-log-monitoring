from typing import Any, Dict, List

from .base_rule import BaseRule, RuleResult
from ..config import RuleThresholdConfig


class HighValueTransactionRule(BaseRule):
    def __init__(self, conf: RuleThresholdConfig) -> None:
        self.conf = conf

    def evaluate(self, logs: List[Dict[str, Any]]) -> RuleResult:
        suspicious: List[Dict[str, Any]] = []

        for log in logs:
            if log.get("event_type") == "TRANSACTION":
                try:
                    amount = float(log.get("amount", 0))
                except (TypeError, ValueError):
                    continue

                if amount >= self.conf.high_value_amount:
                    suspicious.append(log)

        if suspicious:
            count = len(suspicious)
            msg = (
                f"{count} transaksi bernominal >= {self.conf.high_value_amount:.2f} "
                "terdeteksi dalam periode pemantauan."
            )
            return RuleResult(True, msg)

        return RuleResult(False)
