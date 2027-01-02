# Logistics Data Engineering & Analytics Internship

A complete, 6-week Python data science portfolio analyzing, forecasting, optimizing, and simulating real U.S. border freight and crossing networks from the **U.S. Department of Transportation — Bureau of Transportation Statistics (BTS)**.

---

## Repository Structure

```text
Intern/
├── README.md
├── requirements.txt
├── data/
│   ├── bts_border_crossing_raw.csv
│   ├── bts_border_crossing_cleaned.csv
│   └── bts_freight_history_2019_2026.csv
├── Week_1/   # Data Collection & Cleaning Strategies
├── Week_2/   # Exploratory Data Analysis & Visualization
├── Week_3/   # Predictive Modeling for Demand Forecasting
├── Week_4/   # Supply Chain Network Optimization (MILP)
├── Week_5/   # Monte Carlo Simulation & Scenario Analysis
└── Week_6/   # Integrated Capstone Project (End-to-End Pipeline)
```

---

## Weekly Modules

- **Week 1 (`Week_1/`):** Data collection (`data.bts.gov`), schema validation, modular cleaning (`LogisticsDataCleaner`), unit tests, and `.docx` report with concrete record examples and IQR fences.
- **Week 2 (`Week_2/`):** Pandas EDA (skewness `5.50`, Pareto concentration `13/101` ports = `80%` truck volume, `+39.4%` Jan–Mar surge, `r = 0.605` Trucks–Trains), 6 Seaborn/Matplotlib charts, and `.docx` report.
- **Week 3 (`Week_3/`):** Multi-year (`2019–2026`) freight demand forecasting with leakage-free lag/rolling features, Residual `HistGradientBoostingRegressor` (`MAE = 482.74`, `RMSE = 1,757.48`, `WAPE = 5.75%`, `R² = 0.9960`), port-tier/mode breakdown, and `.docx` report.
- **Week 4 (`Week_4/`):** Two-echelon Supply Chain Network Optimization using `scipy.optimize.milp` (HiGHS) across `5` border ports, `5` candidate RDCs, and `8` metro markets (`12,000` loads/mo).
- **Week 5 (`Week_5/`):** 500-replication × 365-day Monte Carlo simulation of stochastic Dallas RDC inventory replenishment and border customs lead-time volatility.
- **Week 6 (`Week_6/`):** Integrated 4-stage Capstone pipeline (`week6_integrated_pipeline.py`) linking Cleaning → EDA → P50/P90 Quantile Forecasting (`91.5%` empirical coverage) → Forecast-Driven MILP Routing (`Week6_Integrated_Logistics_Efficiency_Report.docx`).

---

## How to Run Week 6 Capstone

```bash
git clone https://github.com/Vinoth-46/Intern.git
cd Intern
pip install -r requirements.txt

python Week_6/week6_integrated_pipeline.py
python Week_6/week6_visualizations.py
python -m unittest discover -s Week_6 -p "test_*.py" -v
python Week_6/build_week6_report.py
```
