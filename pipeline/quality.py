from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from litellm import completion

from .config import REPORTS_DIR
from .models import QualityMetrics

load_dotenv()

class QualityAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.metrics: QualityMetrics | None = None

    def calculate_completeness(self) -> float:
        total = self.df.size
        non_null = self.df.notna().sum().sum()
        return (non_null / total) if total else 0.0

    def count_duplicates(self) -> tuple[int, float]:
        id_col = "code" if "code" in self.df.columns else self.df.columns[0]
        dups = int(self.df.duplicated(subset=[id_col]).sum())
        pct = (dups / len(self.df) * 100) if len(self.df) else 0.0
        return dups, pct

    def calculate_geocoding_stats(self) -> tuple[float, float]:
        if "geocoding_score" not in self.df.columns:
            return 0.0, 0.0
        valid = self.df["geocoding_score"].notna() & (self.df["geocoding_score"] > 0)
        rate = (valid.sum() / len(self.df) * 100) if len(self.df) else 0.0
        avg = float(self.df.loc[valid, "geocoding_score"].mean()) if valid.any() else 0.0
        return float(rate), float(avg)

    def calculate_null_counts(self) -> dict:
        return self.df.isnull().sum().to_dict()

    def determine_grade(self, completeness: float, duplicates_pct: float, geo_rate: float) -> str:
        score = 0.0
        score += min(completeness * 40.0, 40.0)
        if duplicates_pct <= 1:
            score += 30
        elif duplicates_pct <= 5:
            score += 20
        elif duplicates_pct <= 10:
            score += 10
        if "geocoding_score" in self.df.columns:
            score += min((geo_rate / 100.0) * 30.0, 30.0)
        else:
            score += 30
        if score >= 90: return "A"
        if score >= 75: return "B"
        if score >= 60: return "C"
        if score >= 40: return "D"
        return "F"

    def analyze(self) -> QualityMetrics:
        completeness = self.calculate_completeness()
        dups, dups_pct = self.count_duplicates()
        geo_rate, geo_avg = self.calculate_geocoding_stats()
        null_counts = self.calculate_null_counts()
        valid_records = len(self.df) - dups
        grade = self.determine_grade(completeness, dups_pct, geo_rate)
        self.metrics = QualityMetrics(
            total_records=len(self.df),
            valid_records=valid_records,
            completeness_score=round(completeness, 3),
            duplicates_count=dups,
            duplicates_pct=round(dups_pct, 2),
            geocoding_success_rate=round(geo_rate, 2),
            avg_geocoding_score=round(geo_avg, 3),
            null_counts=null_counts,
            quality_grade=grade,
        )
        return self.metrics

    def generate_ai_recommendations(self) -> str:
        if not self.metrics:
            self.analyze()
        ctx = f"""Analyse qualité :
- Total: {self.metrics.total_records}
- Complétude: {self.metrics.completeness_score*100:.1f}%
- Doublons: {self.metrics.duplicates_pct:.1f}%
- Geo success: {self.metrics.geocoding_success_rate:.1f}%
- Note: {self.metrics.quality_grade}

Null counts (top 15):
{dict(sorted(self.metrics.null_counts.items(), key=lambda x: x[1], reverse=True)[:15])}
"""
        resp = completion(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Tu es expert Data Quality. Donne 5 recommandations actionnables."},
                {"role": "user", "content": ctx},
            ],
            api_key=os.getenv("OPENAI_API_KEY"),
        )
        return resp.choices[0].message.content

    def generate_report(self, output_name: str = "quality_report") -> Path:
        if not self.metrics:
            self.analyze()
        recos = self.generate_ai_recommendations()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = REPORTS_DIR / f"{output_name}_{ts}.md"

        lines = []
        lines.append("# Rapport de Qualité des Données")
        lines.append(f"**Généré le** : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        lines.append("## 📊 Métriques Globales")
        lines.append("")
        lines.append("| Métrique | Valeur |")
        lines.append("|---|---|")
        lines.append(f"| Note globale | **{self.metrics.quality_grade}** |")
        lines.append(f"| Total enregistrements | {self.metrics.total_records} |")
        lines.append(f"| Enregistrements valides | {self.metrics.valid_records} |")
        lines.append(f"| Complétude | {self.metrics.completeness_score*100:.1f}% |")
        lines.append(f"| Doublons | {self.metrics.duplicates_pct:.1f}% |")
        lines.append(f"| Géocodage réussi | {self.metrics.geocoding_success_rate:.1f}% |")
        lines.append(f"| Score géocodage moyen | {self.metrics.avg_geocoding_score:.2f} |")
        lines.append("")
        lines.append("## 📋 Valeurs manquantes (top 20)")
        lines.append("")
        lines.append("| Colonne | Nulls | % |")
        lines.append("|---|---:|---:|")
        sorted_nulls = sorted(self.metrics.null_counts.items(), key=lambda x: x[1], reverse=True)[:20]
        for col, count in sorted_nulls:
            pct = (count / self.metrics.total_records * 100) if self.metrics.total_records else 0
            lines.append(f"| {col} | {count} | {pct:.1f}% |")
        lines.append("")
        lines.append("## 🤖 Recommandations IA")
        lines.append("")
        lines.append(recos)
        lines.append("")
        lines.append("## ✅ Conclusion")
        lines.append("")
        lines.append("✅ Dataset acceptable pour l'analyse." if self.metrics.is_acceptable else "⚠️ Dataset à corriger avant analyse.")
        lines.append("")
        path.write_text("\n".join(lines), encoding="utf-8")
        return path
