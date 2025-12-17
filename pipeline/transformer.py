"""Transformations & nettoyage."""
from __future__ import annotations

import numpy as np
import pandas as pd

class DataTransformer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.transformations_applied: list[str] = []

    def remove_duplicates(self, subset: list[str] | None = None):
        initial = len(self.df)
        if subset is None:
            subset = ["code"] if "code" in self.df.columns else [self.df.columns[0]]
        self.df = self.df.drop_duplicates(subset=subset, keep="first")
        removed = initial - len(self.df)
        self.transformations_applied.append(f"Doublons supprimés: {removed}")
        return self

    def handle_missing_values(self, numeric_strategy: str = "median", text_strategy: str = "unknown"):
        num_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in num_cols:
            nulls = self.df[col].isna().sum()
            if nulls == 0:
                continue
            if numeric_strategy == "median":
                fill = self.df[col].median()
            elif numeric_strategy == "mean":
                fill = self.df[col].mean()
            elif numeric_strategy == "zero":
                fill = 0
            else:
                fill = None
            if fill is not None and not pd.isna(fill):
                self.df[col] = self.df[col].fillna(fill)
                self.transformations_applied.append(f"{col}: {nulls} nulls -> {fill}")

        txt_cols = self.df.select_dtypes(include=["object", "string"]).columns
        for col in txt_cols:
            nulls = self.df[col].isna().sum()
            if nulls:
                self.df[col] = self.df[col].fillna(text_strategy)
                self.transformations_applied.append(f"{col}: {nulls} nulls -> '{text_strategy}'")

        for ncol in ["energy_100g", "sugars_100g", "fat_100g", "salt_100g"]:
            if ncol in self.df.columns:
                self.df[ncol] = pd.to_numeric(self.df[ncol], errors="coerce")

        return self


    def normalize_text_columns(self, columns: list[str] | None = None):
        if columns is None:
            columns = self.df.select_dtypes(include=["object","string"]).columns.tolist()
        for col in columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].astype("string").str.strip().str.lower()
        self.transformations_applied.append(f"Normalisation texte: {columns}")
        return self

    def add_derived_columns(self):
        if "sugars_100g" in self.df.columns:
            # Forcer en numérique (les chaînes non convertibles -> NaN)
            self.df["sugars_100g"] = pd.to_numeric(self.df["sugars_100g"], errors="coerce")

            self.df["sugar_category"] = pd.cut(
                self.df["sugars_100g"],
                bins=[-np.inf, 5, 15, 30, np.inf],
                labels=["faible", "modéré", "élevé", "très_élevé"],
            )
            self.transformations_applied.append("Ajout: sugar_category")

        if "geocoding_score" in self.df.columns:
            self.df["is_geocoded"] = self.df["geocoding_score"].fillna(0) >= 0.5
            self.transformations_applied.append("Ajout: is_geocoded")
        return self

    def get_result(self) -> pd.DataFrame:
        return self.df

    def get_summary(self) -> str:
        return "\n".join([f"• {t}" for t in self.transformations_applied])
