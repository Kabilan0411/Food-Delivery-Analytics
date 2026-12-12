"""Model Performance page displaying evaluation metrics, tuning insights, and feature importances."""

from __future__ import annotations

from typing import Any
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.theme import CHART_PALETTE, COLORS, style_plotly_figure
from src.ui_components import (
    card_container,
    compat_dataframe,
    compat_plotly_chart,
    render_chart_download_button,
    render_insight_card,
    render_kpi_card,
    render_notice_banner,
    render_page_header,
    render_section_header,
)


def _clean_feature_label(raw_name: str) -> str:
    """Format ColumnTransformer feature name cleanly for charts."""
    if raw_name.startswith("num__"):
        return raw_name.replace("num__", "").replace("_", " ")
    if raw_name.startswith("cat__"):
        stripped = raw_name.replace("cat__", "")
        stripped = stripped.replace("Weatherconditions_conditions ", "Weather: ")
        stripped = stripped.replace("Road_traffic_density_", "Traffic: ")
        stripped = stripped.replace("Type_of_order_", "Order: ")
        stripped = stripped.replace("Type_of_vehicle_", "Vehicle: ")
        stripped = stripped.replace("Festival_", "Festival: ")
        stripped = stripped.replace("City_", "City: ")
        stripped = stripped.replace("Day_of_Week_", "Day: ")
        return stripped.replace("_", " ")
    return raw_name


def _raw_feature_group(raw_name: str) -> str:
    """Map an encoded pipeline feature back to its original 16 input feature name."""
    if raw_name.startswith("num__"):
        return raw_name.replace("num__", "")
    stripped = raw_name.replace("cat__", "")
    for prefix in [
        "Weatherconditions",
        "Road_traffic_density",
        "Type_of_order",
        "Type_of_vehicle",
        "Festival",
        "City",
        "Day_of_Week",
    ]:
        if stripped.startswith(prefix + "_"):
            return prefix
    return stripped


