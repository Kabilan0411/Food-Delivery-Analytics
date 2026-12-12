"""Delivery Analytics page covering operational delay drivers and correlations."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.theme import CHART_PALETTE, COLORS, DIVERGING_OCEAN_SCALE, style_plotly_figure
from src.ui_components import (
    card_container,
    compat_plotly_chart,
    render_chart_download_button,
    render_kpi_card,
    render_notice_banner,
    render_page_header,
)


def render_delivery_analytics_page(df: pd.DataFrame) -> None:
    """Render comprehensive operational delivery analytics from actual data."""
    render_page_header(
        eyebrow="Operational Delay Diagnostics",
        title="Delivery Analytics",
        subtitle=(
            "Analyze how traffic congestion, weather conditions, straight-line distance, "
            "vehicle specifications, batched deliveries, and festivals drive delivery times."
        ),
        icon_name="truck",
        badges=[
            ("Haversine Distance Cleansed", "sapphire"),
            ("Correlation Analysis", "teal"),
        ],
    )

    invalid_dist_count = int((~df["Is_Valid_Distance"]).sum())
    valid_dist_df = df.dropna(subset=["Distance_km", "Time_taken(min)"]).copy()
    dist_corr = float(valid_dist_df["Distance_km"].corr(valid_dist_df["Time_taken(min)"]))

    render_notice_banner(
        f"Geographical Distance Note: `Distance_km` is computed as straight-line Haversine distance "
        f"between restaurant and drop-off coordinates rather than actual road-network distance. "
        f"Following `clean_model_features()`, {invalid_dist_count:,} records with unrealistic distances "
        f"(outside 0-100 km) are excluded from distance calculations."
    )

    # Top KPI summary
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        jam_mean = float(df.loc[df["Traffic_Label"] == "Jam", "Time_taken(min)"].mean())
        render_kpi_card("Jam Traffic Mean", f"{jam_mean:.2f} min", "Highest traffic delay tier", "alert_triangle", COLORS["error"])
    with k2:
        sunny_mean = float(df.loc[df["Weather_Label"] == "Sunny", "Time_taken(min)"].mean())
        render_kpi_card("Sunny Weather Mean", f"{sunny_mean:.2f} min", "Fastest weather baseline", "activity", COLORS["turquoise"])
    with k3:
        render_kpi_card("Distance Correlation", f"r = {dist_corr:.3f}", f"Across {len(valid_dist_df):,} valid trips", "compass", COLORS["sapphire"])
    with k4:
        fest_mean = float(df.loc[df["Festival_Label"] == "Yes", "Time_taken(min)"].mean())
        render_kpi_card("Festival Mean Time", f"{fest_mean:.2f} min", "Compared with 25.98m regular", "flame", COLORS["champagne_gold"])

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    # Row 1: Traffic vs Delivery Time + Weather vs Delivery Time
    r1c1, r1c2 = st.columns(2, gap="medium")
    with r1c1:
        with card_container():
            traffic_order = ["Low", "Medium", "High", "Jam"]
            t_df = df[df["Traffic_Label"].isin(traffic_order)].copy()
            t_df["Traffic_Label"] = pd.Categorical(t_df["Traffic_Label"], categories=traffic_order, ordered=True)
            t_df = t_df.sort_values("Traffic_Label")
            fig_t = px.box(
                t_df,
                x="Traffic_Label",
                y="Time_taken(min)",
                color="Traffic_Label",
                color_discrete_map={
                    "Low": COLORS["turquoise"],
                    "Medium": COLORS["sky_blue"],
                    "High": COLORS["champagne_gold"],
                    "Jam": COLORS["error"],
                },
            )
            style_plotly_figure(
                fig_t,
                title="Traffic Density vs Delivery Time",
                height=370,
                show_legend=False,
                xaxis_title="Road Traffic Density",
                yaxis_title="Delivery Time (Minutes)",
            )
            compat_plotly_chart(fig_t)

    with r1c2:
        with card_container():
            w_stats = (
                df[df["Weather_Label"] != "Unknown"]
                .groupby("Weather_Label", as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Median_Time=("Time_taken(min)", "median"), Orders=("ID", "count"))
                .sort_values("Avg_Time", ascending=True)
            )
            fig_w = px.bar(
                w_stats,
                x="Avg_Time",
                y="Weather_Label",
                orientation="h",
                color="Avg_Time",
                color_continuous_scale=["#19B6AC", "#1976B5", "#102F46"],
                text=w_stats["Avg_Time"].round(2),
                custom_data=["Median_Time", "Orders"],
            )
            fig_w.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate=(
                    "<b>%{y}</b><br>Avg Delivery: %{x:.2f} min<br>"
                    "Median: %{customdata[0]:.1f} min<br>Orders: %{customdata[1]:,}<extra></extra>"
                ),
            )
            style_plotly_figure(
                fig_w,
                title="Weather Conditions vs Average Delivery Time",
                height=370,
                show_legend=False,
                xaxis_title="Average Delivery Time (Minutes)",
                yaxis_title="Weather Condition",
            )
            fig_w.update_layout(coloraxis_showscale=False)
            fig_w.update_xaxes(range=[0, w_stats["Avg_Time"].max() * 1.18])
            compat_plotly_chart(fig_w)

    # Row 2: Distance vs Delivery Time (Scatter + Distance Bands)
    r2c1, r2c2 = st.columns([1.15, 0.95], gap="medium")
    with r2c1:
        with card_container():
            sample_n = min(3500, len(valid_dist_df))
            sample_df = valid_dist_df.sample(n=sample_n, random_state=42)
            fig_scatter = px.scatter(
                sample_df,
                x="Distance_km",
                y="Time_taken(min)",
                color="Traffic_Label",
                opacity=0.55,
                color_discrete_map={
                    "Low": COLORS["turquoise"],
                    "Medium": COLORS["sky_blue"],
                    "High": COLORS["champagne_gold"],
                    "Jam": COLORS["error"],
                    "Unknown": COLORS["text_secondary"],
                },
            )
            style_plotly_figure(
                fig_scatter,
                title=f"Distance vs Delivery Time (Sample n={sample_n:,}, Full r={dist_corr:.3f})",
                height=375,
                show_legend=True,
                xaxis_title="Straight-Line Haversine Distance (km)",
                yaxis_title="Delivery Time (Minutes)",
            )
            compat_plotly_chart(fig_scatter)

    with r2c2:
        with card_container():
            d_cat = (
                valid_dist_df.groupby("Distance_Category", observed=True, as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Orders=("ID", "count"))
            )
            fig_dcat = px.bar(
                d_cat,
                x="Distance_Category",
                y="Avg_Time",
                color="Distance_Category",
                color_discrete_sequence=[COLORS["sky_blue"], COLORS["turquoise"], COLORS["sapphire"], COLORS["deep_ocean"]],
                text=d_cat["Avg_Time"].round(2),
                custom_data=["Orders"],
            )
            fig_dcat.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Avg Delivery: %{y:.2f} min<br>Orders: %{customdata[0]:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_dcat,
                title="Average Delivery Time by Distance Band",
                height=375,
                show_legend=False,
                xaxis_title="Distance Category",
                yaxis_title="Average Delivery Time (min)",
            )
            fig_dcat.update_yaxes(range=[0, d_cat["Avg_Time"].max() * 1.18])
            compat_plotly_chart(fig_dcat)

    # Row 3: Vehicle Type, Vehicle Condition, Multiple Deliveries
    r3c1, r3c2, r3c3 = st.columns(3, gap="medium")
    with r3c1:
        with card_container():
            vtype = (
                df.groupby("Vehicle_Label", as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Orders=("ID", "count"))
                .sort_values("Avg_Time", ascending=False)
            )
            fig_vt = px.bar(
                vtype,
                x="Vehicle_Label",
                y="Avg_Time",
                color="Vehicle_Label",
                color_discrete_sequence=CHART_PALETTE[:4],
                text=vtype["Avg_Time"].round(2),
                custom_data=["Orders"],
            )
            fig_vt.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Avg Delivery: %{y:.2f} min<br>Orders: %{customdata[0]:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_vt,
                title="Vehicle Type Performance",
                height=345,
                show_legend=False,
                xaxis_title="Vehicle Type",
                yaxis_title="Avg Delivery Time (min)",
            )
            fig_vt.update_yaxes(range=[0, vtype["Avg_Time"].max() * 1.18])
            compat_plotly_chart(fig_vt)

    with r3c2:
        with card_container():
            vcond = (
                df.dropna(subset=["Vehicle_condition"])
                .assign(Condition=lambda d: "Condition " + d["Vehicle_condition"].astype(int).astype(str))
                .groupby(["Vehicle_condition", "Condition"], as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Orders=("ID", "count"))
                .sort_values("Vehicle_condition")
            )
            fig_vc = px.bar(
                vcond,
                x="Condition",
                y="Avg_Time",
                color="Condition",
                color_discrete_sequence=[COLORS["error"], COLORS["turquoise"], COLORS["sapphire"], COLORS["champagne_gold"]],
                text=vcond["Avg_Time"].round(2),
                custom_data=["Orders"],
            )
            fig_vc.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Avg Delivery: %{y:.2f} min<br>Orders: %{customdata[0]:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_vc,
                title="Vehicle Condition Analysis",
                height=345,
                show_legend=False,
                xaxis_title="Vehicle Condition Rating (0-3)",
                yaxis_title="Avg Delivery Time (min)",
            )
            fig_vc.update_yaxes(range=[0, vcond["Avg_Time"].max() * 1.18])
            compat_plotly_chart(fig_vc)

    with r3c3:
        with card_container():
            mult = (
                df.dropna(subset=["multiple_deliveries"])
                .assign(Batches=lambda d: d["multiple_deliveries"].astype(int).astype(str) + " Extra")
                .groupby(["multiple_deliveries", "Batches"], as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Orders=("ID", "count"))
                .sort_values("multiple_deliveries")
            )
            fig_m = px.bar(
                mult,
                x="Batches",
                y="Avg_Time",
                color="Batches",
                color_discrete_sequence=[COLORS["turquoise"], COLORS["sapphire"], COLORS["champagne_gold"], COLORS["error"]],
                text=mult["Avg_Time"].round(2),
                custom_data=["Orders"],
            )
            fig_m.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Avg Delivery: %{y:.2f} min<br>Orders: %{customdata[0]:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_m,
                title="Multiple Deliveries Impact",
                height=345,
                show_legend=False,
                xaxis_title="Additional Deliveries",
                yaxis_title="Avg Delivery Time (min)",
            )
            fig_m.update_yaxes(range=[0, mult["Avg_Time"].max() * 1.18])
            compat_plotly_chart(fig_m)

    # Row 4: Festival Performance + Delivery Time Distribution + Correlation Heatmap
    r4c1, r4c2 = st.columns([0.95, 1.2], gap="medium")
    with r4c1:
        with card_container():
            fest_box = df[df["Festival_Label"].isin(["No", "Yes"])].copy()
            fig_fb = px.box(
                fest_box,
                x="Festival_Label",
                y="Time_taken(min)",
                color="Festival_Label",
                color_discrete_map={"No": COLORS["sapphire"], "Yes": COLORS["champagne_gold"]},
            )
            style_plotly_figure(
                fig_fb,
                title="Festival vs Non-Festival Delivery Distribution",
                height=370,
                show_legend=False,
                xaxis_title="Festival Order",
                yaxis_title="Delivery Time (Minutes)",
            )
            compat_plotly_chart(fig_fb)

    with r4c2:
        with card_container():
            corr_cols = [
                "Delivery_person_Age",
                "Delivery_person_Ratings",
                "Distance_km",
                "Vehicle_condition",
                "multiple_deliveries",
                "Order_Hour",
                "Time_taken(min)",
            ]
            corr_labels = [
                "Age",
                "Ratings",
                "Distance (km)",
                "Vehicle Cond.",
                "Multi-Deliv.",
                "Order Hour",
                "Time Taken",
            ]
            corr_mat = df[corr_cols].corr().round(2)
            fig_heat = go.Figure(
                data=go.Heatmap(
                    z=corr_mat.values,
                    x=corr_labels,
                    y=corr_labels,
                    colorscale=DIVERGING_OCEAN_SCALE,
                    zmin=-1,
                    zmax=1,
                    text=corr_mat.values,
                    texttemplate="%{text:.2f}",
                    hovertemplate="%{y} vs %{x}: %{z:.2f}<extra></extra>",
                )
            )
            style_plotly_figure(
                fig_heat,
                title="Numerical Feature Correlation Heatmap",
                height=370,
                show_legend=False,
            )
            fig_heat.update_yaxes(showgrid=False, autorange="reversed")
            compat_plotly_chart(fig_heat)

    # Export aggregated traffic/weather summary
    export_summary = (
        df.groupby(["Traffic_Label", "Weather_Label"], as_index=False)
        .agg(Orders=("ID", "count"), Avg_Delivery_Min=("Time_taken(min)", "mean"), Median_Delivery_Min=("Time_taken(min)", "median"))
        .round(2)
    )
    render_chart_download_button(
        export_summary,
        "delivery_traffic_weather_summary.csv",
        label="Download Traffic & Weather Summary (CSV)",
        key="dl_da_summary",
    )
