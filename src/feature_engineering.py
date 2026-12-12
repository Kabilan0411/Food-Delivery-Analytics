import pandas as pd
import numpy as np


FEATURES = [
    "Delivery_person_Age",
    "Delivery_person_Ratings",
    "Distance_km",
    "Weatherconditions",
    "Road_traffic_density",
    "Vehicle_condition",
    "Type_of_order",
    "Type_of_vehicle",
    "multiple_deliveries",
    "Festival",
    "City",
    "Order_Hour",
    "Order_Day",
    "Order_Month",
    "Day_of_Week",
    "Is_Weekend"
]


CATEGORICAL_FEATURES = [
    "Weatherconditions",
    "Road_traffic_density",
    "Type_of_order",
    "Type_of_vehicle",
    "Festival",
    "City",
    "Day_of_Week"
]


# Calculate geographical distance
def haversine(lat1, lon1, lat2, lon2):

    R = 6371

    lat1, lon1, lat2, lon2 = map(
        np.radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )

    a = np.clip(a, 0, 1)

    return 2 * R * np.arcsin(np.sqrt(a))


# Clean model input features
def clean_model_features(data):

    data = data.copy()

    data.loc[
        ~data["Delivery_person_Ratings"].between(0, 5),
        "Delivery_person_Ratings"
    ] = np.nan

    data.loc[
        ~data["Distance_km"].between(0, 100),
        "Distance_km"
    ] = np.nan

    for col in CATEGORICAL_FEATURES:

        data[col] = data[col].astype("object")

        data[col] = data[col].apply(
            lambda x: x.strip()
            if isinstance(x, str) else x
        )

        data[col] = data[col].replace(
            ["NaN", "nan", "conditions NaN", ""],
            np.nan
        )

    return data


# Prepare raw data for prediction
def prepare_features(data):

    data = data.copy()

    numeric_columns = [
        "Delivery_person_Age",
        "Delivery_person_Ratings",
        "Vehicle_condition",
        "multiple_deliveries"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data["Order_Date"] = pd.to_datetime(
        data["Order_Date"],
        dayfirst=True,
        errors="coerce"
    )

    data["Order_Day"] = data["Order_Date"].dt.day

    data["Order_Month"] = data["Order_Date"].dt.month

    data["Day_of_Week"] = data["Order_Date"].dt.day_name()

    data["Is_Weekend"] = (
        data["Order_Date"].dt.dayofweek >= 5
    ).astype(int)

    data["Order_Hour"] = pd.to_datetime(
        data["Time_Orderd"].astype("string").str.strip(),
        format="%H:%M:%S",
        errors="coerce"
    ).dt.hour

    data["Distance_km"] = haversine(
        data["Restaurant_latitude"],
        data["Restaurant_longitude"],
        data["Delivery_location_latitude"],
        data["Delivery_location_longitude"]
    ).round(2)

    data = data[FEATURES].copy()

    return clean_model_features(data)