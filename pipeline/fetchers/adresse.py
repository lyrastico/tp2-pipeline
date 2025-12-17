"""API Adresse fetcher (geocoding)."""
from __future__ import annotations

from .base import BaseFetcher
from ..config import ADRESSE_CONFIG
from ..models import GeocodingResult

class AdresseFetcher(BaseFetcher):
    def __init__(self):
        super().__init__(ADRESSE_CONFIG)

    def geocode_single(self, address: str) -> GeocodingResult:
        address = (address or "").strip()
        if not address:
            return GeocodingResult(original_address=address, score=0.0)
        try:
            data = self._make_request("/search/", params={"q": address, "limit": 1})
            feats = data.get("features", []) or []
            if not feats:
                return GeocodingResult(original_address=address, score=0.0)
            feat = feats[0]
            props = feat.get("properties", {}) or {}
            coords = (feat.get("geometry", {}) or {}).get("coordinates", [None, None])
            lon = coords[0] if len(coords) > 0 else None
            lat = coords[1] if len(coords) > 1 else None
            self.stats["items_fetched"] += 1
            return GeocodingResult(
                original_address=address,
                label=props.get("label"),
                latitude=lat,
                longitude=lon,
                score=float(props.get("score", 0.0) or 0.0),
                postal_code=props.get("postcode"),
                city_code=props.get("citycode"),
                city=props.get("city"),
            )
        except Exception:
            self.stats["requests_failed"] += 1
            return GeocodingResult(original_address=address, score=0.0)

    def fetch_batch(self, addresses: list[str]) -> list[GeocodingResult]:
        out = []
        for a in addresses:
            out.append(self.geocode_single(a))
            self._rate_limit()
        return out

    def fetch_all(self, addresses: list[str], verbose: bool = True):
        for a in addresses:
            yield self.geocode_single(a)
            self._rate_limit()
