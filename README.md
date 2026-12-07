# Logistics Data Collection & Cleaning (Week 1)

A beginner-friendly, end-to-end Python project that collects real U.S. border freight and crossing data, finds hidden data quality issues, cleans them automatically, and generates a full Word report with charts.

---

## What This Project Does

Raw logistics data from government portals and supply chain systems often contains missing locations, truncated IDs, duplicate entries, and extreme outliers. This project walks through four simple stages:

1. **Collect & Preview (`ingest_preview.py`)** — Downloads 5,000 real border-crossing records from the U.S. Department of Transportation (BTS) public API, checks that all expected columns exist, and saves a health-check summary.
2. **Clean & Validate (`cleaning_pipeline.py`)** — Fixes formatting issues, fills in missing state/GPS coordinates, imputes missing counts without losing track of which rows were estimated, and flags extreme mega-port volumes instead of deleting them.
3. **Verify (`test_cleaning_pipeline.py`)** — Runs automated unit tests to make sure duplicates, missing values, and formatting rules behave as expected.
4. **Visualize & Report (`generate_charts.py`, `build_report.py`)** — Creates clear before-and-after charts and compiles everything into a self-contained Word document (`Week1_Logistics_Data_Collection_and_Cleaning_Report.docx`).

---

## Key Results (5,000 Real Records)

| Check | Before Cleaning | After Cleaning |
| :--- | :--- | :--- |
| **Missing Values** | 73 missing cells (18 states, 18 coordinates, 1 count) | **0 missing values** |
| **Port Code Format** | 1,167 port codes missing leading zeros (e.g., `715`) | **0 truncated** (all standardized to 4 digits, e.g., `0715`) |
| **Date Format** | Raw ISO text strings | Parsed dates + `year`, `month`, `quarter` columns |
| **Traffic Type** | Mixed freight & passenger counts | Labeled as `Freight` (`1,259` rows) or `Passenger` (`3,741` rows) |
| **Extreme Volumes** | Unmarked | `627` high-volume records flagged (`is_outlier = True`) and preserved |

---

## Files in This Repository

| File | What It Is |
| :--- | :--- |
| `Week1_Logistics_Data_Collection_and_Cleaning_Report.docx` | Full Word report with methodology, annotated code, charts, and findings |
| `ingest_preview.py` | Script to download/load the dataset and print a quality summary |
| `cleaning_pipeline.py` | Reusable `LogisticsDataCleaner` class that cleans and audits the data |
| `test_cleaning_pipeline.py` | Automated unit tests for edge cases (duplicates, nulls, formatting) |
| `generate_charts.py` | Script that builds the 3 summary charts in `charts/` |
| `build_report.py` | Script that generates the `.docx` report |
| `bts_border_crossing_raw.csv` | Original raw dataset (5,000 rows from `data.bts.gov`) |
| `bts_border_crossing_cleaned.csv` | Final cleaned, analysis-ready dataset (5,000 rows, 15 columns) |
| `raw_profile.json` & `cleaning_audit.json` | Machine-readable before/after quality audit logs |
| `charts/` | Folder containing the generated PNG charts |

---

## How to Run It Yourself

1. **Clone the repository**
   ```bash
   git clone https://github.com/Vinoth-46/Intern.git
   cd Intern
   ```

2. **Install the required Python packages**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the pipeline step by step**
   ```bash
   python ingest_preview.py
   python cleaning_pipeline.py
   python -m unittest test_cleaning_pipeline.py -v
   python generate_charts.py
   python build_report.py
   ```

---

## Dataset Source

- **U.S. Department of Transportation — Bureau of Transportation Statistics (BTS):** *Border Crossing Entry Data* (`https://data.bts.gov/resource/keg4-3bc2.csv`)
