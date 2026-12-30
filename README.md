# Logistics Data Engineering & Analytics Internship

A cleanly organized, multi-week Python project analyzing, forecasting, optimizing, and simulating real U.S. border freight and crossing networks from the **U.S. Department of Transportation — Bureau of Transportation Statistics (BTS)**.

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
├── Week_2/
│   ├── week2_eda.py
│   ├── week2_visualizations.py
│   ├── test_week2_eda.py
│   ├── build_week2_report.py
│   ├── week2_eda_summary.json
│   ├── charts_week2/
│   └── Week2_Logistics_EDA_and_Visualization_Report.docx
├── Week_3/
│   ├── week3_forecasting.py
│   ├── week3_visualizations.py
│   ├── test_week3_forecasting.py
│   ├── build_week3_report.py
│   ├── week3_model_results.json
│   ├── week3_test_predictions.csv
│   ├── charts_week3/
│   └── Week3_Logistics_Demand_Forecasting_Report.docx
├── Week_4/
│   ├── week4_optimization.py
│   ├── week4_visualizations.py
│   ├── test_week4_optimization.py
│   ├── build_week4_report.py
│   ├── week4_optimization_results.json
│   ├── charts_week4/
│   └── Week4_Supply_Chain_Network_Optimization_Report.docx
└── Week_5/
    ├── week5_simulation.py
    ├── week5_visualizations.py
    ├── test_week5_simulation.py
    ├── build_week5_report.py
    ├── week5_simulation_summary.json
    ├── week5_simulation_replications.csv
    ├── charts_week5/
    └── Week5_Logistics_Simulation_and_Scenario_Analysis_Report.docx
```

---

## Weekly Modules

- **Week 1 (`Week_1/`):** Data collection (`data.bts.gov`), schema validation, modular cleaning (`LogisticsDataCleaner`), unit tests, and `.docx` report with concrete record examples and IQR fences.
- **Week 2 (`Week_2/`):** Pandas EDA (skewness `5.50`, Pareto concentration `13/101` ports = `80%` truck volume, `+39.4%` Jan–Mar surge, `r = 0.605` Trucks–Trains), 6 Seaborn/Matplotlib charts, and `.docx` report.
- **Week 3 (`Week_3/`):** Multi-year (`2019–2026`) freight demand forecasting with leakage-free lag/rolling features, Residual `HistGradientBoostingRegressor` (`MAE = 482.74`, `RMSE = 1,757.48`, `WAPE = 5.75%`, `R² = 0.9960`), port-tier/mode breakdown, and `.docx` report.
- **Week 4 (`Week_4/`):** Two-echelon Supply Chain Network Optimization using `scipy.optimize.milp` (HiGHS) across `5` border ports, `5` candidate RDCs, and `8` metro markets (`12,000` loads/mo). Compares Cost-Optimal Baseline (`$33.01M`, `3` RDCs), Laredo 40% Disruption (`+1.88%` cost), and Time-Weighted Service (`-16.1%` transit time with `4` RDCs).
- **Week 5 (`Week_5/`):** 500-replication × 365-day Monte Carlo simulation of stochastic Dallas RDC inventory replenishment and border customs lead-time volatility. Shows Dual-Port Diversification (`65%` Laredo / `35%` El Paso) achieves `97.95%` fill rate at `$6.79M/yr`, beating congested lean (`88.49%`, `$10.66M`) and brute-force safety stock (`96.11%`, `$9.74M`).

---

## How to Run It Yourself

```bash
git clone https://github.com/Vinoth-46/Intern.git
cd Intern
pip install -r requirements.txt

# Week 5
python Week_5/week5_simulation.py
python Week_5/week5_visualizations.py
python -m unittest discover -s Week_5 -p "test_*.py" -v
python Week_5/build_week5_report.py
```
