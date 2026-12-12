# FOOD INTEL — Food Delivery Analytics & Delivery Time Prediction

**Tagline:** Delivery Intelligence & Predictive Analytics

## Project Overview

An end-to-end Data Science, Machine Learning, and Business Intelligence platform designed to analyze food delivery operations, diagnose delay drivers, benchmark regression models, and deliver live delivery time predictions through a Luxury Ocean Streamlit interface.

## Dashboard Modules

1. **Overview:** Executive KPI cards (Total Orders, Average Delivery Time, Peak Ordering Hour, Total Predicted Orders, Average Rating, Average Valid Distance), hourly order trends, delivery time distribution, food category breakdown, traffic/festival impact, and data-verified insights.
2. **Order Analytics:** Interactive date range, city tier, order category, and festival filters driving category, hourly, daily, monthly, weekday vs weekend, festival, and city-wise visualizations.
3. **Delivery Analytics:** Traffic density, weather, straight-line Haversine distance, vehicle type, vehicle condition, batched deliveries, festival impact, distribution, and numerical feature correlation heatmap.
4. **Delivery Person Analytics:** Courier age and rating distributions, age-group speed comparison, rating bands, vehicle fleet cross-analysis, and multiple-delivery efficiency insights.
5. **Model Performance:** Validation comparison across Linear Regression, Random Forest Regression, and Gradient Boosting Regression (`MAE`, `MSE`, `RMSE`, `R²`), 3-fold `RandomizedSearchCV` tuning results, and Random Forest feature importance extracted from the persisted pipeline.
6. **Delivery Time Prediction:** Live prediction form connected directly to `models/delivery_time_model.pkl` with direct-km or geographical coordinate (Haversine) distance input, automatic temporal feature extraction, validation, and reset controls.
7. **Prediction Reports:** Interactive search, filtering, distribution charts, and CSV download for all 11,399 test-set predictions in `reports/delivery_predictions.csv`.
8. **About Project:** Architecture, dataset documentation, workflow, limitations, future roadmap, and developer portfolio.

## Dataset Summary

- Training records (`data/train.csv`): 45,593 (Feb 11, 2022 – Apr 6, 2022)
- Test records (`data/test.csv`): 11,399
- Selected model features: 16 (9 numerical, 7 categorical)
- Target variable: `Time_taken(min)` (mean: 26.29 minutes)

## Model Evaluation Summary (Validation Split)

| Model | MAE (min) | MSE | RMSE (min) | R² Score |
| :--- | ---: | ---: | ---: | ---: |
| **Random Forest (Selected)** | **3.1816** | **15.8785** | **3.9848** | **0.8189** |
| Gradient Boosting | 3.2709 | 16.8086 | 4.0998 | 0.8083 |
| Linear Regression | 4.7919 | 36.3418 | 6.0284 | 0.5855 |

> Note: Validation metrics evaluate held-out rows from `train.csv` and do not represent an independent test-set evaluation because `test.csv` has no ground-truth target labels.

## Local Setup & Running the Dashboard

Because `data/`, `models/`, and `reports/` are excluded in `.gitignore`, ensure the following local files are present in your workspace before launching:

- `data/train.csv`
- `data/test.csv`
- `models/delivery_time_model.pkl`
- `reports/model_comparison.csv`
- `reports/final_model_performance.csv`
- `reports/delivery_predictions.csv`

If you need to regenerate the model or reports, open and run `notebook/01_data_exploration.ipynb`.

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Launch Streamlit Dashboard

```bash
streamlit run app.py
```

*(On Windows with multiple Python versions, run with Python 3.12 matching the saved model environment: `py -3.12 -m streamlit run app.py`.)*

## Project Structure

```text
Food Analysis/
├── .streamlit/
│   └── config.toml
├── data/
│   ├── Sample_Submission.csv
│   ├── test.csv
│   └── train.csv
├── models/
│   └── delivery_time_model.pkl
├── notebook/
│   └── 01_data_exploration.ipynb
├── reports/
│   ├── delivery_predictions.csv
│   ├── final_model_performance.csv
│   └── model_comparison.csv
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── feature_engineering.py
│   ├── theme.py
│   ├── ui_components.py
│   └── pages/
│       ├── about_project.py
│       ├── delivery_analytics.py
│       ├── delivery_person_analytics.py
│       ├── model_performance.py
│       ├── order_analytics.py
│       ├── overview.py
│       ├── prediction.py
│       └── prediction_reports.py
├── app.py
├── requirements.txt
└── README.md
```

## Developer

**M Kabilan**
GitHub: https://github.com/Kabilan0411/Food-Delivery-Analytics
