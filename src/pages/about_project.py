"""About Project portfolio page."""

from __future__ import annotations

import streamlit as st

from src.theme import COLORS
from src.ui_components import card_container, render_insight_card, render_page_header, render_section_header


def render_about_project_page() -> None:
    """Render portfolio-style About Project documentation page."""
    render_page_header(
        eyebrow="Project Documentation & Portfolio",
        title="About Food Intel",
        subtitle=(
            "End-to-end Data Science, Exploratory Business Intelligence, and Machine Learning "
            "platform for Food Delivery Analytics & Delivery Time Prediction."
        ),
        icon_name="info",
        badges=[
            ("Developer: M Kabilan", "gold"),
            ("Scikit-learn Pipeline", "sapphire"),
        ],
    )

    # Developer & Portfolio Hero
    st.markdown(
        """
        <div class="fi-about-hero">
            <div style="font-size:0.74rem;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;color:#62C6E8;margin-bottom:0.35rem;">
                Portfolio Spotlight
            </div>
            <h2 style="font-family:'Playfair Display',Georgia,serif;font-size:1.75rem;margin:0 0 0.45rem 0;color:#FFFFFF;">
                Food Delivery Analytics &amp; Delivery Time Prediction
            </h2>
            <p style="font-size:0.93rem;color:#DCECF5;max-width:860px;line-height:1.55;margin:0 0 1rem 0;">
                An end-to-end Data Science and Machine Learning solution designed to uncover operational
                bottlenecks in last-mile food delivery and predict order arrival times using production-structured
                preprocessing and regression modeling.
            </p>
            <div style="display:flex;flex-wrap:wrap;gap:0.75rem;align-items:center;">
                <span style="background:rgba(255,255,255,0.12);border:1px solid rgba(255,255,255,0.22);padding:0.42rem 0.9rem;border-radius:999px;font-size:0.84rem;font-weight:600;color:#FFFFFF;">
                    Developer: M Kabilan &mdash; CSE Graduate &amp; Aspiring Data Scientist
                </span>
                <a href="https://github.com/Kabilan0411/Food-Delivery-Analytics" target="_blank" rel="noopener noreferrer"
                   style="background:#D4AD72;color:#102F46;padding:0.42rem 1rem;border-radius:999px;font-size:0.84rem;font-weight:700;text-decoration:none;">
                    GitHub Repository &rarr;
                </a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with card_container():
            render_section_header("Business Problem", "Operational challenge in last-mile delivery", icon_name="alert_triangle")
            st.write(
                "Food delivery platforms face volatile fulfillment times driven by traffic congestion, "
                "adverse weather, multi-order batching, courier fleet differences, and festival demand spikes. "
                "Inaccurate ETA estimates erode customer satisfaction and complicate courier dispatch planning."
            )
            render_section_header("Project Objectives", "Core analytical and predictive goals", icon_name="check_circle")
            st.markdown(
                """
                - Analyze temporal ordering patterns and identify peak demand windows.
                - Quantify delivery delays caused by traffic density, weather, distance, vehicle condition, and festivals.
                - Evaluate courier demographic and rating relationships with delivery speed.
                - Train, benchmark, and tune regression pipelines to predict delivery time for unseen orders.
                - Deliver an interactive, executive-grade BI and live inference interface.
                """
            )

    with c2:
        with card_container():
            render_section_header("Dataset Information", "Structured inputs and target specification", icon_name="database")
            st.markdown(
                """
                - **Training Records (`data/train.csv`):** 45,593 orders (Feb 11, 2022 – Apr 6, 2022)
                - **Test Records (`data/test.csv`):** 11,399 unseen orders
                - **Selected Model Features:** 16 engineered & cleaned features (9 numerical, 7 categorical)
                - **Target Variable:** `Time_taken(min)` (range 10 – 54 min, mean 26.29 min)
                - **Feature Engineering (`src/feature_engineering.py`):** Haversine distance calculation,
                  date/hour extraction, invalid rating filtering (`0-5`), and outlier distance masking (`0-100 km`)
                """
            )
            render_section_header("Machine Learning Algorithms", "Benchmarked regression models", icon_name="cpu")
            st.markdown(
                """
                - **Linear Regression** — Baseline linear benchmark (Val MAE: 4.7919 min, R²: 0.5855)
                - **Gradient Boosting Regression** — Sequential boosted trees (Val MAE: 3.2709 min, R²: 0.8083)
                - **Random Forest Regression (Selected)** — 100-tree ensemble, `max_depth=15` (Val MAE: 3.1816 min, RMSE: 3.9848 min, R²: 0.8189)
                """
            )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    c3, c4 = st.columns([1.2, 1], gap="medium")
    with c3:
        with card_container():
            render_section_header("12-Stage Data Science Workflow", "From raw CSV ingestion to deployed inference", icon_name="layers")
            workflow_steps = [
                "1. Data Collection & Schema Audit",
                "2. Data Cleaning & String Normalization",
                "3. Numerical & Datetime Type Conversion",
                "4. Haversine Distance & Temporal Feature Engineering",
                "5. Exploratory Data Analysis (EDA)",
                "6. Outlier Detection & Invalid Coordinate Masking",
                "7. Final 16-Feature Selection",
                "8. Train/Validation Split (80/20) & ColumnTransformer Pipeline",
                "9. Multi-Model Training (Linear, Random Forest, Gradient Boosting)",
                "10. Validation Evaluation (MAE, MSE, RMSE, R²)",
                "11. Hyperparameter Tuning via 3-Fold RandomizedSearchCV",
                "12. Pipeline Persistence (`joblib`) & Batch Test Scoring",
            ]
            w1, w2 = st.columns(2)
            with w1:
                for step in workflow_steps[:6]:
                    st.markdown(f"- {step}")
            with w2:
                for step in workflow_steps[6:]:
                    st.markdown(f"- {step}")

    with c4:
        with card_container():
            render_section_header("Technology Stack", "Pure Python Data Science & ML stack", icon_name="code")
            techs = [
                "Python 3.12",
                "Streamlit",
                "Pandas",
                "NumPy",
                "Plotly",
                "Scikit-learn",
                "Joblib",
                "Custom CSS",
                "Lucide & Material Icons",
                "Jupyter Notebook",
            ]
            pills_html = "".join(f'<span class="fi-tech-pill">{t}</span>' for t in techs)
            st.markdown(f'<div style="margin-top:0.35rem;">{pills_html}</div>', unsafe_allow_html=True)

            st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)
            render_section_header("Source Artifacts", "Preserved repository structure", icon_name="file_spreadsheet")
            st.markdown(
                """
                - `notebook/01_data_exploration.ipynb` — Full EDA, modeling & tuning notebook
                - `src/feature_engineering.py` — Shared feature preparation logic
                - `models/delivery_time_model.pkl` — Fitted preprocessing + Random Forest pipeline
                - `reports/model_comparison.csv` & `reports/delivery_predictions.csv`
                """
            )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    l1, l2 = st.columns(2, gap="medium")
    with l1:
        render_insight_card(
            "Project Limitations",
            (
                "Calculated Distance_km reflects straight-line Haversine distance rather than road-network routing; "
                "431 training rows contained unrealistic coordinate distances (>100 km) and were nulled; validation "
                "metrics do not represent an independent test-set evaluation; predictions assume accurate inputs at order time."
            ),
            icon_name="alert_triangle",
            accent_color=COLORS["warning"],
        )
    with l2:
        render_insight_card(
            "Future Improvements",
            (
                "Integrate road-network routing APIs for true travel distance, ingest live traffic telemetry, "
                "implement time-based rolling validation splits, add conformal prediction intervals for ETA uncertainty, "
                "and monitor feature drift across new seasonal cohorts."
            ),
            icon_name="trending_up",
            accent_color=COLORS["sapphire"],
        )
