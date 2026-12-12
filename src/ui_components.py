"""Reusable Luxury Ocean UI rendering components with Streamlit 1.23+ compatibility."""

from __future__ import annotations

import html
import inspect
from typing import Any, Callable, Iterable, Optional, Tuple
import pandas as pd
import streamlit as st

from src.theme import COLORS, hex_to_rgba, lucide_svg

_BUTTON_PARAMS = inspect.signature(st.button).parameters
_DOWNLOAD_PARAMS = inspect.signature(st.download_button).parameters
_CONTAINER_PARAMS = inspect.signature(st.container).parameters
_PLOTLY_PARAMS = inspect.signature(st.plotly_chart).parameters
_DATAFRAME_PARAMS = inspect.signature(st.dataframe).parameters

SUPPORTS_BUTTON_ICON = "icon" in _BUTTON_PARAMS
SUPPORTS_DOWNLOAD_ICON = "icon" in _DOWNLOAD_PARAMS
SUPPORTS_CONTAINER_BORDER = "border" in _CONTAINER_PARAMS
SUPPORTS_BUTTON_WIDTH = "width" in _BUTTON_PARAMS
SUPPORTS_PLOTLY_WIDTH = "width" in _PLOTLY_PARAMS
SUPPORTS_DATAFRAME_STR_WIDTH = SUPPORTS_BUTTON_WIDTH


def rerun_app() -> None:
    """Trigger a Streamlit rerun across both older (1.23) and newer (1.27+) versions."""
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def card_container():
    """Return a bordered card container when supported, falling back cleanly on Streamlit 1.23."""
    if SUPPORTS_CONTAINER_BORDER:
        return st.container(border=True)
    return st.container()


def compat_button(
    label: str,
    *,
    key: Optional[str] = None,
    type: str = "secondary",
    icon: Optional[str] = None,
    on_click: Optional[Callable[..., Any]] = None,
    use_container_width: bool = True,
) -> bool:
    """Render st.button safely across Streamlit 1.23 and 1.67."""
    kwargs: dict[str, Any] = {
        "key": key,
        "type": type,
    }
    if SUPPORTS_BUTTON_WIDTH:
        kwargs["width"] = "stretch" if use_container_width else "content"
    else:
        kwargs["use_container_width"] = use_container_width
    if on_click is not None:
        kwargs["on_click"] = on_click
    if icon and SUPPORTS_BUTTON_ICON:
        kwargs["icon"] = icon
    return st.button(label, **kwargs)


def compat_plotly_chart(fig: Any) -> None:
    """Render a Plotly chart cleanly across Streamlit 1.23 and 1.67."""
    kwargs: dict[str, Any] = {
        "theme": None,
        "config": {"displayModeBar": True, "displaylogo": False},
    }
    if SUPPORTS_PLOTLY_WIDTH:
        kwargs["width"] = "stretch"
    else:
        kwargs["use_container_width"] = True
    st.plotly_chart(fig, **kwargs)


def compat_dataframe(
    data: pd.DataFrame,
    *,
    column_config: Optional[dict[str, Any]] = None,
    hide_index: bool = True,
) -> None:
    """Render a dataframe cleanly across Streamlit 1.23 and 1.67."""
    kwargs: dict[str, Any] = {
        "hide_index": hide_index,
    }
    if SUPPORTS_DATAFRAME_STR_WIDTH:
        kwargs["width"] = "stretch"
    else:
        kwargs["use_container_width"] = True
    if column_config is not None:
        kwargs["column_config"] = column_config
    st.dataframe(data, **kwargs)


