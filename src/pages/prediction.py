"""Delivery Time Prediction page wired directly to the saved Scikit-learn Pipeline."""

from __future__ import annotations

import datetime as dt
import html
from typing import Any
import pandas as pd
import streamlit as st

from src.data_loader import CITY_DISPLAY_MAP, VEHICLE_DISPLAY_MAP, WEATHER_DISPLAY_MAP, format_hour_12h
from src.feature_engineering import FEATURES, clean_model_features, haversine
from src.theme import COLORS
from src.ui_components import (
    card_container,
    compat_button,
    compat_dataframe,
    render_insight_card,
    render_notice_banner,
    render_page_header,
    render_section_header,
)

WEATHER_OPTIONS = list(WEATHER_DISPLAY_MAP.keys())
TRAFFIC_OPTIONS = ["Low", "Medium", "High", "Jam"]
ORDER_OPTIONS = ["Snack", "Meal", "Drinks", "Buffet"]
VEHICLE_OPTIONS = list(VEHICLE_DISPLAY_MAP.keys())
CITY_OPTIONS = list(CITY_DISPLAY_MAP.keys())
FESTIVAL_OPTIONS = ["No", "Yes"]

_DEFAULTS = {
    "pred_age": 28,
    "pred_rating": 4.6,
    "pred_dist_mode": "Direct Distance (km)",
    "pred_dist_km": 8.5,
    "pred_rest_lat": 12.913041,
    "pred_rest_lon": 77.683237,
    "pred_deliv_lat": 12.973041,
    "pred_deliv_lon": 77.723237,
    "pred_weather": "conditions Sunny",
    "pred_traffic": "Medium",
    "pred_veh_cond": 2,
    "pred_order_type": "Meal",
    "pred_vehicle_type": "motorcycle",
    "pred_multi": 1,
    "pred_festival": "No",
    "pred_city": "Metropolitian",
    "pred_date": dt.date(2022, 3, 25),
    "pred_time": dt.time(19, 30),
}


def _init_prediction_state() -> None:
    """Initialize prediction form defaults cleanly."""
    for key, val in _DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _reset_prediction_state() -> None:
    """Reset all prediction inputs and clear prior result."""
    for key, val in _DEFAULTS.items():
        st.session_state[key] = val
    st.session_state.pop("pred_last_result", None)