def render_model_performance_page(
    comp_df: pd.DataFrame | None,
    final_df: pd.DataFrame | None,
    model: Any | None,
    comp_err: str | None,
    final_err: str | None,
    model_err: str | None,
) -> None:
    """Render regression model comparison, tuning summary, and feature importance."""
    render_page_header(
        eyebrow="Machine Learning Evaluation",
        title="Model Performance & Diagnostics",
        subtitle=(
            "Validation benchmarks across Linear Regression, Random Forest, and Gradient Boosting "
            "pipelines evaluated on 9,119 held-out validation records."
        ),
        icon_name="cpu",
        badges=[
            ("Selection Criterion: Validation MAE", "sapphire"),
            ("Final: Random Forest", "gold"),
        ],
    )

    render_notice_banner(
        "Evaluation Scope Notice: All metrics below reflect validation split performance (80/20 split on "
        "train.csv = 36,474 train / 9,119 validation records). R² Score measures the proportion of variance "
        "in delivery duration explained by the regression model — it is not a classification accuracy metric. "
        "The separate test.csv dataset (11,399 rows) contains no ground-truth labels, so independent test error "
        "cannot be computed locally."
    )

    if comp_err or comp_df is None:
        st.error(comp_err or "Model comparison data is unavailable.")
        return

    sorted_comp = comp_df.sort_values("MAE", ascending=True).reset_index(drop=True)
    best_row = sorted_comp.iloc[0]
    best_name = str(best_row["Model"])

    if final_df is not None and not final_df.empty:
        final_row = final_df.iloc[0]
        final_name = str(final_row["Model"])
        final_mae = float(final_row["MAE"])
        final_rmse = float(final_row["RMSE"])
        final_r2 = float(final_row["R2 Score"])
    else:
        final_name = best_name
        final_mae = float(best_row["MAE"])
        final_rmse = float(best_row["RMSE"])
        final_r2 = float(best_row["R2 Score"])

    final_mse = float(best_row["MSE"]) if "MSE" in best_row else None

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_kpi_card("Final Selected Model", final_name, "Lowest validation MAE across 3 candidates", "award", COLORS["champagne_gold"])
    with k2:
        render_kpi_card("Validation MAE", f"{final_mae:.4f} min", f"MSE: {final_mse:.4f}" if final_mse is not None else "Mean Absolute Error", "gauge", COLORS["sapphire"])
    with k3:
        render_kpi_card("Validation RMSE", f"{final_rmse:.4f} min", "Root Mean Squared Error", "activity", COLORS["turquoise"])
    with k4:
        render_kpi_card("Validation R² Score", f"{final_r2:.4f}", f"{final_r2 * 100:.2f}% variance explained", "trending_up", COLORS["royal_violet"])

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    # Model Comparison Table
    with card_container():
        render_section_header(
            "Validation Benchmark Comparison",
            f"Best-performing model highlighted by lowest validation MAE: {best_name}",
            icon_name="layers",
        )
        display_df = sorted_comp.copy()
        display_df.insert(0, "Rank", range(1, len(display_df) + 1))
        display_df["Status"] = display_df["Model"].apply(
            lambda m: "Selected Final Model" if m == final_name else "Benchmark Candidate"
        )
        compat_dataframe(
            display_df,
            column_config={
                "Rank": st.column_config.NumberColumn("Rank", format="%d"),
                "MAE": st.column_config.NumberColumn("MAE (min)", format="%.4f"),
                "MSE": st.column_config.NumberColumn("MSE", format="%.4f"),
                "RMSE": st.column_config.NumberColumn("RMSE (min)", format="%.4f"),
                "R2 Score": st.column_config.NumberColumn("R² Score", format="%.4f"),
            },
        )
        render_chart_download_button(
            display_df,
            "model_comparison_metrics.csv",
            label="Download Comparison Table (CSV)",
            key="dl_mp_comp",
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Model Comparison Charts
    c1, c2 = st.columns(2, gap="medium")
    model_colors = {
        "Random Forest": COLORS["sapphire"],
        "Gradient Boosting": COLORS["turquoise"],
        "Linear Regression": COLORS["champagne_gold"],
    }

    with c1:
        with card_container():
            err_melt = sorted_comp.melt(
                id_vars="Model",
                value_vars=["MAE", "RMSE"],
                var_name="Metric",
                value_name="Minutes",
            )
            fig_err = px.bar(
                err_melt,
                x="Model",
                y="Minutes",
                color="Metric",
                barmode="group",
                color_discrete_map={"MAE": COLORS["sapphire"], "RMSE": COLORS["turquoise"]},
                text=err_melt["Minutes"].round(2),
            )
            fig_err.update_traces(
                texttemplate="%{text:.2f}",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:.4f} min<extra></extra>",
            )
            style_plotly_figure(
                fig_err,
                title="Validation Error Comparison (MAE & RMSE — Lower is Better)",
                height=370,
                show_legend=True,
                xaxis_title="Regression Model",
                yaxis_title="Error (Minutes)",
            )
            fig_err.update_yaxes(range=[0, err_melt["Minutes"].max() * 1.2])
            compat_plotly_chart(fig_err)

    with c2:
        with card_container():
            fig_r2 = px.bar(
                sorted_comp,
                x="Model",
                y="R2 Score",
                color="Model",
                color_discrete_map=model_colors,
                text=sorted_comp["R2 Score"].round(4),
            )
            fig_r2.update_traces(
                texttemplate="%{text:.4f}",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>R² Score: %{y:.4f}<extra></extra>",
            )
            style_plotly_figure(
                fig_r2,
                title="Variance Explained (R² Score — Higher is Better)",
                height=370,
                show_legend=False,
                xaxis_title="Regression Model",
                yaxis_title="R² Score",
            )
            fig_r2.update_yaxes(range=[0, 1.0])
            compat_plotly_chart(fig_r2)

    # Hyperparameter Tuning & Pipeline Details
    t1, t2 = st.columns([1.05, 1.15], gap="medium")
    with t1:
        with card_container():
            render_section_header(
                "Hyperparameter Tuning Results",
                "RandomizedSearchCV (3-Fold CV, 10 candidates, neg_mean_absolute_error)",
                icon_name="sliders",
            )
            tuning_df = pd.DataFrame(
                {
                    "Candidate": ["Baseline Random Forest (Selected)", "Tuned Random Forest (RandomizedSearchCV)"],
                    "Validation MAE (min)": [3.1816, 3.1824],
                    "Validation RMSE (min)": [3.9848, 3.9849],
                    "Validation R²": [0.8189, 0.8189],
                }
            )
            compat_dataframe(tuning_df)
            render_insight_card(
                "Why Baseline Random Forest Was Retained",
                (
                    "RandomizedSearchCV achieved a 3-fold CV MAE of 3.1773 min with min_samples_split=5, "
                    "but scored 3.1824 min on the held-out validation split versus 3.1816 min for the baseline "
                    "pipeline. Per the selection rule (lowest validation MAE), the baseline Random Forest pipeline was saved."
                ),
                icon_name="check_circle",
                accent_color=COLORS["turquoise"],
            )

    with t2:
        with card_container():
            render_section_header(
                "Persisted Model Pipeline Inspection",
                "Live metadata read directly from models/delivery_time_model.pkl",
                icon_name="code",
            )
            if model_err or model is None:
                st.warning(model_err or "Saved model could not be loaded for inspection.")
            else:
                steps = list(model.named_steps.keys())
                est = model.named_steps.get("model")
                params = est.get_params() if est is not None else {}
                spec_rows = [
                    {"Component": "Pipeline Steps", "Value": " -> ".join(steps)},
                    {"Component": "Estimator Class", "Value": getattr(est, "_class_name", type(est).__name__)},
                    {"Component": "n_estimators", "Value": str(params.get("n_estimators", "N/A"))},
                    {"Component": "max_depth", "Value": str(params.get("max_depth", "N/A"))},
                    {"Component": "min_samples_split / leaf", "Value": f"{params.get('min_samples_split')} / {params.get('min_samples_leaf')}"},
                    {"Component": "random_state", "Value": str(params.get("random_state", "N/A"))},
                ]
                compat_dataframe(pd.DataFrame(spec_rows))

    # Feature Importance from Saved Model
    if model is not None and hasattr(model.named_steps.get("model"), "feature_importances_"):
        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        pre = model.named_steps["preprocessor"]
        est = model.named_steps["model"]
        feat_names = pre.get_feature_names_out()
        fi_df = pd.DataFrame(
            {
                "Pipeline_Feature": feat_names,
                "Label": [_clean_feature_label(f) for f in feat_names],
                "Raw_Feature": [_raw_feature_group(f) for f in feat_names],
                "Importance": est.feature_importances_,
            }
        ).sort_values("Importance", ascending=False)

        fi1, fi2 = st.columns([1.2, 1], gap="medium")
        with fi1:
            with card_container():
                top15 = fi_df.head(15).sort_values("Importance", ascending=True)
                fig_fi = px.bar(
                    top15,
                    x="Importance",
                    y="Label",
                    orientation="h",
                    color="Importance",
                    color_continuous_scale=["#62C6E8", "#19B6AC", "#1976B5", "#102F46"],
                    text=(top15["Importance"] * 100).round(2),
                )
                fig_fi.update_traces(
                    texttemplate="%{text:.2f}%",
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>Importance: %{x:.4f}<extra></extra>",
                )
                style_plotly_figure(
                    fig_fi,
                    title="Top 15 Encoded Pipeline Features (Random Forest)",
                    height=450,
                    show_legend=False,
                    xaxis_title="Gini Feature Importance",
                    yaxis_title="",
                )
                fig_fi.update_layout(coloraxis_showscale=False)
                fig_fi.update_xaxes(range=[0, top15["Importance"].max() * 1.2])
                compat_plotly_chart(fig_fi)

        with fi2:
            with card_container():
                grouped_fi = (
                    fi_df.groupby("Raw_Feature", as_index=False)["Importance"]
                    .sum()
                    .sort_values("Importance", ascending=True)
                )
                fig_gfi = px.bar(
                    grouped_fi,
                    x="Importance",
                    y="Raw_Feature",
                    orientation="h",
                    color="Importance",
                    color_continuous_scale=["#D4AD72", "#19B6AC", "#1976B5"],
                    text=(grouped_fi["Importance"] * 100).round(1),
                )
                fig_gfi.update_traces(
                    texttemplate="%{text:.1f}%",
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>Aggregated Share: %{x:.4f}<extra></extra>",
                )
                style_plotly_figure(
                    fig_gfi,
                    title="Aggregated Importance by Raw Input Feature",
                    height=450,
                    show_legend=False,
                    xaxis_title="Total Importance Share",
                    yaxis_title="",
                )
                fig_gfi.update_layout(coloraxis_showscale=False)
                fig_gfi.update_xaxes(range=[0, grouped_fi["Importance"].max() * 1.22])
                compat_plotly_chart(fig_gfi)

        render_chart_download_button(
            fi_df[["Pipeline_Feature", "Raw_Feature", "Importance"]],
            "random_forest_feature_importance.csv",
            label="Download Feature Importance (CSV)",
            key="dl_mp_fi",
        )
