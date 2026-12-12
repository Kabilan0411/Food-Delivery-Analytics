"""Order Analytics page with dynamic filtering and temporal/category charts."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.data_loader import DAY_ORDER, format_hour_12h
from src.theme import CHART_PALETTE, COLORS, style_plotly_figure
from src.ui_components import (
    card_container,
    compat_plotly_chart,
    render_chart_download_button,
    render_kpi_card,
    render_notice_banner,
    render_page_header,
    render_section_header,
)


def render_order_analytics_page(df: pd.DataFrame) -> None:
    """Render interactive order volume, temporal trends, and city/festival analytics."""
    render_page_header(
        eyebrow="Demand & Order Intelligence",
        title="Order Analytics",
        subtitle=(
            "Explore order volume across food categories, hourly/daily/monthly cadences, "
            "weekday versus weekend behavior, festival surges, and city distribution."
        ),
        icon_name="package",
        badges=[
            ("Interactive Cross-Filtering", "sapphire"),
            ("CSV Export Ready", "teal"),
        ],
    )

    valid_dates = df["Order_Date_dt"].dropna()
    min_date = valid_dates.min().date()
    max_date = valid_dates.max().date()

    city_options = sorted([c for c in df["City_Label"].dropna().unique().tolist() if c != "Unknown"])
    if "Unknown" in df["City_Label"].values:
        city_options.append("Unknown")

    category_options = sorted(df["Order_Category"].dropna().unique().tolist())
    festival_options = ["All", "No", "Yes"]
    if "Unknown" in df["Festival_Label"].values:
        festival_options.append("Unknown")

    with card_container():
        render_section_header(
            "Order Filters",
            "All KPIs and charts below update dynamically when filters change",
            icon_name="filter",
        )
        f1, f2, f3, f4 = st.columns([1.2, 1.1, 1.1, 0.9], gap="medium")
        with f1:
            date_range = st.date_input(
                "Order Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="oa_date_range",
            )
        with f2:
            selected_cities = st.multiselect(
                "City Tier",
                options=city_options,
                default=city_options,
                key="oa_cities",
            )
        with f3:
            selected_categories = st.multiselect(
                "Order Category",
                options=category_options,
                default=category_options,
                key="oa_categories",
            )
        with f4:
            selected_festival = st.selectbox(
                "Festival Status",
                options=festival_options,
                index=0,
                key="oa_festival",
            )

    # Apply filters safely
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    else:
        start_d = end_d = pd.Timestamp(date_range[0] if isinstance(date_range, (tuple, list)) else date_range)

    mask = (
        df["Order_Date_dt"].between(start_d, end_d)
        & df["City_Label"].isin(selected_cities if selected_cities else [])
        & df["Order_Category"].isin(selected_categories if selected_categories else [])
    )
    if selected_festival != "All":
        mask = mask & (df["Festival_Label"] == selected_festival)

    fdf = df[mask].copy()

    if fdf.empty:
        st.warning(
            "No order records match the current filter combination. "
            "Adjust the date range, city tier, order category, or festival filter to view analytics."
        )
        return

    # Dynamic KPI row
    filtered_orders = len(fdf)
    avg_time = float(fdf["Time_taken(min)"].mean())
    hour_counts = fdf["Order_Hour"].dropna().astype(int).value_counts()
    peak_hr = format_hour_12h(int(hour_counts.index[0])) if not hour_counts.empty else "N/A"
    peak_hr_cnt = int(hour_counts.iloc[0]) if not hour_counts.empty else 0
    weekend_pct = float((fdf["Is_Weekend"] == 1).mean() * 100.0)

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_kpi_card(
            "Filtered Orders",
            f"{filtered_orders:,}",
            f"{filtered_orders / len(df) * 100:.1f}% of full dataset",
            "package",
            COLORS["sapphire"],
        )
    with k2:
        render_kpi_card(
            "Mean Delivery Time",
            f"{avg_time:.2f} min",
            f"Median: {fdf['Time_taken(min)'].median():.1f} min",
            "clock",
            COLORS["turquoise"],
        )
    with k3:
        render_kpi_card(
            "Peak Ordering Hour",
            peak_hr,
            f"{peak_hr_cnt:,} orders in peak hour",
            "flame",
            COLORS["champagne_gold"],
        )
    with k4:
        render_kpi_card(
            "Weekend Order Share",
            f"{weekend_pct:.1f}%",
            f"{int((fdf['Is_Weekend'] == 1).sum()):,} weekend orders",
            "calendar",
            COLORS["royal_violet"],
        )

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    # Row 1: Orders by Food Category + Peak Ordering Hours (Hourly Bar + Line)
    r1c1, r1c2 = st.columns([0.95, 1.35], gap="medium")

    with r1c1:
        with card_container():
            cat_df = (
                fdf.groupby("Order_Category", as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
                .sort_values("Orders", ascending=False)
            )
            fig_cat = px.bar(
                cat_df,
                x="Order_Category",
                y="Orders",
                color="Order_Category",
                color_discrete_sequence=CHART_PALETTE[:4],
                text="Orders",
            )
            fig_cat.update_traces(
                texttemplate="%{text:,}",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_cat,
                title="Orders by Food Category",
                height=360,
                show_legend=False,
                xaxis_title="Food Category",
                yaxis_title="Order Count",
            )
            fig_cat.update_yaxes(range=[0, cat_df["Orders"].max() * 1.18])
            compat_plotly_chart(fig_cat)

    with r1c2:
        with card_container():
            hourly = (
                fdf.dropna(subset=["Order_Hour"])
                .assign(Order_Hour=lambda d: d["Order_Hour"].astype(int))
                .groupby("Order_Hour", as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
                .sort_values("Order_Hour")
            )
            hourly["Hour_Label"] = hourly["Order_Hour"].apply(format_hour_12h)
            max_orders = hourly["Orders"].max()
            bar_colors = [
                COLORS["champagne_gold"] if v == max_orders else COLORS["sapphire"]
                for v in hourly["Orders"]
            ]

            fig_peak = go.Figure(
                go.Bar(
                    x=hourly["Hour_Label"],
                    y=hourly["Orders"],
                    marker_color=bar_colors,
                    customdata=hourly["Avg_Time"].round(2),
                    hovertemplate=(
                        "<b>%{x}</b><br>Orders: %{y:,}<br>"
                        "Avg Delivery: %{customdata:.2f} min<extra></extra>"
                    ),
                )
            )
            style_plotly_figure(
                fig_peak,
                title="Hourly Order Trends & Peak Ordering Hours",
                height=360,
                show_legend=False,
                xaxis_title="Hour of Day (Gold = Peak Hour)",
                yaxis_title="Order Count",
            )
            fig_peak.update_xaxes(tickangle=-35)
            compat_plotly_chart(fig_peak)

    # Row 2: Daily Order Trends + Monthly Order Trends
    r2c1, r2c2 = st.columns([1.45, 0.9], gap="medium")

    with r2c1:
        with card_container():
            daily = (
                fdf.dropna(subset=["Order_Date_dt"])
                .groupby("Order_Date_dt", as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
                .sort_values("Order_Date_dt")
            )
            fig_daily = go.Figure()
            fig_daily.add_trace(
                go.Scatter(
                    x=daily["Order_Date_dt"],
                    y=daily["Orders"],
                    mode="lines+markers",
                    line={"color": COLORS["turquoise"], "width": 2.6},
                    marker={"size": 5, "color": COLORS["sapphire"]},
                    fill="tozeroy",
                    fillcolor="rgba(25, 182, 172, 0.12)",
                    customdata=daily["Avg_Time"].round(2),
                    hovertemplate=(
                        "<b>%{x|%d %b %Y}</b><br>Orders: %{y:,}<br>"
                        "Avg Delivery: %{customdata:.2f} min<extra></extra>"
                    ),
                )
            )
            style_plotly_figure(
                fig_daily,
                title="Daily Order Volume Trend",
                height=355,
                show_legend=False,
                xaxis_title="Order Date",
                yaxis_title="Daily Orders",
            )
            compat_plotly_chart(fig_daily)

    with r2c2:
        with card_container():
            monthly = (
                fdf.groupby(["Order_Month", "Order_Month_Name"], as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
                .sort_values("Order_Month")
            )
            fig_monthly = px.bar(
                monthly,
                x="Order_Month_Name",
                y="Orders",
                color="Order_Month_Name",
                color_discrete_sequence=[COLORS["sky_blue"], COLORS["sapphire"], COLORS["royal_violet"]],
                text="Orders",
            )
            fig_monthly.update_traces(
                texttemplate="%{text:,}",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Orders: %{y:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_monthly,
                title="Monthly Order Trends",
                height=355,
                show_legend=False,
                xaxis_title="Month",
                yaxis_title="Order Count",
            )
            fig_monthly.update_yaxes(range=[0, monthly["Orders"].max() * 1.18])
            compat_plotly_chart(fig_monthly)

    # Row 3: Weekday vs Weekend + Festival vs Non-Festival + City Distribution
    r3c1, r3c2, r3c3 = st.columns([1.15, 0.9, 1], gap="medium")

    with r3c1:
        with card_container():
            dow = (
                fdf[fdf["Day_of_Week"].isin(DAY_ORDER)]
                .groupby(["Day_of_Week", "Day_Type"], as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
            )
            dow["Day_of_Week"] = pd.Categorical(dow["Day_of_Week"], categories=DAY_ORDER, ordered=True)
            dow = dow.sort_values("Day_of_Week")

            fig_dow = px.bar(
                dow,
                x="Day_of_Week",
                y="Orders",
                color="Day_Type",
                color_discrete_map={"Weekday": COLORS["sapphire"], "Weekend": COLORS["champagne_gold"]},
                custom_data=["Avg_Time"],
            )
            fig_dow.update_traces(
                hovertemplate=(
                    "<b>%{x}</b><br>Orders: %{y:,}<br>"
                    "Avg Delivery: %{customdata[0]:.2f} min<extra></extra>"
                )
            )
            style_plotly_figure(
                fig_dow,
                title="Weekday vs Weekend Order Volume",
                height=360,
                show_legend=True,
                xaxis_title="Day of Week",
                yaxis_title="Order Count",
            )
            fig_dow.update_xaxes(tickangle=-25)
            compat_plotly_chart(fig_dow)

    with r3c2:
        with card_container():
            fest_vol = (
                fdf.groupby("Festival_Label", as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
            )
            fig_fv = px.pie(
                fest_vol,
                names="Festival_Label",
                values="Orders",
                hole=0.56,
                color="Festival_Label",
                color_discrete_map={
                    "No": COLORS["turquoise"],
                    "Yes": COLORS["champagne_gold"],
                    "Unknown": COLORS["text_secondary"],
                },
            )
            fig_fv.update_traces(
                textinfo="percent+label",
                marker={"line": {"color": "#FFFFFF", "width": 2}},
                customdata=fest_vol["Avg_Time"].round(2),
                hovertemplate="<b>Festival: %{label}</b><br>Orders: %{value:,}<br>Avg Time: %{customdata} min<extra></extra>",
            )
            style_plotly_figure(fig_fv, title="Festival vs Non-Festival Share", height=360, show_legend=False)
            compat_plotly_chart(fig_fv)

    with r3c3:
        with card_container():
            city_df = (
                fdf.groupby("City_Label", as_index=False)
                .agg(Orders=("ID", "count"), Avg_Time=("Time_taken(min)", "mean"))
                .sort_values("Orders", ascending=True)
            )
            fig_city = px.bar(
                city_df,
                y="City_Label",
                x="Orders",
                orientation="h",
                color="City_Label",
                color_discrete_sequence=[COLORS["royal_violet"], COLORS["sky_blue"], COLORS["sapphire"], COLORS["turquoise"]],
                text="Orders",
            )
            fig_city.update_traces(
                texttemplate="%{text:,}",
                textposition="outside",
                hovertemplate="<b>%{y}</b><br>Orders: %{x:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_city,
                title="City-Wise Order Distribution",
                height=360,
                show_legend=False,
                xaxis_title="Order Count",
                yaxis_title="City Tier",
            )
            fig_city.update_xaxes(range=[0, city_df["Orders"].max() * 1.22])
            compat_plotly_chart(fig_city)

    # Export filtered summary
    render_notice_banner(
        f"Showing {filtered_orders:,} filtered orders. Download the aggregated weekday, city, or raw filtered records below."
    )
    e1, e2, _ = st.columns([0.28, 0.28, 0.44])
    with e1:
        render_chart_download_button(
            daily,
            "filtered_daily_order_trends.csv",
            label="Export Daily Trends (CSV)",
            key="dl_oa_daily",
        )
    with e2:
        export_cols = [
            "ID",
            "Order_Date_dt",
            "Order_Hour",
            "Day_of_Week",
            "Day_Type",
            "City_Label",
            "Order_Category",
            "Festival_Label",
            "Distance_km",
            "Time_taken(min)",
        ]
        render_chart_download_button(
            fdf[export_cols],
            "filtered_orders_dataset.csv",
            label="Export Filtered Orders (CSV)",
            key="dl_oa_orders",
        )
