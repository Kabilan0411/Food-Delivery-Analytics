"""Cached data and model loading helpers using pathlib and existing feature logic."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional, Tuple
import joblib
import numpy as np
import pandas as pd
import streamlit as st

from src.feature_engineering import haversine, prepare_features
from src.model_bridge import probe_python312_bridge

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"

TRAIN_PATH = DATA_DIR / "train.csv"
TEST_PATH = DATA_DIR / "test.csv"
MODEL_PATH = MODELS_DIR / "delivery_time_model.pkl"
MODEL_COMPARISON_PATH = REPORTS_DIR / "model_comparison.csv"
FINAL_PERFORMANCE_PATH = REPORTS_DIR / "final_model_performance.csv"
PREDICTIONS_PATH = REPORTS_DIR / "delivery_predictions.csv"

WEATHER_DISPLAY_MAP = {
    "conditions Sunny": "Sunny",
    "conditions Cloudy": "Cloudy",
    "conditions Fog": "Fog",
    "conditions Windy": "Windy",
    "conditions Stormy": "Stormy",
    "conditions Sandstorms": "Sandstorms",
}

VEHICLE_DISPLAY_MAP = {
    "motorcycle": "Motorcycle",
    "scooter": "Scooter",
    "electric_scooter": "Electric Scooter",
    "bicycle": "Bicycle",
}

CITY_DISPLAY_MAP = {
    "Metropolitian": "Metropolitan",
    "Urban": "Urban",
    "Semi-Urban": "Semi-Urban",
}

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTH_NAMES = {2: "February", 3: "March", 4: "April"}


def format_hour_12h(hour: Optional[float]) -> str:
    """Format an integer hour (0-23) into a readable 12-hour label such as '9 PM'."""
    if hour is None or pd.isna(hour):
        return "N/A"
    h = int(hour) % 24
    suffix = "AM" if h < 12 else "PM"
    display_h = 12 if h % 12 == 0 else h % 12
    return f"{display_h} {suffix}"


@st.cache_data(show_spinner=False)
def load_training_data() -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """Load training data, apply feature engineering, and preserve raw fields for analytics."""
    if not TRAIN_PATH.exists():
        return None, (
            f"Training dataset not found at `{TRAIN_PATH}`. "
            "Place `train.csv` inside the `data/` directory and reload the dashboard."
        )

    raw = pd.read_csv(TRAIN_PATH)
    df = prepare_features(raw)

    # Preserve non-personal raw identifiers and target variable
    df["ID"] = raw["ID"].astype("string").str.strip()
    df["Time_taken(min)"] = pd.to_numeric(
        raw["Time_taken(min)"].astype("string").str.replace("(min)", "", regex=False).str.strip(),
        errors="coerce",
    )
    df["Order_Date_dt"] = pd.to_datetime(raw["Order_Date"], dayfirst=True, errors="coerce")
    df["Raw_Distance_km"] = haversine(
        raw["Restaurant_latitude"],
        raw["Restaurant_longitude"],
        raw["Delivery_location_latitude"],
        raw["Delivery_location_longitude"],
    ).round(2)
    df["Is_Valid_Distance"] = df["Distance_km"].notna()

    # Friendly display labels derived strictly from actual dataset categories
    df["Weather_Label"] = df["Weatherconditions"].map(WEATHER_DISPLAY_MAP).fillna("Unknown")
    df["Vehicle_Label"] = df["Type_of_vehicle"].map(VEHICLE_DISPLAY_MAP).fillna("Unknown")
    df["City_Label"] = df["City"].map(CITY_DISPLAY_MAP).fillna("Unknown")
    df["Order_Category"] = df["Type_of_order"].fillna("Unknown")
    df["Traffic_Label"] = df["Road_traffic_density"].fillna("Unknown")
    df["Festival_Label"] = df["Festival"].fillna("Unknown")
    df["Day_Type"] = np.where(df["Is_Weekend"] == 1, "Weekend", "Weekday")
    df["Order_Month_Name"] = df["Order_Month"].map(MONTH_NAMES).fillna("Other")

    df["Time_of_Day"] = pd.cut(
        df["Order_Hour"],
        bins=[-1, 5, 11, 16, 20, 23],
        labels=["Late Night", "Morning", "Afternoon", "Evening", "Night"],
    )

    df["Distance_Category"] = pd.cut(
        df["Distance_km"],
        bins=[0, 5, 10, 15, np.inf],
        labels=["Short (0-5 km)", "Medium (5-10 km)", "Long (10-15 km)", "Very Long (15+ km)"],
        include_lowest=True,
    )

    df["Age_Group"] = pd.cut(
        df["Delivery_person_Age"],
        bins=[14, 24, 29, 34, 39, 60],
        labels=["15-24", "25-29", "30-34", "35-39", "40+"],
    )

    return df, None


@st.cache_data(show_spinner=False)
def load_model_comparison() -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """Load model comparison evaluation report."""
    if not MODEL_COMPARISON_PATH.exists():
        return None, f"Model comparison report not found at `{MODEL_COMPARISON_PATH}`."
    df = pd.read_csv(MODEL_COMPARISON_PATH)
    return df, None


@st.cache_data(show_spinner=False)
def load_final_performance() -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """Load final selected model performance report."""
    if not FINAL_PERFORMANCE_PATH.exists():
        return None, f"Final performance report not found at `{FINAL_PERFORMANCE_PATH}`."
    df = pd.read_csv(FINAL_PERFORMANCE_PATH)
    return df, None


@st.cache_data(show_spinner=False)
def load_predictions_report() -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """Load generated test predictions report and align non-PII test input context if available."""
    if not PREDICTIONS_PATH.exists():
        return None, (
            f"Prediction report not found at `{PREDICTIONS_PATH}`. "
            "Ensure `delivery_predictions.csv` is placed inside `reports/`."
        )

    preds = pd.read_csv(PREDICTIONS_PATH)
    preds["ID"] = preds["ID"].astype("string").str.strip()
    preds["Predicted_Delivery_Time"] = pd.to_numeric(preds["Predicted_Delivery_Time"], errors="coerce")

    if TEST_PATH.exists():
        test_raw = pd.read_csv(TEST_PATH)
        test_feat = prepare_features(test_raw)
        test_feat["ID"] = test_raw["ID"].astype("string").str.strip()
        test_feat["City_Label"] = test_feat["City"].map(CITY_DISPLAY_MAP).fillna("Unknown")
        test_feat["Traffic_Label"] = test_feat["Road_traffic_density"].fillna("Unknown")
        test_feat["Weather_Label"] = test_feat["Weatherconditions"].map(WEATHER_DISPLAY_MAP).fillna("Unknown")
        test_feat["Order_Category"] = test_feat["Type_of_order"].fillna("Unknown")
        test_feat["Vehicle_Label"] = test_feat["Type_of_vehicle"].map(VEHICLE_DISPLAY_MAP).fillna("Unknown")
        test_feat["Festival_Label"] = test_feat["Festival"].fillna("Unknown")

        # Keep only non-identifying operational context columns for filtering
        context_cols = [
            "ID",
            "City_Label",
            "Order_Category",
            "Traffic_Label",
            "Weather_Label",
            "Vehicle_Label",
            "Festival_Label",
            "Distance_km",
            "multiple_deliveries",
            "Order_Hour",
        ]
        preds = preds.merge(test_feat[context_cols], on="ID", how="left")

    return preds, None


@st.cache_resource(show_spinner=False)
def load_trained_model() -> Tuple[Optional[Any], Optional[str]]:
    """Load the persisted Scikit-learn Pipeline without retraining."""
    if not MODEL_PATH.exists():
        return None, (
            f"Trained model file not found at `{MODEL_PATH}`. "
            "Place `delivery_time_model.pkl` inside `models/` before running live predictions."
        )
    try:
        model = joblib.load(MODEL_PATH)
        return model, None
    except ValueError as exc:
        if "unsupported pickle protocol" in str(exc).lower():
            bridged = probe_python312_bridge()
            if bridged is not None:
                return bridged, None
            return None, (
                f"Cannot unpickle `{MODEL_PATH}` in the current Python runtime ({exc}). "
                "The saved pipeline requires Python 3.8+ with scikit-learn 1.9.1 "
                "(run the dashboard with: `py -3.12 -m streamlit run app.py`)."
            )
        return None, f"Failed to load model pipeline from `{MODEL_PATH}`: {exc}"
    except Exception as exc:
        return None, f"Failed to load model pipeline from `{MODEL_PATH}`: {exc}"
