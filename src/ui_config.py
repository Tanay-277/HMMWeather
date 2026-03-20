"""
UI Configuration for Brutalist Dark Theme
Contains colors, CSS styles, and layout constants.
"""

from typing import Dict

# ============================================================================
# COLOR PALETTE - Brutalist Dark Theme
# ============================================================================

COLORS: Dict[str, str] = {
    # Base
    "background": "#0A0A0A",         # Near-black
    "surface": "#1A1A1A",            # Dark gray cards
    "surface_light": "#2A2A2A",      # Slightly lighter surface
    
    # Text
    "text_primary": "#FFFFFF",       # Stark white
    "text_secondary": "#CCCCCC",     # Light gray
    "text_muted": "#666666",         # Muted gray
    
    # Accents
    "accent_pink": "#FF3366",        # Bold pink/red
    "accent_green": "#00FF88",       # Neon green
    "accent_blue": "#00CCFF",        # Neon blue
    "accent_yellow": "#FFFF00",      # Bright yellow
    
    # States
    "stable": "#00FF88",             # Green = Stable weather
    "transitional": "#FFFF00",       # Yellow = Changing
    "volatile": "#FF3366",           # Red = Volatile
    
    # Borders
    "border": "#333333",             # Subtle border
    "border_bright": "#FFFFFF",      # High contrast border
}

# ============================================================================
# BRUTALIST CSS INJECTION
# ============================================================================

BRUTALIST_CSS: str = """
<style>
    /* Global Brutalist Overrides */
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400,700&display=swap');
    
    * {
        font-family: 'Space Mono', 'Courier New', monospace !important;
    }
    
    /* Remove all rounded corners */
    .stButton button,
    .stSelectbox,
    .stSlider,
    .stTextInput,
    .stFileUploader,
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricLabel"] {
        border-radius: 0 !important;
    }
    
    /* Main container */
    .main {
        background-color: #0A0A0A;
        color: #FFFFFF;
    }
    
    /* Headers - ALL CAPS & BOLD */
    h1, h2, h3 {
        text-transform: uppercase;
        font-weight: 700 !important;
        letter-spacing: 0.1em;
        border-bottom: 2px solid #FF3366;
        padding-bottom: 10px;
        margin-bottom: 20px;
    }
    
    h1 {
        font-size: 48px !important;
        color: #FFFFFF;
    }
    
    h2 {
        font-size: 32px !important;
        color: #FFFFFF;
    }
    
    h3 {
        font-size: 24px !important;
        color: #CCCCCC;
    }
    
    /* Metric Cards - Brutalist Boxes */
    div[data-testid="stMetricValue"] {
        font-size: 42px !important;
        font-weight: 700 !important;
        color: #00FF88;
        background-color: #1A1A1A;
        border: 3px solid #333333;
        padding: 20px;
        box-shadow: 5px 5px 0px #FF3366;
    }
    
    div[data-testid="stMetricLabel"] {
        font-size: 14px !important;
        text-transform: uppercase;
        letter-spacing: 0.15em;
        color: #CCCCCC;
        background-color: #1A1A1A;
        border: 2px solid #333333;
        padding: 10px;
    }
    
    /* Buttons - Raw & Bold */
    .stButton button {
        background-color: #1A1A1A;
        color: #FFFFFF;
        border: 3px solid #FF3366;
        font-size: 16px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        padding: 15px 30px;
        transition: all 0.2s;
        box-shadow: 4px 4px 0px #FF3366;
    }
    
    .stButton button:hover {
        background-color: #FF3366;
        color: #0A0A0A;
        transform: translate(2px, 2px);
        box-shadow: 2px 2px 0px #FF3366;
    }
    
    /* Sidebar - Stark Contrast */
    section[data-testid="stSidebar"] {
        background-color: #0A0A0A;
        border-right: 3px solid #FFFFFF;
    }
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #FFFFFF;
        border-bottom: 2px solid #00FF88;
    }
    
    /* Dividers - Heavy Lines */
    hr {
        border: none;
        border-top: 3px solid #333333;
        margin: 30px 0;
    }
    
    /* Tables - Grid Layout */
    table {
        border-collapse: collapse;
        border: 3px solid #333333;
    }
    
    th {
        background-color: #1A1A1A;
        color: #FFFFFF;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        border: 2px solid #333333;
        padding: 15px;
        font-weight: 700;
    }
    
    td {
        border: 1px solid #333333;
        padding: 12px;
        background-color: #0A0A0A;
        color: #CCCCCC;
    }
    
    /* File Uploader */
    div[data-testid="stFileUploader"] {
        border: 3px dashed #FF3366;
        background-color: #1A1A1A;
        padding: 30px;
    }
    
    /* Sliders */
    .stSlider > div > div > div {
        background-color: #FF3366;
    }
    
    /* Expanders - Boxed */
    div[data-testid="stExpander"] {
        border: 2px solid #333333;
        background-color: #1A1A1A;
    }
    
    /* Remove default Streamlit padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
</style>
"""

# ============================================================================
# EMOJI MAPPINGS FOR WEATHER STATES
# ============================================================================

STATE_EMOJIS: Dict[str, str] = {
    "Stable": "☀️",
    "Transitional": "🌧️",
    "Volatile": "☁️",
}

WEATHER_EMOJIS: Dict[str, str] = {
    "Cold": "❄️",
    "Mild": "🌤️",
    "Hot": "🔥",
    "Low_Humidity": "🌵",
    "High_Humidity": "💧",
    "Rain": "🌧️",
    "No_Rain": "☀️",
}

# ============================================================================
# LAYOUT CONSTANTS
# ============================================================================

METRIC_CARD_HEIGHT: int = 200
CHART_HEIGHT: int = 500
HEATMAP_HEIGHT: int = 600

# Column ratios for asymmetric layouts
COL_RATIO_MAIN: tuple = (2, 1)  # Main content : sidebar info
COL_RATIO_METRICS: tuple = (1, 1, 1, 1)  # Four equal metric cards

# ============================================================================
# PLOTLY THEME CONFIGURATION
# ============================================================================

PLOTLY_TEMPLATE: Dict = {
    "layout": {
        "paper_bgcolor": COLORS["background"],
        "plot_bgcolor": COLORS["surface"],
        "font": {
            "family": "Space Mono, monospace",
            "color": COLORS["text_primary"],
            "size": 14,
        },
        "title": {
            "font": {
                "size": 24,
                "color": COLORS["text_primary"],
                "family": "Space Mono, monospace",
            }
        },
        "xaxis": {
            "gridcolor": COLORS["border"],
            "linecolor": COLORS["border_bright"],
            "tickfont": {"color": COLORS["text_secondary"]},
        },
        "yaxis": {
            "gridcolor": COLORS["border"],
            "linecolor": COLORS["border_bright"],
            "tickfont": {"color": COLORS["text_secondary"]},
        },
        "coloraxis": {
            "colorbar": {
                "tickfont": {"color": COLORS["text_primary"]},
                "title": {"font": {"color": COLORS["text_primary"]}},
            }
        },
    }
}

# Colorscale for heatmaps (dark to neon)
HEATMAP_COLORSCALE: list = [
    [0.0, COLORS["surface"]],
    [0.5, COLORS["accent_blue"]],
    [1.0, COLORS["accent_pink"]],
]
