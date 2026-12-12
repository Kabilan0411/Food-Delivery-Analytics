"""Luxury Ocean design system, official Lucide SVG icons, CSS, and Plotly styling."""

from __future__ import annotations

from typing import Optional
import plotly.graph_objects as go
import streamlit as st

# Luxury Ocean Color System
COLORS = {
    "deep_ocean": "#102F46",
    "sapphire": "#1976B5",
    "turquoise": "#19B6AC",
    "champagne_gold": "#D4AD72",
    "royal_violet": "#9075D5",
    "sky_blue": "#62C6E8",
    "ocean_mist": "#EFF7FA",
    "pure_white": "#FFFFFF",
    "text_primary": "#102F46",
    "text_secondary": "#64748B",
    "border": "#DCE8EF",
    "success": "#0F766E",
    "warning": "#B7791F",
    "error": "#DC5265",
}

CHART_PALETTE = [
    "#1976B5",  # Sapphire Blue
    "#19B6AC",  # Turquoise
    "#D4AD72",  # Champagne Gold
    "#9075D5",  # Royal Violet
    "#62C6E8",  # Sky Blue
    "#102F46",  # Deep Ocean
    "#DC5265",  # Coral Error
]

OCEAN_CONTINUOUS_SCALE = [
    [0.0, "#EFF7FA"],
    [0.25, "#62C6E8"],
    [0.55, "#19B6AC"],
    [0.80, "#1976B5"],
    [1.0, "#102F46"],
]

DIVERGING_OCEAN_SCALE = [
    [0.0, "#DC5265"],
    [0.5, "#EFF7FA"],
    [1.0, "#1976B5"],
]

# Official Lucide outline SVG inner paths (24x24 viewBox)
_LUCIDE_PATHS = {
    "package": (
        '<path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/>'
        '<path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>'
    ),
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "flame": (
        '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 '
        '.5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>'
    ),
    "sparkles": (
        '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
        '<path d="M20 3v4"/><path d="M22 5h-4"/><path d="M4 17v2"/><path d="M5 18H3"/>'
    ),
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "map_pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "truck": (
        '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/>'
        '<path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/>'
        '<circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>'
    ),
    "users": (
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
    ),
    "cpu": (
        '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/>'
        '<path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/>'
        '<path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>'
    ),
    "file_spreadsheet": (
        '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
        '<path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M8 13h2"/><path d="M14 13h2"/>'
        '<path d="M8 17h2"/><path d="M14 17h2"/>'
    ),
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "trending_up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "alert_triangle": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "check_circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "award": '<path d="m15.477 12.89 1.515 8.526a.5.5 0 0 1-.81.47l-3.58-2.687a1 1 0 0 0-1.197 0l-3.586 2.686a.5.5 0 0 1-.81-.469l1.514-8.526"/><circle cx="12" cy="8" r="6"/>',
    "sliders": '<line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="2" x2="6" y1="14" y2="14"/><line x1="10" x2="14" y1="8" y2="8"/><line x1="18" x2="22" y1="16" y2="16"/>',
    "filter": '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>',
    "calendar": '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
    "bar_chart": '<line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/>',
    "shield_check": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1Z"/><path d="m9 12 2 2 4-4"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "arrow_down": '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    "arrow_up": '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
}


