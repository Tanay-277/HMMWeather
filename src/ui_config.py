"""
UI Configuration for Clean Modern Theme
Contains colors, CSS styles, and layout constants.
"""

from typing import Dict

# ============================================================================
# COLOR PALETTE - Clean Modern Theme
# ============================================================================

COLORS: Dict[str, str] = {
    # Base
    "background": "#FAFBFC",         # Soft white
    "surface": "#FFFFFF",            # Pure white cards
    "surface_light": "#F6F8FA",      # Light gray background
    
    # Text
    "text_primary": "#1A202C",       # Dark charcoal
    "text_secondary": "#4A5568",     # Medium gray
    "text_muted": "#A0AEC0",         # Light gray
    
    # Accents
    "accent_primary": "#6366F1",     # Indigo
    "accent_secondary": "#8B5CF6",   # Purple
    "accent_success": "#10B981",     # Green
    "accent_warning": "#F59E0B",     # Amber
    "accent_danger": "#EF4444",      # Red
    "accent_info": "#3B82F6",        # Blue
    
    # States
    "stable": "#10B981",             # Green = Stable weather
    "transitional": "#F59E0B",       # Amber = Changing
    "volatile": "#EF4444",           # Red = Volatile
    
    # Borders
    "border": "#E2E8F0",             # Subtle border
    "border_focus": "#6366F1",       # Focus border
}

# ============================================================================
# MODERN CSS INJECTION
# ============================================================================

