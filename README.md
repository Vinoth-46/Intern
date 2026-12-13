# Logistics Data Engineering & Analytics Internship

A beginner-friendly, multi-week Python project analyzing real U.S. border freight and crossing data from the **U.S. Department of Transportation — Bureau of Transportation Statistics (BTS)** (`5,000` records across `110` ports and `14` U.S. border states, Jan–Oct 2026).

---

## Week 1: Data Collection & Cleaning Strategies

1. **Collect & Preview (`ingest_preview.py`)** — Downloads 5,000 real border-crossing records from `data.bts.gov`, checks expected columns, and exports a quality summary (`raw_profile.json`).
2. **Clean & Validate (`cleaning_pipeline.py`)** — Standardizes `1,167` truncated port codes to 4 digits, fills `18` missing state/GPS rows (`3315` → Montana), imputes `1` missing count at Eagle Pass (`45`) with a lineage flag, and flags `627` high-volume outliers (`is_outlier`) instead of deleting major hubs.
3. **Verify (`test_cleaning_pipeline.py`)** — Unit tests for deduplication, nulls, and formatting.
4. **Report (`generate_charts.py`, `build_report.py`)** — Produces `Week1_Logistics_Data_Collection_and_Cleaning_Report.docx` with concrete before/after examples and IQR fence tables.

---

## Week 2: Exploratory Data Analysis & Visualization

1. **Statistical EDA (`week2_eda.py`)** — Computes skewness (`5.50` for Trucks), Pareto hub concentration (`13` of `101` ports handle `80%` of U.S. truck volume; Laredo alone handles `24.07%`), monthly seasonality (`+39.4%` surge from Jan to Mar), and modal correlations (`Trucks` vs. `Trains` `r = 0.605`).
2. **Visualizations (`week2_visualizations.py`)** — Generates 6 Matplotlib & Seaborn charts in `charts_week2/` (Histogram/KDE, Boxplot + Stripplot, Pareto Chart, Seasonal Line Plot, Correlation Heatmap, and Log-Log Scatter Plot).
3. **Verify (`test_week2_eda.py`)** — Unit tests verifying EDA totals, Pareto shares, and correlation matrix consistency.
4. **Report (`build_week2_report.py`)** — Produces `Week2_Logistics_EDA_and_Visualization_Report.docx` with annotated code, chart interpretations, and logistics recommendations.

---

## Key Files

| File | Description |
| :--- | :--- |
| `Week1_Logistics_Data_Collection_and_Cleaning_Report.docx` | Week 1 Word report (methodology, code, concrete examples, IQR outlier handling) |
| `Week2_Logistics_EDA_and_Visualization_Report.docx` | Week 2 Word report (Pandas EDA, 6 Seaborn/Matplotlib charts, recommendations) |
| `bts_border_crossing_raw.csv` & `bts_border_crossing_cleaned.csv` | Raw and cleaned datasets (`5,000` rows) |
| `charts/` & `charts_week2/` | Generated PNG visualizations for Week 1 and Week 2 |

---

## How to Run It Yourself

```bash
git clone https://github.com/Vinoth-46/Intern.git
cd Intern
pip install -r requirements.txt

# Week 1
python ingest_preview.py
python cleaning_pipeline.py
python -m unittest test_cleaning_pipeline.py -v
python generate_charts.py
python build_report.py

# Week 2
python week2_eda.py
python week2_visualizations.py
python -m unittest test_week2_eda.py -v
python build_week2_report.py
```
