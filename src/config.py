import os
from dataclasses import dataclass, field
from typing import List

from dotenv import load_dotenv
import yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

load_dotenv(os.path.join(BASE_DIR, ".env"))


@dataclass
class ElasticsearchConfig:
    url: str
    username: str | None = None
    password: str | None = None
    index_pattern: str = "logs-*"
    lookback_minutes: int = 5


@dataclass
class RuleThresholdConfig:
    error_rate_threshold: float
    login_failure_threshold: int
    high_value_amount: float


@dataclass
class NotifierConfig:
    channels: List[str] = field(default_factory=lambda: ["console"])
    telegram_parse_mode: str | None = None


@dataclass
class AppConfig:
    es: ElasticsearchConfig
    rules: RuleThresholdConfig
    notifier: NotifierConfig
    environment: str = "dev"


def load_settings() -> AppConfig:
    settings_path = os.path.join(BASE_DIR, "config", "settings.yml")
    with open(settings_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    es_conf = ElasticsearchConfig(
        url=os.getenv("ES_URL", data["elasticsearch"]["url"]),
        username=os.getenv("ES_USERNAME") or data["elasticsearch"].get("username"),
        password=os.getenv("ES_PASSWORD") or data["elasticsearch"].get("password"),
        index_pattern=data["elasticsearch"].get("index_pattern", "logs-*"),
        lookback_minutes=data["elasticsearch"].get("lookback_minutes", 5),
    )

    rules_conf = RuleThresholdConfig(
        error_rate_threshold=data["rules"]["error_rate_threshold"],
        login_failure_threshold=data["rules"]["login_failure_threshold"],
        high_value_amount=data["rules"]["high_value_amount"],
    )

    notifier_data = data.get("notifier", {}) or {}
    notifier_conf = NotifierConfig(
        channels=notifier_data.get("channels", ["console"]),
        telegram_parse_mode=notifier_data.get("telegram_parse_mode"),
    )

    return AppConfig(
        es=es_conf,
        rules=rules_conf,
        notifier=notifier_conf,
        environment=data.get("environment", "dev"),
    )
