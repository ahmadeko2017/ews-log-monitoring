import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from elasticsearch import Elasticsearch

from .config import ElasticsearchConfig

logger = logging.getLogger(__name__)


class ElasticsearchClient:
    def __init__(self, conf: ElasticsearchConfig) -> None:
        self.conf = conf
        self.client = Elasticsearch(
            conf.url,
            http_auth=(conf.username, conf.password)
            if conf.username and conf.password
            else None,
        )

    def query_recent_logs(self) -> List[Dict[str, Any]]:
        now = datetime.now(timezone.utc)
        start = now - timedelta(minutes=self.conf.lookback_minutes)

        body = {
            "query": {
                "bool": {
                    "filter": [
                        {
                            "range": {
                                "@timestamp": {
                                    "gte": start.isoformat(),
                                    "lte": now.isoformat(),
                                }
                            }
                        }
                    ]
                }
            }
        }

        try:
            resp = self.client.search(
                index=self.conf.index_pattern,
                body=body,
                size=1000,
            )
        except Exception as exc:  # elasticsearch raises generic exceptions
            logger.exception("Gagal mengambil log dari Elasticsearch: %s", exc)
            return []

        hits = resp.get("hits", {}).get("hits", [])
        logger.info(
            "Berhasil mengambil %d log dari index '%s' (window %d menit)",
            len(hits),
            self.conf.index_pattern,
            self.conf.lookback_minutes,
        )
        return [h.get("_source", {}) for h in hits]
