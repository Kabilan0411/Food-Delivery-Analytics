"""Delivery Person Analytics page examining courier age, ratings, vehicles, and efficiency."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.theme import CHART_PALETTE, COLORS, OCEAN_CONTINUOUS_SCALE, style_plotly_figure
from src.ui_components import (
    card_container,
    compat_plotly_chart,
    render_chart_download_button,
    render_insight_card,
    render_kpi_card,
    render_page_header,
    render_section_header,
)


def render_delivery_person_analytics_page(df: pd.DataFrame) -> None:
    """Render courier age, rating, vehicle, and multi-delivery efficiency analytics."""
    render_page_header(
        eyebrow="Courier Workforce Intelligence",
        title="Delivery Person Analytics",
        subtitle=(
            "Evaluate courier demographics, rating distributions, age-band speed consistency, "
            "vehicle comparisons, and multi-delivery load performance."
        ),
        icon_name="users",
        badges=[
            ("Personal IDs Masked", "teal"),
            ("Actual Validated Records", "sapphire"),
        ],
    )

    valid_age = df.dropna(subset=["Delivery_person_Age", "Time_taken(min)"])
    valid_rate = df.dropna(subset=["Delivery_person_Ratings", "Time_taken(min)"])
    excluded_ratings = int(df["Delivery_person_Ratings"].isna().sum())

    mean_age = float(valid_age["Delivery_person_Age"].mean())
    mean_rating = float(valid_rate["Delivery_person_Ratings"].mean())
    age_corr = float(valid_age["Delivery_person_Age"].corr(valid_age["Time_taken(min)"]))
    rate_corr = float(valid_rate["Delivery_person_Ratings"].corr(valid_rate["Time_taken(min)"]))

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_kpi_card("Average Courier Age", f"{mean_age:.1f} yrs", f"Range: {int(valid_age['Delivery_person_Age'].min())}-{int(valid_age['Delivery_person_Age'].max())} yrs", "users", COLORS["sapphire"])
    with k2:
        render_kpi_card("Average Courier Rating", f"{mean_rating:.2f} / 5.0", f"{excluded_ratings:,} missing/invalid excluded", "star", COLORS["sky_blue"])
    with k3:
        render_kpi_card("Age vs Time Corr.", f"r = {age_corr:.3f}", "Positive age-duration correlation", "activity", COLORS["royal_violet"])
    with k4:
        render_kpi_card("Rating vs Time Corr.", f"r = {rate_corr:.3f}", "Higher ratings align with faster runs", "trending_up", COLORS["turquoise"])

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    # Row 1: Age Distribution & Rating Distribution
    r1c1, r1c2 = st.columns(2, gap="medium")
    with r1c1:
        with card_container():
            fig_age = px.histogram(
                valid_age,
                x="Delivery_person_Age",
                nbins=22,
                color_discrete_sequence=[COLORS["sapphire"]],
            )
            fig_age.update_traces(
                marker_line_color="#FFFFFF",
                marker_line_width=1,
                hovertemplate="Age: %{x}<br>Deliveries: %{y:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_age,
                title="Delivery Person Age Distribution",
                height=355,
                show_legend=False,
                xaxis_title="Courier Age (Years)",
                yaxis_title="Order Count",
            )
            compat_plotly_chart(fig_age)

    with r1c2:
        with card_container():
            fig_rat = px.histogram(
                valid_rate,
                x="Delivery_person_Ratings",
                nbins=25,
                color_discrete_sequence=[COLORS["turquoise"]],
            )
            fig_rat.update_traces(
                marker_line_color="#FFFFFF",
                marker_line_width=1,
                hovertemplate="Rating: %{x}<br>Deliveries: %{y:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_rat,
                title="Delivery Person Rating Distribution (1.0 - 5.0)",
                height=355,
                show_legend=False,
                xaxis_title="Delivery Person Rating",
                yaxis_title="Order Count",
            )
            compat_plotly_chart(fig_rat)

    # Row 2: Delivery Time by Age Group & Rating vs Delivery Time
    r2c1, r2c2 = st.columns(2, gap="medium")
    with r2c1:
        with card_container():
            age_grp = (
                df.dropna(subset=["Age_Group", "Time_taken(min)"])
                .groupby("Age_Group", observed=True, as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Median_Time=("Time_taken(min)", "median"), Orders=("ID", "count"))
            )
            fig_ag = px.bar(
                age_grp,
                x="Age_Group",
                y="Avg_Time",
                color="Age_Group",
                color_discrete_sequence=[COLORS["sky_blue"], COLORS["turquoise"], COLORS["sapphire"], COLORS["royal_violet"], COLORS["deep_ocean"]],
                text=age_grp["Avg_Time"].round(2),
                custom_data=["Median_Time", "Orders"],
            )
            fig_ag.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate=(
                    "<b>Age %{x}</b><br>Mean: %{y:.2f} min<br>"
                    "Median: %{customdata[0]:.1f} min<br>Orders: %{customdata[1]:,}<extra></extra>"
                ),
            )
            style_plotly_figure(
                fig_ag,
                title="Average Delivery Time by Age Group",
                height=360,
                show_legend=False,
                xaxis_title="Delivery Person Age Group",
                yaxis_title="Average Delivery Time (Minutes)",
            )
            fig_ag.update_yaxes(range=[0, age_grp["Avg_Time"].max() * 1.18])
            compat_plotly_chart(fig_ag)

    with r2c2:
        with card_container():
            rate_df = valid_rate.copy()
            rate_df["Rating_Band"] = pd.cut(
                rate_df["Delivery_person_Ratings"],
                bins=[0, 3.5, 4.0, 4.5, 4.8, 5.01],
                labels=["<= 3.5", "3.6 - 4.0", "4.1 - 4.5", "4.6 - 4.8", "4.9 - 5.0"],
            )
            rband = (
                rate_df.groupby("Rating_Band", observed=True, as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"), Orders=("ID", "count"))
            )
            fig_rb = px.line(
                rband,
                x="Rating_Band",
                y="Avg_Time",
                markers=True,
                text=rband["Avg_Time"].round(2),
            )
            fig_rb.update_traces(
                line={"color": COLORS["royal_violet"], "width": 3},
                marker={"size": 10, "color": COLORS["champagne_gold"], "line": {"width": 2, "color": "#FFFFFF"}},
                textposition="top center",
                customdata=rband["Orders"],
                hovertemplate="<b>Rating %{x}</b><br>Avg Delivery: %{y:.2f} min<br>Orders: %{customdata:,}<extra></extra>",
            )
            style_plotly_figure(
                fig_rb,
                title="Rating Band vs Average Delivery Time",
                height=360,
                show_legend=False,
                xaxis_title="Courier Rating Band",
                yaxis_title="Average Delivery Time (Minutes)",
            )
            fig_rb.update_yaxes(range=[rband["Avg_Time"].min() * 0.85, rband["Avg_Time"].max() * 1.12])
            compat_plotly_chart(fig_rb)

    # Row 3: Vehicle Performance Comparison & Multiple Deliveries Analysis
    r3c1, r3c2 = st.columns([1.15, 0.95], gap="medium")
    with r3c1:
        with card_container():
            veh_pivot = (
                df.dropna(subset=["Vehicle_condition", "Time_taken(min)"])
                .assign(Cond=lambda d: "Cond. " + d["Vehicle_condition"].astype(int).astype(str))
                .groupby(["Vehicle_Label", "Cond"], as_index=False)
                .agg(Avg_Time=("Time_taken(min)", "mean"))
                .pivot(index="Vehicle_Label", columns="Cond", values="Avg_Time")
                .round(2)
            )
            fig_vp = px.imshow(
                veh_pivot,
                text_auto=".2f",
                color_continuous_scale=OCEAN_CONTINUOUS_SCALE,
                aspect="auto",
            )
            style_plotly_figure(
                fig_vp,
                title="Vehicle Type x Condition Avg Delivery Time (min)",
                height=360,
                show_legend=False,
                xaxis_title="Vehicle Condition",
                yaxis_title="Vehicle Type",
            )
            fig_vp.update_yaxes(showgrid=False)
            compat_plotly_chart(fig_vp)

    with r3c2:
        with card_container():
            multi_df = (
                df.dropna(subset=["multiple_deliveries", "Time_taken(min)"])
                .assign(Multi=lambda d: d["multiple_deliveries"].astype(int).astype(str))
                .groupby("Multi", as_index=False)
                .agg(
                    Avg_Time=("Time_taken(min)", "mean"),
                    Median_Time=("Time_taken(min)", "median"),
                    Orders=("ID", "count"),
                )
                .sort_values("Multi")
            )
            fig_md = px.bar(
                multi_df,
                x="Multi",
                y="Avg_Time",
                color="Multi",
                color_discrete_sequence=[COLORS["turquoise"], COLORS["sapphire"], COLORS["champagne_gold"], COLORS["error"]],
                text=multi_df["Avg_Time"].round(2),
                custom_data=["Median_Time", "Orders"],
            )
            fig_md.update_traces(
                texttemplate="%{text:.2f} m",
                textposition="outside",
                hovertemplate=(
                    "<b>%{x} Extra Deliveries</b><br>Avg: %{y:.2f} min<br>"
                    "Median: %{customdata[0]:.1f} min<br>Orders: %{customdata[1]:,}<extra></extra>"
                ),
            )
            style_plotly_figure(
                fig_md,
                title="Multiple Deliveries Load vs Delivery Time",
                height=360,
                show_legend=False,
                xaxis_title="Number of Additional Deliveries",
                yaxis_title="Average Delivery Time (Minutes)",
            )
            fig_md.update_yaxes(range=[0, multi_df["Avg_Time"].max() * 1.18])
            compat_plotly_chart(fig_md)

    # Efficiency Insights
    render_section_header(
        "Delivery Efficiency Insights",
        "Key courier performance relationships observed in the dataset",
        icon_name="award",
    )

    top_rate_avg = float(valid_rate.loc[valid_rate["Delivery_person_Ratings"] >= 4.9, "Time_taken(min)"].mean())
    low_rate_avg = float(valid_rate.loc[valid_rate["Delivery_person_Ratings"] <= 4.0, "Time_taken(min)"].mean())
    young_avg = float(df.loc[df["Age_Group"] == "15-24", "Time_taken(min)"].mean())
    senior_avg = float(df.loc[df["Age_Group"] == "35-39", "Time_taken(min)"].mean())
    scooter_avg = float(df.loc[df["Vehicle_Label"] == "Scooter", "Time_taken(min)"].mean())
    moto_avg = float(df.loc[df["Vehicle_Label"] == "Motorcycle", "Time_taken(min)"].mean())

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        render_insight_card(
            "Ratings & Speed Alignment",
            f"Top-rated deliveries (4.9-5.0) averaged {top_rate_avg:.2f} min compared with {low_rate_avg:.2f} min for ratings <= 4.0.",
            icon_name="star",
            accent_color=COLORS["turquoise"],
        )
    with c2:
        render_insight_card(
            "Age Band Variance",
            f"Couriers aged 15-24 averaged {young_avg:.2f} min compared with {senior_avg:.2f} min in the 35-39 age group.",
            icon_name="users",
            accent_color=COLORS["sapphire"],
        )
    with c3:
        render_insight_card(
            "Vehicle Fleet Efficiency",
            f"Scooters averaged {scooter_avg:.2f} min across {int((df['Vehicle_Label'] == 'Scooter').sum()):,} runs versus {moto_avg:.2f} min for motorcycles.",
            icon_name="zap",
            accent_color=COLORS["royal_violet"],
        )

    render_chart_download_button(
        age_grp,
        "delivery_person_age_group_stats.csv",
        label="Download Age Group Summary (CSV)",
        key="dl_dp_age",
    )