def render_prediction_page(model: Any | None, model_err: str | None) -> None:
    """Render the live delivery time prediction interface."""
    _init_prediction_state()

    render_page_header(
        eyebrow="Live ML Inference",
        title="Delivery Time Prediction",
        subtitle=(
            "Estimate food delivery duration using the persisted Random Forest Regression pipeline "
            "(models/delivery_time_model.pkl) with automated date-time feature extraction."
        ),
        icon_name="sparkles",
        badges=[
            ("16-Feature Pipeline", "sapphire"),
            ("No Duplicate Preprocessing", "teal"),
        ],
    )

    if model_err or model is None:
        st.error(model_err or "Trained model could not be loaded.")
        return

    with card_container():
        render_section_header(
            "Order & Delivery Parameters",
            "Configure courier profile, route distance, environmental conditions, and order timestamp",
            icon_name="sliders",
        )

        # Row 1: Courier & Vehicle Details
        c1, c2, c3, c4 = st.columns(4, gap="medium")
        with c1:
            age = st.number_input(
                "Delivery Person Age",
                min_value=15,
                max_value=50,
                step=1,
                key="pred_age",
                help="Observed training range: 15 to 50 years.",
            )
        with c2:
            rating = st.slider(
                "Delivery Person Rating",
                min_value=1.0,
                max_value=5.0,
                step=0.1,
                key="pred_rating",
                help="Valid courier rating between 1.0 and 5.0.",
            )
        with c3:
            vehicle_type = st.selectbox(
                "Vehicle Type",
                options=VEHICLE_OPTIONS,
                format_func=lambda v: VEHICLE_DISPLAY_MAP.get(v, v),
                key="pred_vehicle_type",
            )
        with c4:
            veh_cond_labels = {
                0: "0 - Basic / Poor",
                1: "1 - Fair",
                2: "2 - Good",
                3: "3 - Excellent",
            }
            vehicle_condition = st.selectbox(
                "Vehicle Condition",
                options=[0, 1, 2, 3],
                format_func=lambda v: veh_cond_labels.get(v, str(v)),
                key="pred_veh_cond",
            )

        # Row 2: Order, Traffic, Weather, City, Festival, Multiple Deliveries
        c5, c6, c7, c8 = st.columns(4, gap="medium")
        with c5:
            weather = st.selectbox(
                "Weather Conditions",
                options=WEATHER_OPTIONS,
                format_func=lambda v: WEATHER_DISPLAY_MAP.get(v, v),
                key="pred_weather",
            )
        with c6:
            traffic = st.selectbox(
                "Road Traffic Density",
                options=TRAFFIC_OPTIONS,
                key="pred_traffic",
            )
        with c7:
            order_type = st.selectbox(
                "Order Type",
                options=ORDER_OPTIONS,
                key="pred_order_type",
            )
        with c8:
            city = st.selectbox(
                "City Tier",
                options=CITY_OPTIONS,
                format_func=lambda v: CITY_DISPLAY_MAP.get(v, v),
                key="pred_city",
            )

        # Row 3: Multiple Deliveries, Festival, Order Date, Order Time
        c9, c10, c11, c12 = st.columns(4, gap="medium")
        with c9:
            multiple_deliveries = st.selectbox(
                "Multiple Deliveries",
                options=[0, 1, 2, 3],
                format_func=lambda v: f"{v} Additional" if v != 1 else "1 Additional",
                key="pred_multi",
            )
        with c10:
            festival = st.selectbox(
                "Festival Status",
                options=FESTIVAL_OPTIONS,
                key="pred_festival",
            )
        with c11:
            order_date = st.date_input("Order Date", key="pred_date")
        with c12:
            order_time = st.time_input("Order Time", key="pred_time")

        st.markdown("<hr style='margin:0.85rem 0;border-color:#E6F0F5;'>", unsafe_allow_html=True)

        # Distance Input Mode
        dist_mode = st.radio(
            "Distance Input Method",
            options=["Direct Distance (km)", "Geographical Coordinates"],
            horizontal=True,
            key="pred_dist_mode",
        )

        computed_distance = None
        if dist_mode == "Direct Distance (km)":
            d_col1, d_col2 = st.columns([1, 2])
            with d_col1:
                computed_distance = st.number_input(
                    "Straight-Line Distance (km)",
                    min_value=0.1,
                    max_value=100.0,
                    step=0.1,
                    format="%.2f",
                    key="pred_dist_km",
                    help="Observed valid training range: 1.47 km to 20.97 km (model accepts 0-100 km).",
                )
            with d_col2:
                st.caption(
                    "Note: The trained model expects straight-line Haversine distance in kilometers "
                    "(valid range: 0 to 100 km; training distribution spans 1.47 km to 20.97 km)."
                )
        else:
            g1, g2, g3, g4 = st.columns(4, gap="medium")
            with g1:
                r_lat = st.number_input("Restaurant Latitude", format="%.6f", min_value=-90.0, max_value=90.0, key="pred_rest_lat")
            with g2:
                r_lon = st.number_input("Restaurant Longitude", format="%.6f", min_value=-180.0, max_value=180.0, key="pred_rest_lon")
            with g3:
                d_lat = st.number_input("Delivery Latitude", format="%.6f", min_value=-90.0, max_value=90.0, key="pred_deliv_lat")
            with g4:
                d_lon = st.number_input("Delivery Longitude", format="%.6f", min_value=-180.0, max_value=180.0, key="pred_deliv_lon")
            computed_distance = float(round(haversine(r_lat, r_lon, d_lat, d_lon), 2))
            st.caption(f"Calculated straight-line Haversine distance: **{computed_distance:.2f} km**")

        # Action Buttons
        btn_col1, btn_col2, _ = st.columns([0.28, 0.22, 0.50], gap="small")
        with btn_col1:
            predict_clicked = compat_button(
                "Predict Delivery Time",
                type="primary",
                icon=":material/bolt:",
                use_container_width=True,
            )
        with btn_col2:
            compat_button(
                "Reset Form",
                type="secondary",
                icon=":material/restart_alt:",
                on_click=_reset_prediction_state,
                use_container_width=True,
            )

    # Validation & Prediction Execution
    if predict_clicked:
        validation_errors = []
        if computed_distance is None or computed_distance <= 0 or computed_distance > 100:
            validation_errors.append(
                f"Calculated distance ({computed_distance} km) must be between 0.01 and 100.00 km."
            )
        if not (15 <= age <= 50):
            validation_errors.append("Delivery person age must be between 15 and 50.")
        if not (1.0 <= rating <= 5.0):
            validation_errors.append("Delivery person rating must be between 1.0 and 5.0.")

        if validation_errors:
            for err in validation_errors:
                st.error(err)
        else:
            ts = pd.Timestamp(dt.datetime.combine(order_date, order_time))
            raw_input = pd.DataFrame(
                [
                    {
                        "Delivery_person_Age": float(age),
                        "Delivery_person_Ratings": float(rating),
                        "Distance_km": float(round(computed_distance, 2)),
                        "Weatherconditions": weather,
                        "Road_traffic_density": traffic,
                        "Vehicle_condition": int(vehicle_condition),
                        "Type_of_order": order_type,
                        "Type_of_vehicle": vehicle_type,
                        "multiple_deliveries": float(multiple_deliveries),
                        "Festival": festival,
                        "City": city,
                        "Order_Hour": int(ts.hour),
                        "Order_Day": int(ts.day),
                        "Order_Month": int(ts.month),
                        "Day_of_Week": ts.day_name(),
                        "Is_Weekend": int(ts.dayofweek >= 5),
                    }
                ],
                columns=FEATURES,
            )

            cleaned_input = clean_model_features(raw_input)

            with st.spinner("Running Random Forest prediction pipeline..."):
                pred_minutes = float(model.predict(cleaned_input)[0])

            st.session_state["pred_last_result"] = {
                "minutes": pred_minutes,
                "distance_km": float(round(computed_distance, 2)),
                "traffic": traffic,
                "weather": WEATHER_DISPLAY_MAP.get(weather, weather),
                "festival": festival,
                "vehicle": VEHICLE_DISPLAY_MAP.get(vehicle_type, vehicle_type),
                "day_type": "Weekend" if ts.dayofweek >= 5 else "Weekday",
                "day_name": ts.day_name(),
                "hour_label": format_hour_12h(ts.hour),
                "city": CITY_DISPLAY_MAP.get(city, city),
                "features_df": cleaned_input,
            }

    # Display Prediction Output Card
    if "pred_last_result" in st.session_state:
        res = st.session_state["pred_last_result"]
        hero_html = f"""
        <div class="fi-pred-hero">
            <div class="fi-pred-eyebrow">Estimated Delivery Time (Random Forest Regression)</div>
            <div class="fi-pred-time">{res["minutes"]:.2f} minutes</div>
            <div class="fi-pred-sub">
                Point prediction generated directly by the persisted Scikit-learn pipeline
                for a {res["distance_km"]:.2f} km trip in {html.escape(res["city"])} at {html.escape(res["hour_label"])}
                ({html.escape(res["day_name"])}, {html.escape(res["day_type"])}).
            </div>
            <div class="fi-pred-meta-grid">
                <div class="fi-pred-meta-item">
                    <div class="fi-pred-meta-label">Distance</div>
                    <div class="fi-pred-meta-val">{res["distance_km"]:.2f} km</div>
                </div>
                <div class="fi-pred-meta-item">
                    <div class="fi-pred-meta-label">Traffic</div>
                    <div class="fi-pred-meta-val">{html.escape(res["traffic"])}</div>
                </div>
                <div class="fi-pred-meta-item">
                    <div class="fi-pred-meta-label">Weather</div>
                    <div class="fi-pred-meta-val">{html.escape(res["weather"])}</div>
                </div>
                <div class="fi-pred-meta-item">
                    <div class="fi-pred-meta-label">Vehicle</div>
                    <div class="fi-pred-meta-val">{html.escape(res["vehicle"])}</div>
                </div>
                <div class="fi-pred-meta-item">
                    <div class="fi-pred-meta-label">Festival</div>
                    <div class="fi-pred-meta-val">{html.escape(res["festival"])}</div>
                </div>
            </div>
        </div>
        """
        st.markdown(hero_html, unsafe_allow_html=True)

        st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)
        with st.expander("Inspect Exact 16-Feature Model Input Vector", expanded=False):
            compat_dataframe(res["features_df"])

    # Prediction Limitations (transparent, non-fabricated)
    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    render_section_header(
        "Prediction Scope & Limitations",
        "Important methodological constraints for interpreting point estimates",
        icon_name="alert_triangle",
    )
    l1, l2, l3 = st.columns(3, gap="medium")
    with l1:
        render_insight_card(
            "Straight-Line Distance",
            "Distance_km uses Haversine straight-line geometry rather than actual road-network routes or turn-by-turn travel time.",
            icon_name="map_pin",
            accent_color=COLORS["sapphire"],
        )
    with l2:
        render_insight_card(
            "Historical Training Window",
            "The model was trained on Feb-Apr 2022 records (validation MAE: 3.18 min) and does not incorporate live GPS or real-time traffic feeds.",
            icon_name="calendar",
            accent_color=COLORS["turquoise"],
        )
    with l3:
        render_insight_card(
            "Point Estimate Only",
            "The saved Random Forest Regressor outputs a single point estimate without calibrated prediction intervals or per-order probability scores.",
            icon_name="info",
            accent_color=COLORS["champagne_gold"],
        )