def lucide_svg(name: str, size: int = 20, color: str = "currentColor", stroke_width: float = 1.9) -> str:
    """Return an inline official Lucide outline SVG string."""
    paths = _LUCIDE_PATHS.get(name, _LUCIDE_PATHS["activity"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true" style="display:block;flex-shrink:0;">{paths}</svg>'
    )


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    """Convert hex color (#RRGGBB) to rgba CSS string."""
    cleaned = hex_color.lstrip("#")
    r, g, b = int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def inject_luxury_ocean_css() -> None:
    """Inject global Luxury Ocean design system styles into Streamlit."""
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

    :root {
        --fi-deep-ocean: #102F46;
        --fi-sapphire: #1976B5;
        --fi-turquoise: #19B6AC;
        --fi-gold: #D4AD72;
        --fi-violet: #9075D5;
        --fi-sky: #62C6E8;
        --fi-mist: #EFF7FA;
        --fi-white: #FFFFFF;
        --fi-text: #102F46;
        --fi-muted: #64748B;
        --fi-border: #DCE8EF;
        --fi-success: #0F766E;
        --fi-warning: #B7791F;
        --fi-error: #DC5265;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Manrope', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        color: var(--fi-text);
    }

    .stApp {
        background-color: var(--fi-mist) !important;
    }

    /* Hide non-essential deploy chrome while keeping sidebar toggle fully accessible */
    .stDeployButton, [data-testid="stToolbar"] > div > div > button[kind="headerNoPadding"] {
        display: none;
    }
    header[data-testid="stHeader"] {
        background: rgba(239, 247, 250, 0.85) !important;
        backdrop-filter: blur(8px);
        border-bottom: 1px solid rgba(220, 232, 239, 0.65);
    }

    .main .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 1480px !important;
    }

    /* ==================== DEEP OCEAN SIDEBAR ==================== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102F46 0%, #0B2233 100%) !important;
        border-right: 1px solid rgba(98, 198, 232, 0.16) !important;
    }

    section[data-testid="stSidebar"] > div:first-child {
        padding-top: 1.1rem !important;
    }

    section[data-testid="stSidebar"] * {
        color: #E5F0F7;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(220, 232, 239, 0.14) !important;
        margin: 0.75rem 0 !important;
    }

    /* Sidebar Navigation Buttons */
    section[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        justify-content: flex-start !important;
        text-align: left !important;
        border-radius: 10px !important;
        padding: 0.56rem 0.85rem !important;
        font-size: 0.89rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.01em !important;
        transition: all 0.18s ease !important;
        margin-bottom: 0.15rem !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        color: #C7DCE9 !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background: rgba(98, 198, 232, 0.14) !important;
        border-color: rgba(98, 198, 232, 0.35) !important;
        color: #FFFFFF !important;
        transform: translateX(2px);
    }

    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #1976B5 0%, #1F87CA 100%) !important;
        border: 1px solid rgba(98, 198, 232, 0.45) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 6px 18px rgba(25, 118, 181, 0.38) !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #1A7EC2 0%, #2392D8 100%) !important;
    }

    section[data-testid="stSidebar"] .stButton > button span[data-testid="stIconMaterial"] {
        font-size: 1.12rem !important;
        margin-right: 0.25rem !important;
    }

    /* Brand Block in Sidebar */
    .fi-brand-box {
        padding: 0.45rem 0.25rem 0.65rem 0.25rem;
    }
    .fi-brand-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(25, 182, 172, 0.16);
        border: 1px solid rgba(25, 182, 172, 0.4);
        color: #62C6E8 !important;
        font-size: 0.66rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        padding: 0.2rem 0.55rem;
        border-radius: 999px;
        margin-bottom: 0.55rem;
    }
    .fi-brand-title {
        font-family: 'Playfair Display', Georgia, serif !important;
        font-size: 1.52rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: #FFFFFF !important;
        line-height: 1.15;
        margin: 0;
    }
    .fi-brand-title span {
        color: #D4AD72 !important;
    }
    .fi-brand-tagline {
        font-size: 0.76rem;
        color: #9FB9CC !important;
        margin-top: 0.25rem;
        line-height: 1.35;
    }

    .fi-nav-section-label {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: #7FA3BD !important;
        margin: 0.35rem 0 0.45rem 0.15rem;
    }

    .fi-sidebar-footer {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(220, 232, 239, 0.12);
        border-radius: 12px;
        padding: 0.75rem 0.85rem;
        margin-top: 0.35rem;
    }
    .fi-sidebar-footer-title {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #D4AD72 !important;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .fi-sidebar-footer-name {
        font-size: 0.88rem;
        font-weight: 700;
        color: #FFFFFF !important;
    }
    .fi-sidebar-footer-sub {
        font-size: 0.74rem;
        color: #9FB9CC !important;
        margin-top: 0.12rem;
    }

    /* ==================== TOP ENTERPRISE HEADER ==================== */
    .fi-page-header {
        background: #FFFFFF;
        border: 1px solid #DCE8EF;
        border-top: 3px solid #1976B5;
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.15rem;
        box-shadow: 0 6px 24px -6px rgba(16, 47, 70, 0.07);
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
    }
    .fi-header-left {
        display: flex;
        align-items: flex-start;
        gap: 0.95rem;
    }
    .fi-header-icon-wrap {
        width: 46px;
        height: 46px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, rgba(25, 118, 181, 0.12), rgba(25, 182, 172, 0.12));
        border: 1px solid rgba(25, 118, 181, 0.2);
        color: #1976B5;
        flex-shrink: 0;
    }
    .fi-header-eyebrow {
        font-size: 0.71rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.11em;
        color: #1976B5;
        margin-bottom: 0.18rem;
    }
    .fi-serif-title {
        font-family: 'Playfair Display', Georgia, serif !important;
        font-size: 1.65rem;
        font-weight: 700;
        color: #102F46;
        line-height: 1.18;
        margin: 0;
    }
    .fi-header-subtitle {
        font-size: 0.89rem;
        color: #64748B;
        margin-top: 0.25rem;
        line-height: 1.4;
    }
    .fi-header-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        align-items: center;
    }
    .fi-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.34rem 0.75rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        border: 1px solid #DCE8EF;
        background: #F7FBFD;
        color: #102F46;
        white-space: nowrap;
    }
    .fi-badge-gold {
        background: rgba(212, 173, 114, 0.14);
        border-color: rgba(212, 173, 114, 0.45);
        color: #8A6525;
    }
    .fi-badge-teal {
        background: rgba(25, 182, 172, 0.12);
        border-color: rgba(25, 182, 172, 0.38);
        color: #0F766E;
    }
    .fi-badge-sapphire {
        background: rgba(25, 118, 181, 0.1);
        border-color: rgba(25, 118, 181, 0.3);
        color: #1976B5;
    }

    /* ==================== KPI CARDS ==================== */
    .fi-kpi-card {
        background: #FFFFFF;
        border: 1px solid #DCE8EF;
        border-radius: 14px;
        padding: 1.05rem 1.15rem 1rem 1.15rem;
        box-shadow: 0 4px 18px -4px rgba(16, 47, 70, 0.06);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        position: relative;
        overflow: hidden;
        height: 100%;
    }
    .fi-kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 26px -6px rgba(16, 47, 70, 0.11);
    }
    .fi-kpi-top-bar {
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3.5px;
    }
    .fi-kpi-row {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 0.75rem;
    }
    .fi-kpi-label {
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #64748B;
        margin-bottom: 0.35rem;
    }
    .fi-kpi-value {
        font-size: 1.58rem;
        font-weight: 800;
        color: #102F46;
        letter-spacing: -0.02em;
        line-height: 1.15;
        font-variant-numeric: tabular-nums;
    }
    .fi-kpi-sub {
        font-size: 0.77rem;
        color: #64748B;
        margin-top: 0.48rem;
        line-height: 1.35;
    }
    .fi-kpi-icon {
        width: 42px;
        height: 42px;
        border-radius: 11px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    /* ==================== SECTION HEADERS & PANELS ==================== */
    .fi-section-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.75rem;
        margin: 0.85rem 0 0.65rem 0;
    }
    .fi-section-title-wrap {
        display: flex;
        align-items: center;
        gap: 0.55rem;
    }
    .fi-section-icon {
        width: 30px;
        height: 30px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(25, 118, 181, 0.1);
        color: #1976B5;
    }
    .fi-section-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #102F46;
        margin: 0;
    }
    .fi-section-sub {
        font-size: 0.8rem;
        color: #64748B;
        margin: 0;
    }

    /* Streamlit bordered containers styled as Luxury Ocean Cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF !important;
        border: 1px solid #DCE8EF !important;
        border-radius: 14px !important;
        box-shadow: 0 4px 18px -4px rgba(16, 47, 70, 0.05) !important;
        padding: 0.25rem 0.35rem !important;
    }

    /* Insight Callout Cards */
    .fi-insight-card {
        background: #FFFFFF;
        border: 1px solid #DCE8EF;
        border-left: 4px solid #1976B5;
        border-radius: 12px;
        padding: 0.9rem 1rem;
        box-shadow: 0 3px 14px -4px rgba(16, 47, 70, 0.05);
        height: 100%;
    }
    .fi-insight-head {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 0.84rem;
        font-weight: 700;
        color: #102F46;
        margin-bottom: 0.3rem;
    }
    .fi-insight-body {
        font-size: 0.83rem;
        color: #475569;
        line-height: 1.48;
    }

    /* Notice Banner */
    .fi-notice-banner {
        background: linear-gradient(90deg, rgba(25, 118, 181, 0.07) 0%, rgba(25, 182, 172, 0.07) 100%);
        border: 1px solid rgba(25, 118, 181, 0.22);
        border-radius: 12px;
        padding: 0.78rem 1rem;
        display: flex;
        align-items: flex-start;
        gap: 0.65rem;
        margin-bottom: 1rem;
        font-size: 0.84rem;
        color: #102F46;
        line-height: 1.45;
    }

    /* Prediction Result Hero Card */
    .fi-pred-hero {
        background: linear-gradient(135deg, #102F46 0%, #1976B5 58%, #19B6AC 100%);
        border-radius: 18px;
        padding: 1.65rem 1.75rem;
        color: #FFFFFF;
        box-shadow: 0 14px 36px -8px rgba(16, 47, 70, 0.32);
        position: relative;
        overflow: hidden;
        margin-top: 0.5rem;
    }
    .fi-pred-eyebrow {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        color: #62C6E8;
        margin-bottom: 0.35rem;
    }
    .fi-pred-time {
        font-family: 'Playfair Display', Georgia, serif !important;
        font-size: 2.85rem;
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.05;
        margin: 0.2rem 0 0.45rem 0;
        font-variant-numeric: tabular-nums;
    }
    .fi-pred-sub {
        font-size: 0.88rem;
        color: #E2F1F8;
        line-height: 1.45;
    }
    .fi-pred-meta-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
        gap: 0.7rem;
        margin-top: 1.15rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255, 255, 255, 0.18);
    }
    .fi-pred-meta-item {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 10px;
        padding: 0.55rem 0.75rem;
    }
    .fi-pred-meta-label {
        font-size: 0.68rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #B9E1F4;
        font-weight: 600;
    }
    .fi-pred-meta-val {
        font-size: 0.92rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-top: 0.15rem;
    }

    /* Portfolio / About Cards */
    .fi-about-hero {
        background: linear-gradient(135deg, #102F46 0%, #154A70 55%, #1976B5 100%);
        border-radius: 18px;
        padding: 1.75rem 2rem;
        color: #FFFFFF;
        margin-bottom: 1.15rem;
        box-shadow: 0 12px 30px -8px rgba(16, 47, 70, 0.25);
    }
    .fi-tech-pill {
        display: inline-block;
        background: #EFF7FA;
        border: 1px solid #DCE8EF;
        color: #102F46;
        border-radius: 999px;
        padding: 0.3rem 0.72rem;
        font-size: 0.78rem;
        font-weight: 600;
        margin: 0.2rem 0.2rem 0.2rem 0;
    }

    /* Native Buttons & Controls in Main Workspace */
    .main .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #1976B5 0%, #19B6AC 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 0.52rem 1.15rem !important;
        box-shadow: 0 6px 16px rgba(25, 118, 181, 0.25) !important;
    }
    .main .stButton > button[kind="primary"]:hover {
        filter: brightness(1.04);
    }
    .main .stButton > button[kind="secondary"],
    .main .stDownloadButton > button {
        background: #FFFFFF !important;
        border: 1px solid #DCE8EF !important;
        color: #102F46 !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
    }
    .main .stButton > button[kind="secondary"]:hover,
    .main .stDownloadButton > button:hover {
        border-color: #1976B5 !important;
        color: #1976B5 !important;
        background: #F5FAFD !important;
    }

    /* Tabs polish */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.45rem;
        background: #FFFFFF;
        padding: 0.35rem;
        border-radius: 12px;
        border: 1px solid #DCE8EF;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.45rem 0.95rem;
        font-weight: 600;
        color: #64748B;
    }
    .stTabs [aria-selected="true"] {
        background: #1976B5 !important;
        color: #FFFFFF !important;
    }

    /* Responsive Tweaks */
    @media (max-width: 992px) {
        .main .block-container {
            padding-left: 1.1rem !important;
            padding-right: 1.1rem !important;
        }
        .fi-serif-title {
            font-size: 1.38rem;
        }
        .fi-kpi-value {
            font-size: 1.35rem;
        }
    }
    @media (max-width: 640px) {
        .fi-page-header {
            padding: 1rem 1.05rem;
        }
        .fi-pred-time {
            font-size: 2.2rem;
        }
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def style_plotly_figure(
    fig: go.Figure,
    title: Optional[str] = None,
    height: int = 370,
    show_legend: bool = True,
    xaxis_title: Optional[str] = None,
    yaxis_title: Optional[str] = None,
    margin: Optional[dict] = None,
) -> go.Figure:
    """Apply the Luxury Ocean Plotly theme cleanly to any Plotly figure."""
    layout_kwargs = {
        "font": {"family": "Manrope, Inter, sans-serif", "color": COLORS["text_primary"], "size": 12},
        "paper_bgcolor": "#FFFFFF",
        "plot_bgcolor": "#FFFFFF",
        "colorway": CHART_PALETTE,
        "height": height,
        "showlegend": show_legend,
        "margin": margin or {"l": 46, "r": 24, "t": 54 if title else 28, "b": 46},
        "hoverlabel": {
            "bgcolor": COLORS["deep_ocean"],
            "bordercolor": COLORS["sky_blue"],
            "font": {"family": "Manrope, sans-serif", "size": 12, "color": "#FFFFFF"},
        },
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1.0,
            "font": {"size": 11, "color": COLORS["text_secondary"]},
            "bgcolor": "rgba(255,255,255,0)",
        },
    }
    if title is not None:
        layout_kwargs["title"] = {
            "text": f"<b>{title}</b>",
            "font": {"family": "Manrope, sans-serif", "size": 15, "color": COLORS["text_primary"]},
            "x": 0.01,
            "xanchor": "left",
        }
    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(
        showgrid=False,
        linecolor=COLORS["border"],
        tickfont={"color": COLORS["text_secondary"], "size": 11},
        title_font={"color": COLORS["text_primary"], "size": 12},
        zeroline=False,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#EBF3F7",
        gridwidth=1,
        linecolor=COLORS["border"],
        tickfont={"color": COLORS["text_secondary"], "size": 11},
        title_font={"color": COLORS["text_primary"], "size": 12},
        zeroline=False,
    )
    if xaxis_title is not None:
        fig.update_xaxes(title_text=xaxis_title)
    if yaxis_title is not None:
        fig.update_yaxes(title_text=yaxis_title)
    return fig
