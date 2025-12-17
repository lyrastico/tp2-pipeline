"""Modèles Pydantic."""
from __future__ import annotations

from datetime import datetime
from typing import Optional, Dict
from pydantic import BaseModel, Field, field_validator

class Product(BaseModel):
    code: str
    product_name: Optional[str] = None
    brands: Optional[str] = None
    categories: Optional[str] = None
    nutriscore_grade: Optional[str] = None
    nova_group: Optional[int] = None
    energy_100g: Optional[float] = None
    sugars_100g: Optional[float] = None
    fat_100g: Optional[float] = None
    salt_100g: Optional[float] = None

    store_address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    geocoding_score: Optional[float] = None

    fetched_at: datetime = Field(default_factory=datetime.now)
    quality_score: Optional[float] = None

    @field_validator("nutriscore_grade")
    @classmethod
    def validate_nutriscore(cls, v):
        if v is None:
            return None
        v2 = str(v).lower().strip()
        return v2 if v2 in {"a","b","c","d","e"} else None

    @field_validator("energy_100g","sugars_100g","fat_100g","salt_100g")
    @classmethod
    def validate_positive(cls, v):
        if v is None:
            return None
        try:
            v = float(v)
        except Exception:
            return None
        return v if v >= 0 else None

class GeocodingResult(BaseModel):
    original_address: str
    label: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    score: float = 0.0
    postal_code: Optional[str] = None
    city_code: Optional[str] = None
    city: Optional[str] = None

    @property
    def is_valid(self) -> bool:
        return self.score >= 0.5 and self.latitude is not None and self.longitude is not None

class QualityMetrics(BaseModel):
    total_records: int
    valid_records: int
    completeness_score: float
    duplicates_count: int
    duplicates_pct: float
    geocoding_success_rate: float
    avg_geocoding_score: float
    null_counts: Dict[str, int]
    quality_grade: str

    @property
    def is_acceptable(self) -> bool:
        return self.quality_grade in {"A","B","C"}
