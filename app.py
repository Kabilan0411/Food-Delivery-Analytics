"""FOOD INTEL — Food Delivery Analytics & Delivery Time Prediction Dashboard."""

from __future__ import annotations

import streamlit as st

from src.data_loader import (
    load_final_performance,
    load_model_comparison,
    load_predictions_report,
    load_trained_model,
    load_training_data,
)
from src.pages.about_project import render_about_project_page
from src.pages.delivery_analytics import render_delivery_analytics_page
from src.pages.delivery_person_analytics import render_delivery_person_analytics_page
from src.pages.model_performance import render_model_performance_page
from src.pages.order_analytics import render_order_analytics_page
from src.pages.overview import render_overview_page
from src.pages.prediction import render_prediction_page
from src.pages.prediction_reports import render_prediction_reports_page
from src.theme import inject_luxury_ocean_css
from src.ui_components import compat_button, rerun_app

st.set_page_config(
    page_title="FOOD INTEL | Delivery Intelligence & Predictive Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_luxury_ocean_css()

NAV_ITEMS = [
    ("Overview", ":material/dashboard:"),
    ("Order Analytics", ":material/shopping_bag:"),
    ("Delivery Analytics", ":material/local_shipping:"),
    ("Delivery Person Analytics", ":material/group:"),
    ("Model Performance", ":material/analytics:"),
    ("Delivery Time Prediction", ":material/bolt:"),
    ("Prediction Reports", ":material/table_view:"),
    ("About Project", ":material/info:"),
]

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview"

with st.sidebar:
    st.markdown(
        """
        <div class="fi-brand-box">
            <div class="fi-brand-pill">Enterprise Analytics</div>
            <div class="fi-brand-title">FOOD <span>INTEL</span></div>
            <div class="fi-brand-tagline">Delivery Intelligence &amp; Predictive Analytics</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown('<div class="fi-nav-section-label">Navigation</div>', unsafe_allow_html=True)

    for page_name, icon_token in NAV_ITEMS:
        is_active = st.session_state["active_page"] == page_name
        if compat_button(
            page_name,
            key=f"nav_{page_name}",
            icon=icon_token,
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state["active_page"] = page_name
            rerun_app()

    st.divider()
    st.markdown(
        """
        <div class="fi-sidebar-footer">
            <div class="fi-sidebar-footer-title">Developed By</div>
            <div class="fi-sidebar-footer-name">M Kabilan</div>
            <div class="fi-sidebar-footer-sub">Food Delivery Analytics &amp; ML</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

active_page = st.session_state["active_page"]

# Load cached datasets and model lazily as required by each route
if active_page in {"Overview", "Order Analytics", "Delivery Analytics", "Delivery Person Analytics"}:
    train_df, train_err = load_training_data()
    if train_err or train_df is None:
        st.error(train_err or "Unable to load training dataset.")
        st.stop()

if active_page == "Overview":
    preds_df, _ = load_predictions_report()
    render_overview_page(train_df, preds_df)
elif active_page == "Order Analytics":
    render_order_analytics_page(train_df)
elif active_page == "Delivery Analytics":
    render_delivery_analytics_page(train_df)
elif active_page == "Delivery Person Analytics":
    render_delivery_person_analytics_page(train_df)
elif active_page == "Model Performance":
    comp_df, comp_err = load_model_comparison()
    final_df, final_err = load_final_performance()
    model, model_err = load_trained_model()
    render_model_performance_page(comp_df, final_df, model, comp_err, final_err, model_err)
elif active_page == "Delivery Time Prediction":
    model, model_err = load_trained_model()
    render_prediction_page(model, model_err)
elif active_page == "Prediction Reports":
    preds_df, preds_err = load_predictions_report()
    render_prediction_reports_page(preds_df, preds_err)
elif active_page == "About Project":
    render_about_project_page()
