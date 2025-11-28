import unittest

from src.config import RuleThresholdConfig
from src.rules.error_rate_rule import ErrorRateRule
from src.rules.high_value_tx_rule import HighValueTransactionRule
from src.rules.login_failure_rule import LoginFailureRule


def build_conf() -> RuleThresholdConfig:
    return RuleThresholdConfig(
        error_rate_threshold=0.2,
        login_failure_threshold=3,
        high_value_amount=1000.0,
    )


class ErrorRateRuleTest(unittest.TestCase):
    def test_triggers_when_error_rate_above_threshold(self) -> None:
        logs = [{"status": 500}, {"status": 503}, {"status": 200}]
        result = ErrorRateRule(build_conf()).evaluate(logs)
        self.assertTrue(result)
        self.assertIn("Error rate tinggi", result.message or "")

    def test_ignores_invalid_status_values(self) -> None:
        logs = [{"status": "n/a"}, {"status": None}, {"status": 200}]
        result = ErrorRateRule(build_conf()).evaluate(logs)
        self.assertFalse(result)


class LoginFailureRuleTest(unittest.TestCase):
    def test_triggers_on_repeated_failures(self) -> None:
        logs = [
            {"event_type": "LOGIN_FAILED", "username": "alice", "client_ip": "1.1.1.1"},
            {"event_type": "LOGIN_FAILED", "username": "alice", "client_ip": "1.1.1.1"},
            {"event_type": "LOGIN_FAILED", "username": "alice", "client_ip": "1.1.1.1"},
            {"event_type": "LOGIN_FAILED", "username": "bob", "client_ip": "2.2.2.2"},
        ]
        result = LoginFailureRule(build_conf()).evaluate(logs)
        self.assertTrue(result)
        self.assertIn("alice@1.1.1.1", result.message or "")

    def test_returns_false_when_no_failures(self) -> None:
        logs = [{"event_type": "LOGIN_SUCCESS", "username": "alice"}]
        result = LoginFailureRule(build_conf()).evaluate(logs)
        self.assertFalse(result)


class HighValueTransactionRuleTest(unittest.TestCase):
    def test_triggers_for_high_value_transactions(self) -> None:
        logs = [
            {"event_type": "TRANSACTION", "amount": "1500"},
            {"event_type": "TRANSACTION", "amount": 2500},
        ]
        result = HighValueTransactionRule(build_conf()).evaluate(logs)
        self.assertTrue(result)
        self.assertIn("transaksi bernominal", result.message or "")

    def test_ignores_invalid_amounts(self) -> None:
        logs = [
            {"event_type": "TRANSACTION", "amount": "not-a-number"},
            {"event_type": "OTHER", "amount": 5000},
        ]
        result = HighValueTransactionRule(build_conf()).evaluate(logs)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
