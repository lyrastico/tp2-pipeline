"""Base fetcher with retry + rate limiting."""
from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from typing import Generator, Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log

from ..config import APIConfig

logger = logging.getLogger(__name__)

class BaseFetcher(ABC):
    def __init__(self, config: APIConfig):
        self.config = config
        self.stats = {"requests_made": 0, "requests_failed": 0, "items_fetched": 0}

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException)),
        before_sleep=before_sleep_log(logger, logging.WARNING),
    )
    def _make_request(self, endpoint: str, params: dict | None = None) -> dict[str, Any]:
        url = f"{self.config.base_url}{endpoint}"
        with httpx.Client(timeout=self.config.timeout, headers=self.config.headers) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            self.stats["requests_made"] += 1
            return resp.json()

    def _rate_limit(self):
        time.sleep(self.config.rate_limit)

    @abstractmethod
    def fetch_batch(self, **kwargs) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def fetch_all(self, **kwargs) -> Generator[dict, None, None]:
        raise NotImplementedError

    def get_stats(self) -> dict:
        return dict(self.stats)