BRUTALIST_CSS: str = """
<style>
    /* Import Geist fonts from CDN */
    @import url('https://cdn.jsdelivr.net/npm/@fontsource/geist-sans@5.0.3/index.css');
    @import url('https://cdn.jsdelivr.net/npm/@fontsource/geist-mono@5.0.3/index.css');
    
    html, body,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"],
    [data-testid="stSidebar"] {
        font-family: 'Geist Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    /* Preserve Streamlit/BaseWeb Material icon ligatures and glyph rendering. */
    .material-icons,
    .material-icons-round,
    .material-icons-outlined,
    .material-icons-two-tone,
    .material-icons-sharp,
    [class^="material-symbols"],
    [class*=" material-symbols"] {
        font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Symbols Sharp', 'Material Icons' !important;
        font-weight: normal !important;
        font-style: normal !important;
        letter-spacing: normal !important;
        text-transform: none !important;
        line-height: 1 !important;
        white-space: nowrap !important;
        direction: ltr !important;
        -webkit-font-feature-settings: 'liga' !important;
        font-feature-settings: 'liga' !important;
        -webkit-font-smoothing: antialiased;
    }
    
    /* Monospace for code and data outputs */
    code, pre, .stCodeBlock, .stDataFrame, .stMetricValue {
        font-family: 'Geist Mono', 'Consolas', 'Monaco', monospace !important;
    }
    
    /* Main container */
    .main {
        background-color: #FAFBFC;
        color: #1A202C;
    }
    
    /* Headers - Clean & Modern */
    h1 {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        color: #1A202C;
        margin-bottom: 0.5rem !important;
        letter-spacing: -0.02em;
    }
    
    h2 {
        font-size: 1.875rem !important;
        font-weight: 600 !important;
        color: #1A202C;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
        letter-spacing: -0.01em;
    }
    
    h3 {
        font-size: 1.25rem !important;
        font-weight: 600 !important;
        color: #4A5568;
        margin-bottom: 0.75rem !important;
    }
    
    /* Metric Cards - Clean & Elevated */
    div[data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 600 !important;
        color: #1A202C;
        font-family: 'Geist Mono', 'Consolas', monospace !important;
    }
    
    div[data-testid="stMetricLabel"] {
        font-size: 0.875rem !important;
        font-weight: 500 !important;
        color: #4A5568;
        text-transform: none !important;
    }
    
    div[data-testid="metric-container"] {
        background-color: #FFFFFF;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: none;
        transition: all 0.2s ease;
    }
    
    div[data-testid="metric-container"]:hover {
        box-shadow: none;
        border-color: #6366F1;
    }
    
    /* Buttons - Modern & Smooth */
    .stButton button {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        font-size: 0.875rem;
        font-weight: 500;
        padding: 0.625rem 1.5rem;
        transition: all 0.2s ease;
        box-shadow: none;
    }
    
    .stButton button:hover {
        transform: translateY(-1px);
        box-shadow: none;
    }
    
    .stButton button:active {
        transform: translateY(0);
    }
    
    /* Download Buttons - Subtle */
    .stDownloadButton button {
        background-color: #F6F8FA;
        color: #1A202C;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        font-size: 0.875rem;
        font-weight: 500;
        padding: 0.625rem 1.25rem;
        transition: all 0.2s ease;
    }
    
    .stDownloadButton button:hover {
        background-color: #FFFFFF;
        border-color: #6366F1;
        color: #6366F1;
    }
    
    /* Dividers - Subtle */
    hr {
        border: none;
        border-top: 1px solid #E2E8F0;
        margin: 2rem 0;
    }
    
    /* Tables - Clean Grid */
    table {
        border-collapse: collapse;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        overflow: hidden;
    }
    
    th {
        background-color: #F6F8FA;
        color: #1A202C;
        font-weight: 600;
        font-size: 0.875rem;
        border: 1px solid #E2E8F0;
        padding: 0.75rem 1rem;
    }
    
    td {
        border: 1px solid #E2E8F0;
        padding: 0.75rem 1rem;
        background-color: #FFFFFF;
        color: #4A5568;
        font-size: 0.875rem;
    }
    
    /* File Uploader - Clean & Inviting */
    div[data-testid="stFileUploader"] {
        border: 2px dashed #CBD5E0;
        background-color: #F6F8FA;
        padding: 2rem;
        border-radius: 12px;
        transition: all 0.2s ease;
    }
    
    div[data-testid="stFileUploader"]:hover {
        border-color: #6366F1;
        background-color: #FFFFFF;
    }
    
    /* Expanders - Card Style */
    div[data-testid="stExpander"] {
        border: 1px solid #E2E8F0;
        background-color: #FFFFFF;
        border-radius: 12px;
        box-shadow: none;
        margin-bottom: 1rem;
    }
    
    div[data-testid="stExpander"] summary {
        font-weight: 500;
        color: #1A202C;
    }
    
    /* Fix expander arrow visibility */
    div[data-testid="stExpander"] details summary svg {
        width: 16px;
        height: 16px;
        stroke: #1A202C !important;
        stroke-width: 2 !important;
        fill: none !important;
    }
    
    div[data-testid="stExpander"] details[open] summary svg {
        transform: rotate(90deg);
    }
    
    /* Inputs - Clean & Focused */
    .stSelectbox > div > div,
    .stTextInput > div > div > input,
    .stDateInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #E2E8F0;
        background-color: #FFFFFF;
    }
    
    .stSelectbox > div > div:focus-within,
    .stTextInput > div > div:focus-within,
    .stDateInput > div > div:focus-within {
        border-color: #6366F1;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
    }
    
    /* Sliders - Modern */
    .stSlider > div > div > div {
        background-color: #6366F1;
    }
    
    /* Radio Buttons - Clean */
    .stRadio > div {
        gap: 1rem;
    }
    
    .stRadio > div > label {
        background-color: #F6F8FA;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        border: 1px solid #E2E8F0;
        transition: all 0.2s ease;
    }
    
    .stRadio > div > label:hover {
        border-color: #6366F1;
        background-color: #FFFFFF;
    }
    
    /* Date Input - Clean */
    .stDateInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #E2E8F0;
        padding: 0.625rem 0.75rem;
        font-family: 'Geist Mono', 'Consolas', monospace !important;
    }
    
    /* Caption text - subtle */
    .stCaption {
        color: #A0AEC0;
        font-size: 0.875rem;
    }
    
    /* Remove excessive padding */
    .block-container {
        padding-top: 3rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }
    
    /* Info/Warning/Error boxes */
    .stAlert {
        border-radius: 8px;
        border-left: none;
        border: 1px solid #E2E8F0;
    }
    
    /* Tabs - Clean */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    
    /* Success state color */
    .success-text {
        color: #10B981;
    }
    
    /* Warning state color */
    .warning-text {
        color: #F59E0B;
    }
    
    /* Danger state color */
    .danger-text {
        color: #EF4444;
    }
    
    /* Container with border improvements */
    div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stVerticalBlock"]) {
        gap: 1rem;
    }
    
    /* Spinner - Modern */
    .stSpinner > div {
        border-color: #6366F1 !important;
    }
    
    /* File uploader label */
    .stFileUploader label {
        font-weight: 500;
        color: #1A202C;
    }
    
    /* Better spacing for columns */
    div[data-testid="column"] {
        padding: 0.5rem;
    }
    
    /* Selectbox improvements */
    .stSelectbox label {
        font-weight: 500;
        color: #1A202C;
        font-size: 0.875rem;
    }

    /* Hide number input spinners (arrow up/down) - Aggressive approach */
    /* Chrome, Safari, Edge, Opera */
    input[type="number"]::-webkit-outer-spin-button,
    input[type="number"]::-webkit-inner-spin-button {
        -webkit-appearance: none !important;
        margin: 0 !important;
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        width: 0 !important;
        height: 0 !important;
        overflow: hidden !important;
    }
    
    /* Firefox */
    input[type="number"] {
        -moz-appearance: textfield !important;
        appearance: textfield !important;
    }
    
    /* Streamlit specific - multiple selectors for coverage */
    .stNumberInput input[type="number"],
    div[data-baseweb="input"] input[type="number"],
    .stSlider input[type="number"] {
        -moz-appearance: textfield !important;
        -webkit-appearance: textfield !important;
        appearance: textfield !important;
    }
    
    .stNumberInput input[type="number"]::-webkit-inner-spin-button,
    .stNumberInput input[type="number"]::-webkit-outer-spin-button,
    div[data-baseweb="input"] input[type="number"]::-webkit-inner-spin-button,
    div[data-baseweb="input"] input[type="number"]::-webkit-outer-spin-button {
        -webkit-appearance: none !important;
        margin: 0 !important;
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        width: 0 !important;
        height: 0 !important;
    }
</style>
"""

