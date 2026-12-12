"""Prediction Reports page displaying saved test-set predictions and interactive filtering."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.theme import COLORS, style_plotly_figure
from src.ui_components import (
    card_container,
    compat_dataframe,
    compat_plotly_chart,
    render_chart_download_button,
    render_kpi_card,
    render_notice_banner,
    render_page_header,
    render_section_header,
)


def render_prediction_reports_page(preds_df: pd.DataFrame | None, preds_err: str | None) -> None:
    """Render test-set prediction distribution, search, filtering, and CSV export."""
    render_page_header(
        eyebrow="Batch Inference Archive",
        title="Prediction Reports",
        subtitle=(
            "Inspect, search, filter, and export all 11,399 test-set delivery time predictions "
            "persisted in reports/delivery_predictions.csv."
        ),
        icon_name="file_spreadsheet",
        badges=[
            ("Predicted Values Only", "sapphire"),
            ("Test Set: 11,399 Orders", "teal"),
        ],
    )

    if preds_err or preds_df is None:
        st.error(preds_err or "Prediction report file could not be loaded.")
        return

    render_notice_banner(
        "Predicted vs Observed Distinction: Values shown on this page are model-predicted delivery times "
        "(Predicted_Delivery_Time) generated on unseen test.csv records. Actual observed delivery times "
        "do not exist in test.csv; historical observed times are analyzed on the Overview, Order, Delivery, "
        "and Delivery Person pages."
    )

    total_preds = len(preds_df)
    avg_pred = float(preds_df["Predicted_Delivery_Time"].mean())
    min_pred = float(preds_df["Predicted_Delivery_Time"].min())
    max_pred = float(preds_df["Predicted_Delivery_Time"].max())

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_kpi_card("Total Predicted Orders", f"{total_preds:,}", "Records in delivery_predictions.csv", "sparkles", COLORS["royal_violet"])
    with k2:
        render_kpi_card("Average Predicted Time", f"{avg_pred:.2f} min", f"Median: {preds_df['Predicted_Delivery_Time'].median():.2f} min", "clock", COLORS["sapphire"])
    with k3:
        render_kpi_card("Minimum Predicted Time", f"{min_pred:.2f} min", "Fastest estimated test order", "arrow_down", COLORS["turquoise"])
    with k4:
        render_kpi_card("Maximum Predicted Time", f"{max_pred:.2f} min", "Longest estimated test order", "arrow_up", COLORS["champagne_gold"])

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    # Filter & Search Controls
    with card_container():
        render_section_header(
            "Search & Filter Predictions",
            "Filter by Order ID, predicted duration range, or test-set operational context",
            icon_name="filter",
        )
        has_context = "City_Label" in preds_df.columns

        f1, f2, f3, f4 = st.columns([1.15, 1.25, 0.9, 0.9], gap="medium")
        with f1:
            id_query = st.text_input(
                "Search Order ID",
                placeholder="e.g. 0x2318 or 3474",
                key="pr_search_id",
            ).strip()
        with f2:
            time_range = st.slider(
                "Predicted Delivery Time (min)",
                min_value=float(round(min_pred, 2)),
                max_value=float(round(max_pred, 2)),
                value=(float(round(min_pred, 2)), float(round(max_pred, 2))),
                step=0.1,
                key="pr_time_range",
            )
        if has_context:
            with f3:
                city_opts = sorted(preds_df["City_Label"].dropna().unique().tolist())
                sel_cities = st.multiselect("City Tier", options=city_opts, default=city_opts, key="pr_cities")
            with f4:
                traffic_opts = sorted(preds_df["Traffic_Label"].dropna().unique().tolist())
                sel_traffic = st.multiselect("Traffic Density", options=traffic_opts, default=traffic_opts, key="pr_traffic")
        else:
            sel_cities = None
            sel_traffic = None

    mask = preds_df["Predicted_Delivery_Time"].between(time_range[0], time_range[1])
    if id_query:
        mask = mask & preds_df["ID"].str.contains(id_query, case=False, na=False)
    if has_context and sel_cities is not None:
        mask = mask & preds_df["City_Label"].isin(sel_cities)
    if has_context and sel_traffic is not None:
        mask = mask & preds_df["Traffic_Label"].isin(sel_traffic)

    filtered = preds_df[mask].copy()

    if filtered.empty:
        st.warning("No prediction records match your current search or filter criteria.")
        return

    # Distribution & Context Charts
    c1, c2 = st.columns([1.15, 1], gap="medium")
    with c1:
        with card_container():
            fig_hist = px.histogram(
                filtered,
                x="Predicted_Delivery_Time",
                nbins=32,
                color_discrete_sequence=[COLORS["sapphire"]],
            )
            fig_hist.update_traces(
                marker_line_color="#FFFFFF",
                marker_line_width=1,
                hovertemplate="Predicted Time: %{x} min<br>Orders: %{y:,}<extra></extra>",
            )
            fig_hist.add_vline(
                x=float(filtered["Predicted_Delivery_Time"].mean()),
                line_dash="dash",
                line_color=COLORS["turquoise"],
                line_width=2,
                annotation_text=f"Mean: {filtered['Predicted_Delivery_Time'].mean():.2f}m",
                annotation_position="top right",
            )
            style_plotly_figure(
                fig_hist,
                title=f"Predicted Delivery Time Distribution (n={len(filtered):,})",
                height=355,
                show_legend=False,
                xaxis_title="Predicted Delivery Time (Minutes)",
                yaxis_title="Order Count",
            )
            compat_plotly_chart(fig_hist)

    with c2:
        with card_container():
            if has_context:
                t_order = ["Low", "Medium", "High", "Jam", "Unknown"]
                box_df = filtered.copy()
                present_order = [t for t in t_order if t in box_df["Traffic_Label"].unique()]
                box_df["Traffic_Label"] = pd.Categorical(box_df["Traffic_Label"], categories=present_order, ordered=True)
                box_df = box_df.sort_values("Traffic_Label")
                fig_box = px.box(
                    box_df,
                    x="Traffic_Label",
                    y="Predicted_Delivery_Time",
                    color="Traffic_Label",
                    color_discrete_map={
                        "Low": COLORS["turquoise"],
                        "Medium": COLORS["sky_blue"],
                        "High": COLORS["champagne_gold"],
                        "Jam": COLORS["error"],
                        "Unknown": COLORS["text_secondary"],
                    },
                )
                style_plotly_figure(
                    fig_box,
                    title="Predicted Time by Test Traffic Density",
                    height=355,
                    show_legend=False,
                    xaxis_title="Test Input Traffic Density",
                    yaxis_title="Predicted Delivery Time (Minutes)",
                )
                compat_plotly_chart(fig_box)
            else:
                q_df = filtered["Predicted_Delivery_Time"].quantile([0.1, 0.25, 0.5, 0.75, 0.9]).reset_index()
                q_df.columns = ["Percentile", "Minutes"]
                q_df["Percentile"] = (q_df["Percentile"] * 100).astype(int).astype(str) + "th"
                fig_q = px.bar(
                    q_df,
                    x="Percentile",
                    y="Minutes",
                    color_discrete_sequence=[COLORS["turquoise"]],
                    text=q_df["Minutes"].round(2),
                )
                style_plotly_figure(fig_q, title="Predicted Delivery Time Percentiles", height=355, show_legend=False)
                compat_plotly_chart(fig_q)

    # Searchable Results Table & CSV Export
    with card_container():
        top_bar1, top_bar2 = st.columns([1.4, 0.6])
        with top_bar1:
            render_section_header(
                f"Filtered Prediction Records ({len(filtered):,} matching)",
                "Sorted in original report order; showing up to 500 rows in preview table",
                icon_name="file_spreadsheet",
            )
        with top_bar2:
            render_chart_download_button(
                filtered,
                "filtered_delivery_predictions.csv",
                label="Download Filtered CSV",
                key="dl_pr_filtered",
            )

        preview_cols = ["ID", "Predicted_Delivery_Time"]
        if has_context:
            preview_cols.extend(
                [
                    "City_Label",
                    "Order_Category",
                    "Traffic_Label",
                    "Weather_Label",
                    "Vehicle_Label",
                    "Festival_Label",
                    "Distance_km",
                ]
            )
        compat_dataframe(
            filtered[preview_cols].head(500),
            column_config={
                "Predicted_Delivery_Time": st.column_config.NumberColumn("Predicted Time (min)", format="%.2f"),
                "Distance_km": st.column_config.NumberColumn("Distance (km)", format="%.2f"),
                "City_Label": "City Tier",
                "Order_Category": "Order Type",
                "Traffic_Label": "Traffic",
                "Weather_Label": "Weather",
                "Vehicle_Label": "Vehicle",
                "Festival_Label": "Festival",
            },
        )
