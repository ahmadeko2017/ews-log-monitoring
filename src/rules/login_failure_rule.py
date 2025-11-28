from collections import Counter
from typing import Any, Dict, List

from .base_rule import BaseRule, RuleResult
from ..config import RuleThresholdConfig


class LoginFailureRule(BaseRule):
    def __init__(self, conf: RuleThresholdConfig) -> None:
        self.conf = conf

    def evaluate(self, logs: List[Dict[str, Any]]) -> RuleResult:
        failures: List[str] = []

        for log in logs:
            if log.get("event_type") == "LOGIN_FAILED":
                key = f"{log.get('username', 'unknown')}@{log.get('client_ip', 'unknown')}"
                failures.append(key)

        if not failures:
            return RuleResult(False)

        counter = Counter(failures)
        offenders = [
            (k, v) for k, v in counter.items() if v >= self.conf.login_failure_threshold
        ]

        if offenders:
            details = ", ".join(f"{k}: {v}x" for k, v in offenders)
            msg = (
                "Terdeteksi login gagal berulang di atas threshold: "
                f"{details} (threshold: {self.conf.login_failure_threshold}x)"
            )
            return RuleResult(True, msg)

        return RuleResult(False)
