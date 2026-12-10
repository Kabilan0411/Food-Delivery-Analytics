# Food Delivery Analytics & Delivery Time Prediction

## Project Overview

An end-to-end Data Science and Machine Learning project designed to analyze food delivery operations, identify factors associated with delivery delays, and predict delivery time using regression models.

## Project Objectives

- Analyze food delivery patterns and peak ordering hours.
- Identify factors associated with delivery delays.
- Analyze traffic, weather, distance, vehicle conditions, and festival demand.
- Develop and compare Machine Learning regression models.
- Predict food delivery time for unseen orders.

## Dataset

- Training records: 45,593
- Test records: 11,399
- Selected input features: 16
- Target variable: Delivery Time (Minutes)

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Jupyter Notebook
- VS Code
- Joblib

## Project Workflow

1. Data Collection
2. Data Understanding
3. Data Cleaning
4. Feature Engineering
5. Exploratory Data Analysis
6. Outlier Detection and Treatment
7. Feature Selection
8. Data Preprocessing
9. Machine Learning Model Development
10. Model Evaluation and Comparison
11. Hyperparameter Tuning
12. Final Prediction and Model Saving

## Machine Learning Models

- Linear Regression
- Random Forest Regression
- Gradient Boosting Regression

## Key Business Insights

- Average delivery time was 26.29 minutes.
- Peak ordering hour was 9 PM, with 4,686 orders.
- Average delivery time during traffic jams was 31.18 minutes, compared with 21.27 minutes during low traffic.
- Festival orders had an average delivery time of 45.52 minutes, compared with 25.98 minutes on non-festival days.
- Orders involving multiple deliveries showed higher average delivery times.
- Unrealistic delivery distances and invalid ratings were handled during model preparation.

## Model Evaluation

Models were evaluated using:

- Mean Absolute Error (MAE)
- Mean Squared Error (MSE)
- Root Mean Squared Error (RMSE)
- R² Score

The final model was selected based on validation MAE. Hyperparameter tuning was performed using RandomizedSearchCV with 3-fold cross-validation.

Final evaluation results are available in `reports/final_model_performance.csv`.

## Business Applications

- Estimated delivery time prediction
- Delivery resource planning
- Peak-hour demand analysis
- Delivery delay analysis
- Operational decision support

## How to Run

Install the required dependencies:

`pip install -r requirements.txt`

Open and execute the Jupyter Notebook:

`notebooks/01_data_exploration.ipynb`

The dataset must be placed inside the data directory before execution.

## Project Limitations

- Calculated distance represents straight-line distance rather than actual road distance.
- Some geographical coordinates contain unrealistic values.
- Validation performance does not represent an independent test score.
- Predictions depend on the availability of input features at prediction time.

## Future Improvements

- Real-time traffic integration
- Road distance calculation
- Additional model optimization
- Time-based model validation

## Author

M Kabilan

Computer Science and Engineering Graduate | Aspiring Data Scientist