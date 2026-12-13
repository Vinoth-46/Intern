# Logistics Data Engineering & Analytics Internship

A cleanly organized, multi-week Python project analyzing real U.S. border freight and crossing data from the **U.S. Department of Transportation — Bureau of Transportation Statistics (BTS)** (`5,000` records across `110` ports and `14` U.S. border states, Jan–Oct 2026).

---

## Repository Structure

```text
Intern/
├── README.md
├── requirements.txt
├── data/
│   ├── bts_border_crossing_raw.csv
│   └── bts_border_crossing_cleaned.csv
├── Week_1/
│   ├── ingest_preview.py
│   ├── cleaning_pipeline.py
│   ├── test_cleaning_pipeline.py
│   ├── generate_charts.py
│   ├── build_report.py
│   ├── raw_profile.json
│   ├── cleaning_audit.json
│   ├── charts/
│   └── Week1_Logistics_Data_Collection_and_Cleaning_Report.docx
└── Week_2/
    ├── week2_eda.py
    ├── week2_visualizations.py
    ├── test_week2_eda.py
    ├── build_week2_report.py
    ├── week2_eda_summary.json
    ├── charts_week2/
    └── Week2_Logistics_EDA_and_Visualization_Report.docx
```

---

## Week 1: Data Collection & Cleaning Strategies (`Week_1/`)

1. **Collect & Preview (`ingest_preview.py`)** — Downloads 5,000 real border-crossing records from `data.bts.gov`, checks expected columns, and exports `raw_profile.json`.
2. **Clean & Validate (`cleaning_pipeline.py`)** — Standardizes `1,167` truncated port codes to 4 digits, fills `18` missing state/GPS rows (`3315` → Montana), imputes `1` missing count at Eagle Pass (`45`) with a lineage flag, and flags `627` high-volume outliers (`is_outlier`) instead of deleting major hubs.
3. **Verify (`test_cleaning_pipeline.py`)** — Unit tests for deduplication, nulls, and formatting.
4. **Report (`generate_charts.py`, `build_report.py`)** — Produces `Week1_Logistics_Data_Collection_and_Cleaning_Report.docx` with concrete before/after examples and IQR fence tables.

---

## Week 2: Exploratory Data Analysis & Visualization (`Week_2/`)

1. **Statistical EDA (`week2_eda.py`)** — Computes skewness (`5.50` for Trucks), Pareto hub concentration (`13` of `101` ports handle `80%` of U.S. truck volume; Laredo alone handles `24.07%`), monthly seasonality (`+39.4%` surge from Jan to Mar), and modal correlations (`Trucks` vs. `Trains` `r = 0.605`).
2. **Visualizations (`week2_visualizations.py`)** — Generates 6 Matplotlib & Seaborn charts in `Week_2/charts_week2/` (Histogram/KDE, Boxplot + Stripplot, Pareto Chart, Seasonal Line Plot, Correlation Heatmap, and Log-Log Scatter Plot).
3. **Verify (`test_week2_eda.py`)** — Unit tests verifying EDA totals, Pareto shares, and correlation matrix consistency.
4. **Report (`build_week2_report.py`)** — Produces `Week2_Logistics_EDA_and_Visualization_Report.docx` with annotated code, chart interpretations, and logistics recommendations.

---

## How to Run It Yourself

```bash
git clone https://github.com/Vinoth-46/Intern.git
cd Intern
pip install -r requirements.txt

# Week 1
python Week_1/ingest_preview.py
python Week_1/cleaning_pipeline.py
python -m unittest discover -s Week_1 -p "test_*.py" -v
python Week_1/generate_charts.py
python Week_1/build_report.py

# Week 2
python Week_2/week2_eda.py
python Week_2/week2_visualizations.py
python -m unittest discover -s Week_2 -p "test_*.py" -v
python Week_2/build_week2_report.py
```
