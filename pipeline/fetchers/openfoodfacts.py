"""OpenFoodFacts fetcher (pagination)."""
from __future__ import annotations

from typing import Generator
from tqdm import tqdm

from .base import BaseFetcher
from ..config import OPENFOODFACTS_CONFIG, MAX_ITEMS, BATCH_SIZE

class OpenFoodFactsFetcher(BaseFetcher):
    def __init__(self):
        super().__init__(OPENFOODFACTS_CONFIG)
        self.fields = [
            "code","product_name","brands","categories",
            "nutriscore_grade","nova_group",
            "energy_100g","sugars_100g","fat_100g","salt_100g",
            "stores"
        ]

    def fetch_batch(self, category: str, page: int = 1, page_size: int = BATCH_SIZE) -> list[dict]:
        params = {
            "categories_tags": category,
            "page": page,
            "page_size": page_size,
            "fields": ",".join(self.fields),
        }
        try:
            data = self._make_request("/search", params=params)
            products = data.get("products", []) or []
            self.stats["items_fetched"] += len(products)
            return products
        except Exception:
            self.stats["requests_failed"] += 1
            return []

    def fetch_all(self, category: str, max_items: int = MAX_ITEMS, verbose: bool = True) -> Generator[dict, None, None]:
        page, total = 1, 0
        pbar = tqdm(total=max_items, desc=f"OpenFoodFacts [{category}]", disable=not verbose)
        while total < max_items:
            remaining = max_items - total
            page_size = min(BATCH_SIZE, remaining)
            batch = self.fetch_batch(category=category, page=page, page_size=page_size)
            if not batch:
                break
            for item in batch:
                yield item
                total += 1
                pbar.update(1)
                if total >= max_items:
                    break
            page += 1
            self._rate_limit()
        pbar.close()