# ============================================================================
# EMOJI MAPPINGS FOR WEATHER STATES
# ============================================================================

STATE_EMOJIS: Dict[str, str] = {}

WEATHER_EMOJIS: Dict[str, str] = {}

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
        "paper_bgcolor": COLORS["surface"],
        "plot_bgcolor": COLORS["surface"],
        "font": {
            "family": "Geist Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
            "color": COLORS["text_primary"],
            "size": 13,
        },
        "title": {
            "font": {
                "size": 18,
                "color": COLORS["text_primary"],
                "family": "Inter, sans-serif",
            }
        },
        "xaxis": {
            "gridcolor": COLORS["border"],
            "linecolor": COLORS["border"],
            "tickfont": {"color": COLORS["text_secondary"]},
            "showgrid": True,
            "zeroline": False,
        },
        "yaxis": {
            "gridcolor": COLORS["border"],
            "linecolor": COLORS["border"],
            "tickfont": {"color": COLORS["text_secondary"]},
            "showgrid": True,
            "zeroline": False,
        },
        "coloraxis": {
            "colorbar": {
                "tickfont": {"color": COLORS["text_primary"]},
                "title": {"font": {"color": COLORS["text_primary"]}},
            }
        },
    }
}

# Colorscale for heatmaps (clean gradient)
HEATMAP_COLORSCALE: list = [
    [0.0, "#F6F8FA"],
    [0.3, "#93C5FD"],
    [0.6, "#6366F1"],
    [1.0, "#4F46E5"],
]
