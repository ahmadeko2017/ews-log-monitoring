import argparse
import logging
import os
import signal
import time
from typing import Any, Dict, List

from .config import NotifierConfig, RuleThresholdConfig, load_settings
from .elasticsearch_client import ElasticsearchClient
from .rules.base_rule import BaseRule
from .rules.error_rate_rule import ErrorRateRule
from .rules.login_failure_rule import LoginFailureRule
from .rules.high_value_tx_rule import HighValueTransactionRule
from .notifier.base_notifier import BaseNotifier
from .notifier.console_notifier import ConsoleNotifier
from .notifier.telegram_notifier import TelegramNotifier

logger = logging.getLogger(__name__)


def configure_logging(environment: str) -> None:
    env_level = os.getenv("LOG_LEVEL")
    level_name = env_level or ("DEBUG" if environment.lower() == "dev" else "INFO")
    level = getattr(logging, level_name.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def build_rules(conf: RuleThresholdConfig) -> List[BaseRule]:
    return [
        ErrorRateRule(conf),
        LoginFailureRule(conf),
        HighValueTransactionRule(conf),
    ]


def build_notifiers(conf: NotifierConfig) -> List[BaseNotifier]:
    channels = [c.lower() for c in conf.channels or []]
    notifiers: List[BaseNotifier] = []

    if "console" in channels:
        notifiers.append(ConsoleNotifier())

    if "telegram" in channels:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        chat_id = os.getenv("TELEGRAM_CHAT_ID")
        parse_mode = os.getenv("TELEGRAM_PARSE_MODE") or conf.telegram_parse_mode

        if not token or not chat_id:
            logger.warning(
                "Channel telegram diaktifkan namun TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID belum di-set; dilewati"
            )
        else:
            notifiers.append(
                TelegramNotifier(
                    token=token,
                    chat_id=chat_id,
                    parse_mode=parse_mode,
                )
            )

    if not notifiers:
        logger.warning("Tidak ada notifier aktif, fallback ke ConsoleNotifier")
        notifiers.append(ConsoleNotifier())

    return notifiers


def evaluate_rules(
    rules: List[BaseRule],
    logs: List[Dict[str, Any]],
    notifiers: List[BaseNotifier],
    dry_run: bool = False,
) -> int:
    triggered = 0
    for rule in rules:
        rule_name = rule.__class__.__name__
        try:
            result = rule.evaluate(logs)
        except Exception:
            logger.exception("Rule %s gagal dievaluasi", rule_name)
            continue

        if result:
            triggered += 1
            message = result.message or f"{rule_name} terpicu tanpa pesan"
            if dry_run:
                logger.info("[dry-run] %s", message)
            else:
                for notifier in notifiers:
                    try:
                        notifier.send(message)
                    except Exception:
                        logger.exception(
                            "Gagal mengirim alert via %s", notifier.__class__.__name__
                        )
            logger.info("Rule %s terpicu", rule_name)
        else:
            logger.debug("Rule %s tidak terpicu", rule_name)
    return triggered


def run_once(
    es_client: ElasticsearchClient,
    rules: List[BaseRule],
    notifiers: List[BaseNotifier],
    lookback_minutes: int,
    dry_run: bool,
) -> int:
    logs = es_client.query_recent_logs()
    if not logs:
        logger.warning(
            "Tidak ada log ditemukan dalam %d menit terakhir; semua rule dilewati",
            lookback_minutes,
        )
        return 0

    triggered = evaluate_rules(rules, logs, notifiers, dry_run=dry_run)
    logger.info("Evaluasi selesai: %d/%d rule terpicu", triggered, len(rules))
    return triggered


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="EWS Log Monitoring")
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Jalankan terus-menerus dengan interval tertentu",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Jeda antar eksekusi (detik) saat --loop aktif. Default: 60",
    )
    parser.add_argument(
        "--lookback-minutes",
        type=int,
        help="Override lookback_minutes dari konfigurasi",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Jalankan evaluasi tanpa mengirim notifikasi",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_settings()

    if args.lookback_minutes is not None:
        config.es.lookback_minutes = args.lookback_minutes

    configure_logging(config.environment)
    logger.info(
        "Memulai evaluasi EWS (env=%s, lookback=%d menit, mode=%s)",
        config.environment,
        config.es.lookback_minutes,
        "loop" if args.loop else "once",
    )
    if args.dry_run:
        logger.info("Mode dry-run aktif: tidak ada notifikasi yang dikirim")

    notifiers = build_notifiers(config.notifier)
    logger.info(
        "Notifier aktif: %s",
        ", ".join(n.__class__.__name__ for n in notifiers),
    )
    es_client = ElasticsearchClient(config.es)
    rules = build_rules(config.rules)

    if not args.loop:
        run_once(
            es_client=es_client,
            rules=rules,
            notifiers=notifiers,
            lookback_minutes=config.es.lookback_minutes,
            dry_run=args.dry_run,
        )
        return

    stop = {"flag": False}

    def handle_signal(signum, frame) -> None:  # type: ignore[arg-type]
        logger.info("Signal %s diterima, menghentikan loop...", signum)
        stop["flag"] = True

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    while not stop["flag"]:
        start_time = time.time()
        run_once(
            es_client=es_client,
            rules=rules,
            notifiers=notifiers,
            lookback_minutes=config.es.lookback_minutes,
            dry_run=args.dry_run,
        )
        elapsed = time.time() - start_time
        sleep_time = max(0, args.interval - int(elapsed))
        if stop["flag"]:
            break
        logger.info("Tidur %d detik sebelum evaluasi berikutnya", sleep_time)
        time.sleep(sleep_time)


if __name__ == "__main__":
    main()
