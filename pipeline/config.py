"""Configuration centralisée du pipeline."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"

for dir_path in [RAW_DIR, PROCESSED_DIR, REPORTS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

@dataclass
class APIConfig:
    name: str
    base_url: str
    timeout: int
    rate_limit: float  # seconds between requests
    headers: dict | None = None

    def __post_init__(self):
        self.headers = self.headers or {}

OPENFOODFACTS_CONFIG = APIConfig(
    name="OpenFoodFacts",
    base_url="https://world.openfoodfacts.org/api/v2",
    timeout=60,
    rate_limit=1.5,
    headers={"User-Agent": "IPSSI-TP-Pipeline/1.0 (contact@ipssi.fr)"},
)

ADRESSE_CONFIG = APIConfig(
    name="API Adresse",
    base_url="https://api-adresse.data.gouv.fr",
    timeout=10,
    rate_limit=0.1,
)

MAX_ITEMS = 500
BATCH_SIZE = 50

QUALITY_THRESHOLDS = {
    "completeness_min": 0.7,
    "geocoding_score_min": 0.5,
    "duplicates_max_pct": 5.0,
}
