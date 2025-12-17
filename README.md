# TP2 — Pipeline d’acquisition et transformation de données

## 📌 Contexte
Ce projet a été réalisé dans le cadre du **TP2 – Data Engineering**.
L’objectif est de construire un **pipeline Python robuste**, reproductible et testé.

## 🎯 Sujet choisi
**Combinaison A — Alimentaire + Géographique**

- API principale : OpenFoodFacts
- API d’enrichissement : API Adresse (BAN)
- IA : OpenAI via LiteLLM

## 🏗️ Architecture
Acquisition → Enrichissement → Transformation → Qualité → Stockage Parquet

## ⚙️ Installation
uv sync

## 🔐 Configuration
Créer un fichier `.env` :
OPENAI_API_KEY=sk-...

## ▶️ Exécution
uv run python -m pipeline.main --category biscuits --max-items 200

## 📦 Données générées
- data/raw : JSON brut
- data/processed : Parquet partitionné
- data/reports : rapports qualité + logs

## 🧪 Tests
uv run pytest -v

## 👤 Auteur
Louis Barthes
