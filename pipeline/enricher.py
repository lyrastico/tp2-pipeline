"""Enrichissement (OpenFoodFacts -> géocodage)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from tqdm import tqdm

from .fetchers.adresse import AdresseFetcher
from .models import GeocodingResult

@dataclass
class EnrichmentStats:
    total_processed: int = 0
    successfully_enriched: int = 0
    failed_enrichment: int = 0

    @property
    def success_rate(self) -> float:
        return (self.successfully_enriched / self.total_processed * 100) if self.total_processed else 0.0

class DataEnricher:
    def __init__(self):
        self.geocoder = AdresseFetcher()
        self.stats = EnrichmentStats()

    def extract_addresses(self, products: List[dict], address_field: str = "stores") -> List[str]:
        addresses = set()
        for p in products:
            raw = p.get(address_field, "")
            if isinstance(raw, str) and raw.strip():
                for part in raw.split(","):
                    s = part.strip()
                    if len(s) >= 4:
                        addresses.add(s)
        return list(addresses)

    def build_geocoding_cache(self, addresses: List[str]) -> Dict[str, GeocodingResult]:
        cache: Dict[str, GeocodingResult] = {}
        for addr in tqdm(addresses, desc="Géocodage"):
            cache[addr] = self.geocoder.geocode_single(addr)
        return cache

    def enrich_products(self, products: List[dict], cache: Dict[str, GeocodingResult], address_field: str = "stores") -> List[dict]:
        enriched = []
        for p in tqdm(products, desc="Enrichissement"):
            self.stats.total_processed += 1
            ep = dict(p)
            raw = p.get(address_field, "")
            first = raw.split(",")[0].strip() if isinstance(raw, str) else ""
            geo = cache.get(first)
            if geo:
                ep["store_address"] = geo.label
                ep["latitude"] = geo.latitude
                ep["longitude"] = geo.longitude
                ep["city"] = geo.city
                ep["postal_code"] = geo.postal_code
                ep["geocoding_score"] = geo.score
                if geo.is_valid:
                    self.stats.successfully_enriched += 1
                else:
                    self.stats.failed_enrichment += 1
            enriched.append(ep)
        return enriched

    def get_stats(self) -> dict:
        return {
            "total_processed": self.stats.total_processed,
            "successfully_enriched": self.stats.successfully_enriched,
            "failed_enrichment": self.stats.failed_enrichment,
            "success_rate": self.stats.success_rate,
            "geocoder": self.geocoder.get_stats(),
        }
