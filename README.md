# FOOD INTEL — Food Delivery Analytics & Delivery Time Prediction

**Delivery Intelligence | Predictive Analytics | Machine Learning | Business Intelligence**

## Live Demo

[Launch FOOD INTEL Application](https://food-delivery-analytics-ph4kxhdrz8gnxsltggtewd.streamlit.app/)

[GitHub Repository](https://github.com/Kabilan0411/Food-Delivery-Analytics)

## Project Overview

FOOD INTEL is an end-to-end Data Science and Machine Learning platform designed to analyze food delivery operations, identify factors associated with delivery delays, evaluate predictive models, and estimate delivery times.

The platform combines exploratory data analysis, feature engineering, regression modelling, interactive visualizations, and business intelligence through a premium Luxury Ocean-themed Streamlit dashboard.

## Business Objectives

- Identify key factors influencing food delivery times.
- Analyze customer ordering patterns and peak demand periods.
- Evaluate the impact of traffic, weather, distance, and festivals on delivery performance.
- Analyze delivery personnel and vehicle performance.
- Predict estimated delivery times using machine learning.
- Support data-driven operational planning and delivery efficiency.

## Dataset Overview

| Attribute | Details |
|---|---|
| Domain | Food Delivery & Logistics |
| Training Records | 45,593 |
| Test Records | 11,399 |
| Total Records | 56,992 |
| Training Data Period | February 11 – April 6, 2022 |
| Selected Features | 16 |
| Numerical Features | 9 |
| Categorical Features | 7 |
| Target Variable | Time_taken(min) |
| Average Delivery Time | 26.29 minutes |

## Key Features

### 1. Data Cleaning & Preprocessing

- Data validation and preprocessing.
- Numerical and categorical feature transformation.
- Temporal feature extraction.
- Haversine distance calculation using geographical coordinates.
- Feature preparation for machine learning models.

### 2. Exploratory Data Analysis

- Hourly, daily, and monthly order trends.
- Peak ordering hour identification.
- Food category and city-wise analysis.
- Weekday versus weekend order comparison.
- Festival and traffic impact analysis.
- Delivery time distribution and feature correlation analysis.

### 3. Delivery Performance Analytics

- Traffic density analysis.
- Weather condition analysis.
- Distance-based delivery performance.
- Vehicle type and vehicle condition analysis.
- Multiple-delivery efficiency assessment.
- Identification of factors associated with delivery delays.

### 4. Delivery Personnel Analytics

- Delivery personnel age and rating distribution.
- Age-group delivery performance comparison.
- Rating-based performance analysis.
- Vehicle fleet performance comparison.
- Multiple-order delivery efficiency analysis.

### 5. Machine Learning & Predictive Analytics

Implemented and evaluated three regression models for delivery time prediction:

- Linear Regression
- Random Forest Regression
- Gradient Boosting Regression

Applied hyperparameter tuning using RandomizedSearchCV with 3-fold cross-validation to optimize model performance.

Random Forest Regression was selected as the final model based on its superior validation performance.

## Model Evaluation

| Model | MAE (min) | MSE | RMSE (min) | R² Score |
|---|---:|---:|---:|---:|
| **Random Forest (Selected)** | **3.1816** | **15.8785** | **3.9848** | **0.8189** |
| Gradient Boosting | 3.2709 | 16.8086 | 4.0998 | 0.8083 |
| Linear Regression | 4.7919 | 36.3418 | 6.0284 | 0.5855 |

### Key Model Achievements

- Achieved an R² score of 0.8189 on the validation dataset.
- Achieved a Mean Absolute Error of approximately 3.18 minutes.
- Achieved a Root Mean Squared Error of approximately 3.98 minutes.
- Generated delivery time predictions for 11,399 unlabeled test records.
- Analyzed Random Forest feature importance to identify influential prediction factors.

**Evaluation Note:** These metrics were calculated using held-out validation records from the training dataset. The independent test dataset does not contain ground-truth delivery times.

## Interactive Dashboard

The platform features an eight-page Streamlit dashboard with a premium Luxury Ocean interface.

| Module | Functionality |
|---|---|
| Overview | Executive KPIs and operational insights |
| Order Analytics | Order trends, categories, demand patterns and filters |
| Delivery Analytics | Traffic, weather, distance and delivery performance |
| Delivery Person Analytics | Courier ratings, age groups and vehicle efficiency |
| Model Performance | Regression model comparison and feature importance |
| Delivery Time Prediction | Interactive machine learning prediction form |
| Prediction Reports | Searchable predictions, visualizations and CSV exports |
| About Project | Architecture, methodology, limitations and developer details |

## Live Delivery Time Prediction

The application integrates a persisted Random Forest model to generate delivery time estimates based on user-provided inputs.

Prediction features include:

- Delivery distance
- Traffic density
- Weather conditions
- Vehicle type and condition
- Delivery personnel age and rating
- Order category
- Festival conditions
- Multiple deliveries
- Temporal features

Users can enter distance directly in kilometres or provide geographical coordinates for automatic Haversine distance calculation.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Algorithms | Linear Regression, Random Forest, Gradient Boosting |
| Hyperparameter Tuning | RandomizedSearchCV |
| Feature Engineering | Haversine Distance, Temporal Features |
| Model Evaluation | MAE, MSE, RMSE, R² |
| Interactive Dashboard | Streamlit |
| Development Environment | VS Code, Jupyter Notebook |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud |

## Project Workflow

1. Data Collection
2. Data Cleaning & Validation
3. Exploratory Data Analysis
4. Feature Engineering
5. Model Training
6. Hyperparameter Tuning
7. Model Evaluation & Selection
8. Delivery Time Prediction
9. Prediction Report Generation
10. Interactive Dashboard Deployment

## Project Structure

| File / Directory | Description |
|---|---|
| app.py | Main Streamlit application |
| data/ | Training and test datasets |
| models/ | Persisted machine learning model |
| notebook/ | Data exploration and model development |
| reports/ | Model evaluation and prediction reports |
| src/ | Data processing and feature engineering |
| src/pages/ | Individual dashboard modules |
| .streamlit/ | Streamlit configuration |
| requirements.txt | Project dependencies |
| README.md | Project documentation |

## Getting Started

### Clone the Repository

`git clone https://github.com/Kabilan0411/Food-Delivery-Analytics.git`

`cd Food-Delivery-Analytics`

### Install Dependencies

`pip install -r requirements.txt`

### Required Local Files

The following files must be available locally because the data, models, and reports directories are excluded through .gitignore:

- data/train.csv
- data/test.csv
- models/delivery_time_model.pkl
- reports/model_comparison.csv
- reports/final_model_performance.csv
- reports/delivery_predictions.csv

Run notebook/01_data_exploration.ipynb to regenerate the required model and reports using the appropriate datasets.

### Launch the Application

`streamlit run app.py`

For Windows users running Python 3.12:

`py -3.12 -m streamlit run app.py`

Alternatively, access the deployed application directly:

[Open FOOD INTEL Live Dashboard](https://food-delivery-analytics-ph4kxhdrz8gnxsltggtewd.streamlit.app/)

## Real-World Applications

| Stakeholder | Application |
|---|---|
| Food Delivery Platforms | Delivery time estimation and operational analytics |
| Restaurants | Order demand and preparation planning |
| Logistics Companies | Delivery performance assessment |
| Operations Managers | Delay analysis and resource planning |
| Business Analysts | Performance monitoring and strategic decision-making |
| Customers | Estimated delivery time information |

## Project Limitations

- The training dataset covers a limited historical period.
- Haversine distance represents straight-line distance rather than actual road distance.
- Predictions depend on the accuracy and availability of input features.
- Independent test-set accuracy cannot be measured without ground-truth delivery times.
- Live predictions do not incorporate real-time traffic or weather API data.

## Future Enhancements

- Real-time traffic and weather API integration.
- Road-network-based distance calculation.
- Advanced delivery route optimization.
- Automated model retraining.
- Model explainability using SHAP.
- Delivery demand forecasting.
- Expanded historical dataset integration.
- Production-level model monitoring.

## Developer

**M Kabilan**

Computer Science Engineering Graduate | Aspiring Data Scientist

**Areas of Interest:** Data Science, Machine Learning, Predictive Analytics, Business Intelligence and Artificial Intelligence.

**GitHub:** [Kabilan0411](https://github.com/Kabilan0411)

**Project Repository:** [Food Delivery Analytics](https://github.com/Kabilan0411/Food-Delivery-Analytics)

**Live Application:** [FOOD INTEL](https://food-delivery-analytics-ph4kxhdrz8gnxsltggtewd.streamlit.app/)

---

*Transforming food delivery data into actionable intelligence through Data Science and Machine Learning.*