def render_page_header(
    title: str,
    subtitle: str,
    eyebrow: str,
    icon_name: str,
    badges: Optional[Iterable[Tuple[str, str]]] = None,
) -> None:
    """Render the top enterprise SaaS page header with Lucide icon and status badges."""
    badge_html = ""
    if badges:
        items = []
        for label, variant in badges:
            cls = f"fi-badge fi-badge-{variant}" if variant in {"gold", "teal", "sapphire"} else "fi-badge"
            items.append(f'<span class="{cls}">{html.escape(label)}</span>')
        badge_html = f'<div class="fi-header-badges">{"".join(items)}</div>'

    markup = f"""
    <div class="fi-page-header">
        <div class="fi-header-left">
            <div class="fi-header-icon-wrap">
                {lucide_svg(icon_name, size=22, color=COLORS["sapphire"])}
            </div>
            <div>
                <div class="fi-header-eyebrow">{html.escape(eyebrow)}</div>
                <h1 class="fi-serif-title">{html.escape(title)}</h1>
                <div class="fi-header-subtitle">{html.escape(subtitle)}</div>
            </div>
        </div>
        {badge_html}
    </div>
    """
    st.markdown(markup, unsafe_allow_html=True)


def render_kpi_card(
    label: str,
    value: str,
    subtext: str,
    icon_name: str,
    accent_color: str,
) -> None:
    """Render a white KPI card with top color accent and tinted Lucide icon container."""
    icon_bg = hex_to_rgba(accent_color, 0.12)
    icon_border = hex_to_rgba(accent_color, 0.25)
    markup = f"""
    <div class="fi-kpi-card">
        <div class="fi-kpi-top-bar" style="background:{accent_color};"></div>
        <div class="fi-kpi-row">
            <div>
                <div class="fi-kpi-label">{html.escape(label)}</div>
                <div class="fi-kpi-value">{html.escape(value)}</div>
            </div>
            <div class="fi-kpi-icon" style="background:{icon_bg};border:1px solid {icon_border};">
                {lucide_svg(icon_name, size=20, color=accent_color)}
            </div>
        </div>
        <div class="fi-kpi-sub">{html.escape(subtext)}</div>
    </div>
    """
    st.markdown(markup, unsafe_allow_html=True)


def render_section_header(title: str, subtitle: str = "", icon_name: str = "bar_chart") -> None:
    """Render a crisp section header with Lucide icon."""
    sub_html = f'<p class="fi-section-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    markup = f"""
    <div class="fi-section-head">
        <div class="fi-section-title-wrap">
            <div class="fi-section-icon">
                {lucide_svg(icon_name, size=16, color=COLORS["sapphire"])}
            </div>
            <div>
                <h3 class="fi-section-title">{html.escape(title)}</h3>
                {sub_html}
            </div>
        </div>
    </div>
    """
    st.markdown(markup, unsafe_allow_html=True)


def render_insight_card(title: str, body: str, icon_name: str = "trending_up", accent_color: str = COLORS["sapphire"]) -> None:
    """Render a structured data-driven business insight card."""
    markup = f"""
    <div class="fi-insight-card" style="border-left-color:{accent_color};">
        <div class="fi-insight-head">
            {lucide_svg(icon_name, size=16, color=accent_color)}
            <span>{html.escape(title)}</span>
        </div>
        <div class="fi-insight-body">{html.escape(body)}</div>
    </div>
    """
    st.markdown(markup, unsafe_allow_html=True)


def render_notice_banner(text: str, icon_name: str = "info") -> None:
    """Render a clean informational notice banner."""
    markup = f"""
    <div class="fi-notice-banner">
        <div style="margin-top:1px;color:{COLORS['sapphire']};">
            {lucide_svg(icon_name, size=18, color=COLORS["sapphire"])}
        </div>
        <div>{html.escape(text)}</div>
    </div>
    """
    st.markdown(markup, unsafe_allow_html=True)


def render_chart_download_button(
    df: pd.DataFrame,
    filename: str,
    label: str = "Download Data (CSV)",
    key: Optional[str] = None,
) -> None:
    """Provide a clean CSV download button compatible across Streamlit versions."""
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    kwargs: dict[str, Any] = {
        "label": label,
        "data": csv_bytes,
        "file_name": filename,
        "mime": "text/csv",
        "key": key,
    }
    if SUPPORTS_DOWNLOAD_ICON:
        kwargs["icon"] = ":material/download:"
    st.download_button(**kwargs)
