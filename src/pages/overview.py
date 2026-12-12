"""Overview executive dashboard page."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.data_loader import format_hour_12h
from src.theme import CHART_PALETTE, COLORS, style_plotly_figure
from src.ui_components import (
    card_container,
    compat_plotly_chart,
    render_chart_download_button,
    render_insight_card,
    render_kpi_card,
    render_page_header,
    render_section_header,
)


def render_overview_page(df: pd.DataFrame, preds_df: pd.DataFrame | None) -> None:
    """Render the Overview executive summary page using actual project data."""
    render_page_header(
        eyebrow="Executive Intelligence",
        title="Operations & Delivery Overview",
        subtitle=(
            "Real-time analytical summary of historical order volume, delivery duration drivers, "
            "and test-set prediction coverage."
        ),
        icon_name="activity",
        badges=[
            ("45,593 Training Records", "sapphire"),
            ("Feb - Apr 2022", "teal"),
            ("Random Forest Active", "gold"),
        ],
    )

    # Dynamically calculated KPIs
    total_orders = len(df)
    avg_delivery = float(df["Time_taken(min)"].mean())
    median_delivery = float(df["Time_taken(min)"].median())

    hour_counts = df["Order_Hour"].dropna().astype(int).value_counts()
    if not hour_counts.empty:
        peak_hour = int(hour_counts.index[0])
        peak_hour_orders = int(hour_counts.iloc[0])
        peak_hour_text = format_hour_12h(peak_hour)
        peak_hour_sub = f"{peak_hour_orders:,} orders at {peak_hour_text}"
    else:
        peak_hour_text = "N/A"
        peak_hour_sub = "No valid order timestamps"

    predicted_orders = len(preds_df) if preds_df is not None else 0
    avg_rating = float(df["Delivery_person_Ratings"].mean())
    valid_ratings_count = int(df["Delivery_person_Ratings"].notna().sum())
    avg_distance = float(df["Distance_km"].mean())
    valid_distance_count = int(df["Distance_km"].notna().sum())

    # 6 KPI Cards (3 x 2 grid for spacious readability across screen sizes)
    row1 = st.columns(3, gap="medium")
    with row1[0]:
        render_kpi_card(
            label="Total Orders",
            value=f"{total_orders:,}",
            subtext="Observed historical delivery records in train.csv",
            icon_name="package",
            accent_color=COLORS["sapphire"],
        )
    with row1[1]:
        render_kpi_card(
            label="Average Delivery Time",
            value=f"{avg_delivery:.2f} min",
            subtext=f"Median: {median_delivery:.1f} min across valid orders",
            icon_name="clock",
            accent_color=COLORS["turquoise"],
        )
    with row1[2]:
        render_kpi_card(
            label="Peak Ordering Hour",
            value=peak_hour_text,
            subtext=peak_hour_sub,
            icon_name="flame",
            accent_color=COLORS["champagne_gold"],
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    row2 = st.columns(3, gap="medium")
    with row2[0]:
        render_kpi_card(
            label="Total Predicted Orders",
            value=f"{predicted_orders:,}",
            subtext="Test-set predictions in delivery_predictions.csv",
            icon_name="sparkles",
            accent_color=COLORS["royal_violet"],
        )
    with row2[1]:
        render_kpi_card(
            label="Avg Delivery Person Rating",
            value=f"{avg_rating:.2f} / 5.0",
            subtext=f"Computed from {valid_ratings_count:,} valid ratings (1-5)",
            icon_name="star",
            accent_color=COLORS["sky_blue"],
        )
    with row2[2]:
        render_kpi_card(
            label="Avg Valid Delivery Distance",
            value=f"{avg_distance:.2f} km",
            subtext=f"Straight-line Haversine across {valid_distance_count:,} valid trips",
            icon_name="map_pin",
            accent_color=COLORS["deep_ocean"],
        )

    st.markdown("<div style='height:0.9rem;'></div>", unsafe_allow_html=True)

    # Row 1 Charts: Hourly Order Trends & Delivery Time Distribution
    c1, c2 = st.columns([1.15, 1], gap="medium")

    with c1:
        with card_container():
            hourly_df = (
                df.dropna(subset=["Order_Hour"])
                .assign(Order_Hour=lambda d: d["Order_Hour"].astype(int))
                .groupby("Order_Hour", as_index=False)
                .agg(Orders=("ID", "count"), Avg_Delivery_Time=("Time_taken(min)", "mean"))
                .sort_values("Order_Hour")
            )
            hourly_df["Hour_Label"] = hourly_df["Order_Hour"].apply(format_hour_12h)

            fig_hourly = go.Figure()
            fig_hourly.add_trace(
                go.Scatter(
                    x=hourly_df["Hour_Label"],
                    y=hourly_df["Orders"],
                    mode="lines+markers",
                    name="Order Volume",
                    line={"color": COLORS["sapphire"], "width": 3},
                    marker={"size": 7, "color": COLORS["turquoise"], "line": {"width": 1.5, "color": "#FFFFFF"}},
                    fill="tozeroy",
                    fillcolor="rgba(25, 118, 181, 0.12)",
                    customdata=hourly_df["Avg_Delivery_Time"].round(2),
                    hovertemplate=(
                        "<b>%{x}</b><br>Orders: %{y:,}<br>"
                        "Avg Delivery Time: %{customdata:.2f} min<extra></extra>"
                    ),
                )
            )
            style_plotly_figure(
                fig_hourly,
                title="Hourly Order Demand Trend",
                height=360,
                show_legend=False,
                xaxis_title="Order Hour",
                yaxis_title="Number of Orders",
            )
            fig_hourly.update_xaxes(tickangle=-35)
            compat_plotly_chart(fig_hourly)
            render_chart_download_button(
                hourly_df,
                "overview_hourly_orders.csv",
                label="Export Hourly Trend",
                key="dl_overview_hourly",
            )

    with c2:
        with card_container():
            valid_time = df.dropna(subset=["Time_taken(min)"])
            fig_dist = px.histogram(
                valid_time,
                x="Time_taken(min)",
                nbins=30,
                color_discrete_sequence=[COLORS["turquoise"]],
            )
            fig_dist.update_traces(
                marker_line_color="#FFFFFF",
                marker_line_width=1,
                hovertemplate="Delivery Time: %{x} min<br>Orders: %{y:,}<extra></extra>",
            )
            fig_dist.add_vline(
                x=avg_delivery,
                line_dash="dash",
                line_color=COLORS["deep_ocean"],
                line_width=2,
                annotation_text=f"Mean: {avg_delivery:.2f}m",
                annotation_position="top right",
            )
            style_plotly_figure(
                fig_dist,
                title="Delivery Time Distribution (Minutes)",
                height=360,
                show_legend=False,
                xaxis_title="Delivery Time (Minutes)",
                yaxis_title="Order Count",
            )
            compat_plotly_chart(fig_dist)
            dist_summary = valid_time["Time_taken(min)"].describe().reset_index()
            dist_summary.columns = ["Statistic", "Value"]
            render_chart_download_button(
                dist_summary,
                "overview_delivery_time_stats.csv",
                label="Export Summary Stats",
                key="dl_overview_dist",
            )

    # Row 2 Charts: Food Category, Traffic Impact, Festival Performance
    c3, c4, c5 = st.columns([1, 1.1, 1], gap="medium")

    with c3:
        with card_container():
            cat_df = (
                df.groupby("Order_Category", as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
                .sort_values("Orders", ascending=False)
            )
            fig_cat = px.pie(
                cat_df,
                names="Order_Category",
                values="Orders",
                hole=0.58,
                color="Order_Category",
                color_discrete_sequence=CHART_PALETTE[:4],
            )
            fig_cat.update_traces(
                textposition="inside",
                textinfo="percent+label",
                marker={"line": {"color": "#FFFFFF", "width": 2}},
                hovertemplate="<b>%{label}</b><br>Orders: %{value:,} (%{percent})<extra></extra>",
            )
            style_plotly_figure(fig_cat, title="Food Order Category Breakdown", height=350, show_legend=False)
            compat_plotly_chart(fig_cat)

    with c4:
        with card_container():
            traffic_order = ["Low", "Medium", "High", "Jam"]
            traffic_df = (
                df[df["Traffic_Label"].isin(traffic_order)]
                .groupby("Traffic_Label", as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Orders=("ID", "count"))
            )
            traffic_df["Traffic_Label"] = pd.Categorical(
                traffic_df["Traffic_Label"], categories=traffic_order, ordered=True
            )
            traffic_df = traffic_df.sort_values("Traffic_Label")

            traffic_colors = {
                "Low": COLORS["turquoise"],
                "Medium": COLORS["sky_blue"],
                "High": COLORS["champagne_gold"],
                "Jam": COLORS["error"],
            }
            fig_traffic = px.bar(
                traffic_df,
                x="Traffic_Label",
                y="Avg_Time",
                color="Traffic_Label",
                color_discrete_map=traffic_colors,
                text=traffic_df["Avg_Time"].round(2),
            )
            fig_traffic.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate="<b>%{x} Traffic</b><br>Avg Delivery: %{y:.2f} min<extra></extra>",
            )
            style_plotly_figure(
                fig_traffic,
                title="Traffic Impact on Delivery Time",
                height=350,
                show_legend=False,
                xaxis_title="Road Traffic Density",
                yaxis_title="Average Delivery Time (min)",
            )
            fig_traffic.update_yaxes(range=[0, max(traffic_df["Avg_Time"].max() * 1.18, 35)])
            compat_plotly_chart(fig_traffic)

    with c5:
        with card_container():
            fest_df = (
                df[df["Festival_Label"].isin(["No", "Yes"])]
                .groupby("Festival_Label", as_index=False)
                .agg(
                    Avg_Time=("Time_taken(min)", "mean"),
                    Median_Time=("Time_taken(min)", "median"),
                    Orders=("ID", "count"),
                )
            )
            fest_df["Status"] = fest_df["Festival_Label"].map({"No": "Non-Festival", "Yes": "Festival"})
            fig_fest = px.bar(
                fest_df,
                x="Status",
                y="Avg_Time",
                color="Status",
                color_discrete_map={"Non-Festival": COLORS["sapphire"], "Festival": COLORS["champagne_gold"]},
                text=fest_df["Avg_Time"].round(2),
            )
            fig_fest.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Avg Delivery: %{y:.2f} min<extra></extra>",
            )
            style_plotly_figure(
                fig_fest,
                title="Festival Delivery Performance",
                height=350,
                show_legend=False,
                xaxis_title="Day Type",
                yaxis_title="Average Delivery Time (min)",
            )
            fig_fest.update_yaxes(range=[0, max(fest_df["Avg_Time"].max() * 1.18, 52)])
            compat_plotly_chart(fig_fest)

    # Key Business Insights (dynamically computed from actual dataset)
    render_section_header(
        "Key Business Insights",
        "Data-verified operational findings computed directly from historical delivery records",
        icon_name="trending_up",
    )

    jam_avg = float(df.loc[df["Traffic_Label"] == "Jam", "Time_taken(min)"].mean())
    low_avg = float(df.loc[df["Traffic_Label"] == "Low", "Time_taken(min)"].mean())
    fest_yes = float(df.loc[df["Festival_Label"] == "Yes", "Time_taken(min)"].mean())
    fest_no = float(df.loc[df["Festival_Label"] == "No", "Time_taken(min)"].mean())
    multi_0 = float(df.loc[df["multiple_deliveries"] == 0, "Time_taken(min)"].mean())
    multi_3 = float(df.loc[df["multiple_deliveries"] == 3, "Time_taken(min)"].mean())
    invalid_dist_count = int((~df["Is_Valid_Distance"]).sum())

    i1, i2, i3 = st.columns(3, gap="medium")
    with i1:
        render_insight_card(
            "Traffic Congestion Penalty",
            (
                f"Deliveries during Jam traffic averaged {jam_avg:.2f} min compared with "
                f"{low_avg:.2f} min in Low traffic (+{jam_avg - low_avg:.2f} min delay)."
            ),
            icon_name="alert_triangle",
            accent_color=COLORS["error"],
        )
    with i2:
        render_insight_card(
            "Festival Surge Impact",
            (
                f"Festival orders averaged {fest_yes:.2f} min versus {fest_no:.2f} min on "
                f"non-festival days (+{fest_yes - fest_no:.2f} min), despite only "
                f"{int((df['Festival_Label'] == 'Yes').sum()):,} festival orders."
            ),
            icon_name="flame",
            accent_color=COLORS["champagne_gold"],
        )
    with i3:
        render_insight_card(
            "Batched Deliveries & Data Hygiene",
            (
                f"Batching 3 additional deliveries raised mean time from {multi_0:.2f} min (0 extra) "
                f"to {multi_3:.2f} min. {invalid_dist_count:,} invalid coordinate distances (>100 km) were nulled."
            ),
            icon_name="shield_check",
            accent_color=COLORS["turquoise"],
        )
