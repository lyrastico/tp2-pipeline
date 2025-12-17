#!/usr/bin/env python3
"""Entrée principale du pipeline."""
from __future__ import annotations

import argparse
import pandas as pd

from .config import MAX_ITEMS
from .fetchers.openfoodfacts import OpenFoodFactsFetcher
from .enricher import DataEnricher
from .quality import QualityAnalyzer
from .storage import save_raw_json, save_parquet
from .transformer import DataTransformer
from .logging_config import setup_logging
import logging

setup_logging()
log = logging.getLogger(__name__)


def run_pipeline(category: str, max_items: int = MAX_ITEMS, skip_enrichment: bool = False, verbose: bool = True) -> dict:
    log.info("Start pipeline category=%s max_items=%s skip_enrichment=%s", category, max_items, skip_enrichment)

    stats: dict = {}

    fetcher = OpenFoodFactsFetcher()
    products = list(fetcher.fetch_all(category=category, max_items=max_items, verbose=verbose))
    if not products:
        return {"error": "no_data"}

    stats["fetcher"] = fetcher.get_stats()
    save_raw_json(products, f"{category}_raw")

    if not skip_enrichment:
        enricher = DataEnricher()
        addrs = enricher.extract_addresses(products, "stores")
        cache = enricher.build_geocoding_cache(addrs[:100]) if addrs else {}
        products = enricher.enrich_products(products, cache, "stores")
        stats["enricher"] = enricher.get_stats()

    df = pd.DataFrame(products)
    transformer = DataTransformer(df)
    df_clean = (
        transformer
        .remove_duplicates(subset=["code"] if "code" in df.columns else None)
        .handle_missing_values(numeric_strategy="median", text_strategy="unknown")
        .normalize_text_columns(columns=["brands","categories"] if set(["brands","categories"]).issubset(df.columns) else None)
        .add_derived_columns()
        .get_result()
    )
    stats["transformations"] = transformer.transformations_applied

    analyzer = QualityAnalyzer(df_clean)
    metrics = analyzer.analyze()
    report_path = analyzer.generate_report(f"{category}_quality")
    stats["quality"] = metrics.model_dump()
    stats["report_path"] = str(report_path)

    out_path = save_parquet(df_clean, name=category, partition_cols=["is_geocoded"])
    stats["output_path"] = str(out_path)
    stats["rows"] = len(df_clean)

    return stats

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--category", "-c", default="chocolats")
    p.add_argument("--max-items", "-m", type=int, default=200)
    p.add_argument("--skip-enrichment", "-s", action="store_true")
    args = p.parse_args()
    print(run_pipeline(args.category, args.max_items, args.skip_enrichment, verbose=True))

if __name__ == "__main__":
    main()
