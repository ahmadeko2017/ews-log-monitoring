from typing import Any, Dict, List

from .base_rule import BaseRule, RuleResult
from ..config import RuleThresholdConfig


class ErrorRateRule(BaseRule):
    def __init__(self, conf: RuleThresholdConfig) -> None:
        self.conf = conf

    def evaluate(self, logs: List[Dict[str, Any]]) -> RuleResult:
        if not logs:
            return RuleResult(False)

        total = len(logs)
        errors = 0
        for log in logs:
            status = log.get("status")
            try:
                status_code = int(status)
            except (TypeError, ValueError):
                continue
            if 500 <= status_code < 600:
                errors += 1

        error_rate = errors / total if total > 0 else 0.0

        if error_rate >= self.conf.error_rate_threshold:
            msg = (
                f"Error rate tinggi: {error_rate:.2%} "
                f"({errors}/{total} request) melebihi threshold "
                f"{self.conf.error_rate_threshold:.2%}"
            )
            return RuleResult(True, msg)

        return RuleResult(False)
