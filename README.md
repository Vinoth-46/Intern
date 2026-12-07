# Week 1: Logistics Data Collection & Cleaning Strategies

An end-to-end Python workflow for ingesting, profiling, cleaning, and auditing public logistics data using the **U.S. Department of Transportation (BTS) Border Crossing Entry Data** (`5,000` records across `110` ports and `14` U.S. border states, Jan–Oct 2026).

## Project Structure

- `ingest_preview.py` — Programmatic Socrata API ingestion (`data.bts.gov`), schema validation, and JSON quality profiling (`raw_profile.json`).
- `cleaning_pipeline.py` — Modular `LogisticsDataCleaner` pipeline covering format normalization, deterministic deduplication, domain-aware imputation with lineage flags, and IQR outlier flagging (`cleaning_audit.json`).
- `test_cleaning_pipeline.py` — Unit tests verifying deduplication, port-code zero-padding, imputation lineage, and freight/passenger classification.
- `generate_charts.py` — Generates before/after missing-value, top-port freight volume, and outlier distribution charts in `charts/`.
- `build_report.py` — Compiles the self-contained deliverable `Week1_Logistics_Data_Collection_and_Cleaning_Report.docx`.
- `bts_border_crossing_raw.csv` & `bts_border_crossing_cleaned.csv` — Raw and cleaned datasets.

## Quickstart

```bash
pip install -r requirements.txt
python ingest_preview.py
python cleaning_pipeline.py
python -m unittest test_cleaning_pipeline.py -v
python generate_charts.py
python build_report.py
```
