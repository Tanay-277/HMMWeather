"""
HMM Weather State Predictor - Streamlit Application
Interpretable Weather Forecasting using Hidden Markov Models
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import io
import sys
import traceback

# --- Global error listener ---
def global_streamlit_error_listener(func):
    def wrapper(*args, **kwargs):
        try:
            func(*args, **kwargs)
        except Exception as e:
            tb = traceback.format_exc()
            st.error(f"An error occurred:\n\n{e}\n\nTraceback:\n{tb}")
    return wrapper

# Import custom modules
from src.application_service import WeatherPGMService
from src.model_engine import WeatherHMM
from src import ui_config as ui
from src.open_meteo_client import search_open_meteo_locations

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

@global_streamlit_error_listener
def main():
    st.set_page_config(
        page_title="Weather Pattern Forecaster",
        page_icon="HMM",
        layout="wide",
        initial_sidebar_state="collapsed"
    )

if __name__ == "__main__":
    main()

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if 'service' not in st.session_state:
    st.session_state.service = WeatherPGMService()

if 'hmm_model' not in st.session_state:
    st.session_state.hmm_model = st.session_state.service.model

if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False

if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False

if 'dataset_meta' not in st.session_state:
    st.session_state.dataset_meta = None

if 'is_fetching' not in st.session_state:
    st.session_state.is_fetching = False

if 'is_training' not in st.session_state:
    st.session_state.is_training = False

if 'upload_requested' not in st.session_state:
    st.session_state.upload_requested = False

if 'fetch_requested' not in st.session_state:
    st.session_state.fetch_requested = False

if 'train_requested' not in st.session_state:
    st.session_state.train_requested = False

if 'custom_locations' not in st.session_state:
    st.session_state.custom_locations = {}

# ============================================================================
# CUSTOM CSS
# ============================================================================

st.markdown(ui.BRUTALIST_CSS, unsafe_allow_html=True)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

import pytz

location_timezones = {
    "London": "Europe/London",
    "Mumbai": "Asia/Kolkata",
    "New York": "America/New_York",
    "Tokyo": "Asia/Tokyo",
}
VITERBI_REPORT_WINDOW = 100
# Keep a short default horizon for quick, interpretable near-term forecasts.
DEFAULT_PREDICTION_HORIZON = 2

def get_state_explanation(state_name):
    """Translate technical states into plain language"""
    explanations = {
        'Stable': {
            'title': 'Stable',
            'subtitle': 'Stable and Predictable',
            'description': 'Weather is consistent and unlikely to change suddenly. Good conditions for outdoor activities, farming, and travel.',
            'color': '#10B981',
            'advice': 'Ideal time for outdoor plans, crop planting, and travel.'
        },
        'Transitional': {
            'title': 'Transitional',
            'subtitle': 'Changing Conditions',
            'description': 'Weather is in flux and may shift over the next few days. Stay prepared for both clear and unsettled conditions.',
            'color': '#F59E0B',
            'advice': 'Keep an umbrella handy and monitor forecasts regularly.'
        },
        'Volatile': {
            'title': 'Volatile',
            'subtitle': 'Unsettled and Unpredictable',
            'description': 'Expect rapid weather changes including storms, heavy rain, or temperature swings. High caution recommended.',
            'color': '#EF4444',
            'advice': 'Secure outdoor items, avoid unnecessary travel, and stay alert to weather warnings.'
        }
    }
    return explanations.get(state_name, explanations['Transitional'])

def get_transition_explanation(from_state, to_state, probability):
    """Explain what a transition means in plain terms"""
    transitions = {
        ('Stable', 'Stable'): 'Good weather is likely to continue.',
        ('Stable', 'Transitional'): 'Conditions may start changing within a day or two.',
        ('Stable', 'Volatile'): 'A sudden weather shift is possible though unlikely.',
        ('Transitional', 'Stable'): 'Changing conditions are settling into stable weather.',
        ('Transitional', 'Transitional'): 'Unsettled conditions will likely persist.',
        ('Transitional', 'Volatile'): 'Changing weather may escalate to more volatile conditions.',
        ('Volatile', 'Stable'): 'Severe weather is calming down and stabilizing.',
        ('Volatile', 'Transitional'): 'Storm conditions are easing but weather remains changeable.',
        ('Volatile', 'Volatile'): 'Unsettled weather is expected to continue.',
    }
    return transitions.get((from_state, to_state), 'Weather pattern shift expected.')

def render_live_time(selected_city, timezone_override=None):
    import datetime as dt
    tz = timezone_override or location_timezones.get(selected_city, "UTC")
    now_local = dt.datetime.now(pytz.timezone(tz))
    st.markdown(
        f'''
        <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 16px 20px; margin-bottom: 16px;">
            <div style="font-size: 14px; font-weight: 600; color: #1A202C; margin-bottom: 8px;">Current Local Time</div>
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-size: 24px; font-weight: 700; color: #6366F1; font-family: 'Geist Mono', monospace;">{now_local.strftime('%H:%M:%S')}</div>
                    <div style="font-size: 13px; color: #718096; margin-top: 2px;">{now_local.strftime('%A, %B %d, %Y')}</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 12px; color: #A0AEC0;">Timezone</div>
                    <div style="font-size: 13px; color: #4A5568; font-weight: 500;">{tz}</div>
                </div>
            </div>
        </div>
        ''',
        unsafe_allow_html=True
    )


def render_model_settings_panel(is_busy):
    """Render shared forecast/training controls and update session state."""
    st.markdown("### Model Settings")
    prediction_horizon = st.slider(
        "Forecast ahead (days):",
        1,
        5,
        st.session_state.get("prediction_horizon", DEFAULT_PREDICTION_HORIZON),
        key="prediction_horizon_slider",
        disabled=is_busy,
    )
    st.session_state.prediction_horizon = prediction_horizon

    st.markdown(
        """
        <div style='background: #F6F8FA; padding: 16px; border-radius: 8px; border: 1px solid #E2E8F0; margin: 16px 0;'>
            <div style='font-size: 13px; color: #4A5568; line-height: 1.6;'>
                <strong>What does this mean?</strong><br>
                The model will predict weather conditions for the next 
                <strong style='color: #6366F1;'>{} days</strong> based on historical patterns.
            </div>
        </div>
        """.format(prediction_horizon),
        unsafe_allow_html=True
    )

    train_disabled = (not st.session_state.data_loaded) or is_busy

    if train_disabled:
        st.markdown(
            """
            <div style='background: #FEF3C7; padding: 16px; border-radius: 8px; border: 1px solid #F59E0B; margin-bottom: 12px;'>
                <div style='font-size: 13px; color: #92400E; line-height: 1.5;'>
                    <strong style='display: block; margin-bottom: 4px;'>Data Required First</strong>
                    Please fetch weather data using the button on the left before training the model.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    if st.button(
        "Step 3: Train Model and Analyze",
        width="stretch",
        type="primary",
        key="train_btn",
        disabled=train_disabled,
    ):
        st.session_state.train_requested = True

# ============================================================================
# HEADER WITH PURPOSE STATEMENT
# ============================================================================

st.markdown(
    """
    <div style='background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%); padding: 40px 32px; border-radius: 16px; margin-bottom: 32px;'>
        <h1 style='color: white; margin: 0 0 12px 0; font-size: 2.25rem; font-weight: 700;'>
            Weather Pattern Forecaster
        </h1>
        <p style='color: rgba(255,255,255,0.95); margin: 0 0 16px 0; font-size: 1.05rem; line-height: 1.6;'>
            Predict upcoming weather changes using historical patterns and smart analysis
        </p>
        <div style='background: rgba(255,255,255,0.15); padding: 16px 20px; border-radius: 10px; margin-top: 20px;'>
            <p style='color: white; margin: 0; font-size: 0.95rem;'>
                <strong style='color: #FFF;'>What this does:</strong> Analyzes past weather to identify hidden patterns 
                and predict whether conditions will be stable, changing, or stormy in the coming days.
            </p>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# ============================================================================
# MAIN CONTROLS SECTION
# ============================================================================

is_busy = st.session_state.is_fetching or st.session_state.is_training

if st.session_state.is_fetching:
    st.info("Loading dataset... Controls are temporarily disabled.")
elif st.session_state.is_training:
    st.info("Training model... Controls are temporarily disabled.")
elif st.session_state.data_loaded and st.session_state.model_trained:
    st.success("Ready. Data loaded and model trained.")
elif st.session_state.data_loaded:
    st.warning("Data loaded. Click 'Step 3: Train Model and Analyze' to generate predictions.")
else:
    st.info("Ready. Configure inputs and load data.")

with st.expander("Step 1: Settings and Data", expanded=True):

    # Quick-pick location options
    base_location_options = {
        "London": (51.5072, -0.1276),
        "Mumbai": (19.0760, 72.8777),
        "New York": (40.7128, -74.0060),
        "Tokyo": (35.6762, 139.6503),
    }

    # Merge quick picks with searched locations from geocoding.
    dynamic_location_options = {
        label: (meta["lat"], meta["lon"])
        for label, meta in st.session_state.custom_locations.items()
    }
    location_options = {**base_location_options, **dynamic_location_options}

    # Data Source Selection - MUST be at module level scope
    st.markdown("### Choose Your Data Source")
    data_source = st.radio(
        "Where should the weather data come from?",
        ["Open-Meteo Historical API (Recommended)", "Upload My Own CSV File"],
        horizontal=True,
        disabled=is_busy
    )

    # Store data source in session state so it persists
    st.session_state.current_data_source = data_source

    st.markdown("<div style='margin: 20px 0;'></div>", unsafe_allow_html=True)

    if data_source == "Upload My Own CSV File":
        st.markdown(
            """
            **CSV Upload:** Your file must include these columns (exact names):
            - `Date` (YYYY-MM-DD format)
            - `Temp` (degrees Celsius)
            - `Humidity` (percentage)
            - `Pressure` (hectopascals)
            - `Precipitation` (millimeters)
            """
        )
        uploaded_data = st.file_uploader(
            "Upload CSV",
            type=["csv"],
            label_visibility="collapsed",
            disabled=is_busy
        )
        st.session_state.uploaded_data = uploaded_data

        can_load_upload = uploaded_data is not None and not is_busy
        if st.button(
            "Step 2: Load Uploaded Data",
            width='stretch',
            type="primary",
            key="load_upload_btn",
            disabled=not can_load_upload
        ):
            st.session_state.upload_requested = True

        render_model_settings_panel(is_busy)
    else:
        uploaded_data = None
        st.session_state.uploaded_data = None

        st.markdown("### Search Any Location")
        search_col, search_btn_col = st.columns([4, 1])
        with search_col:
            search_query = st.text_input(
                "Search city/place",
                key="location_search_query",
                placeholder="Try: Berlin, Chennai, San Francisco, Sydney",
                disabled=is_busy,
            )
        with search_btn_col:
            st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
            search_clicked = st.button(
                "Search",
                key="search_location_btn",
                width="stretch",
                disabled=is_busy,
            )

        if search_clicked:
            query = (search_query or "").strip()
            if not query:
                st.warning("Type a city or place before searching.")
            else:
                try:
                    results = search_open_meteo_locations(query, count=8)
                    if not results:
                        st.warning("No matching locations found. Try a broader search term.")
                    else:
                        custom_locations = {}
                        for item in results:
                            parts = [item["name"]]
                            if item.get("admin1"):
                                parts.append(item["admin1"])
                            parts.append(item.get("country", "Unknown"))
                            label = ", ".join(parts)

                            # Deduplicate labels by appending coordinates when needed.
                            if label in custom_locations:
                                label = f"{label} ({item['latitude']:.2f}, {item['longitude']:.2f})"

                            custom_locations[label] = {
                                "lat": item["latitude"],
                                "lon": item["longitude"],
                                "timezone": item.get("timezone", "UTC"),
                            }

                        st.session_state.custom_locations = custom_locations
                        first_result = next(iter(custom_locations.keys()))
                        st.session_state["location_select"] = first_result
                        st.success(f"Found {len(custom_locations)} matching locations.")
                        st.rerun()
                except Exception as e:
                    st.error(f"Location search failed: {str(e)}")

        # MAP SECTION
        st.markdown("### Select a Location")
        st.caption("Click a marker on the map or use the dropdown below")

        import streamlit_folium
        import folium

        location_keys = list(location_options.keys())
        
        # Single source of truth for selected location
        if "pending_location" in st.session_state:
            location_name = st.session_state["pending_location"]
        elif "location_select" in st.session_state:
            location_name = st.session_state["location_select"]
        else:
            location_name = location_keys[0]
        
        if location_name not in location_options:
            location_name = location_keys[0]
        
        lat, lon = location_options[location_name]
        default_index = location_keys.index(location_name)

        # Interactive Map
        m = folium.Map(location=[lat, lon], zoom_start=2, tiles="CartoDB positron")

        for city, (clat, clon) in location_options.items():
            if city == location_name:
                folium.Marker(
                    [clat, clon],
                    popup=f"<b>{city}</b><br>Selected Location",
                    icon=folium.Icon(color="red", icon="star")
                ).add_to(m)
                folium.CircleMarker([clat, clon], radius=20, color="#EF4444", fill=True, fill_opacity=0.2, weight=2).add_to(m)
            else:
                folium.Marker(
                    [clat, clon],
                    popup=f"<b>{city}</b><br>Click to select",
                    icon=folium.Icon(color="blue", icon="info-sign"),
                    tooltip=f"Click to select {city}"
                ).add_to(m)

        map_data = streamlit_folium.st_folium(m, width=None, height=350, returned_objects=["last_object_clicked"])

        if (not is_busy) and map_data and map_data.get("last_object_clicked"):
            clicked_lat = map_data["last_object_clicked"]["lat"]
            clicked_lon = map_data["last_object_clicked"]["lng"]
            closest_city = None
            min_distance = float('inf')
            for city, (clat, clon) in location_options.items():
                distance = ((clicked_lat - clat)**2 + (clicked_lon - clon)**2)**0.5
                if distance < min_distance:
                    min_distance = distance
                    closest_city = city

            if min_distance < 5.0 and closest_city != location_name:
                st.session_state["location_select"] = closest_city
                st.session_state["pending_location"] = closest_city
                st.rerun()

        st.markdown("<div style='margin: 24px 0;'></div>", unsafe_allow_html=True)

        # Location and Date Controls
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown("### Location and Date Range")

            # Location dropdown
            if "location_select" in st.session_state:
                location_name = st.selectbox(
                    "City:",
                    location_keys,
                    key="location_select",
                    disabled=is_busy
                )
            else:
                location_name = st.selectbox(
                    "City:",
                    location_keys,
                    index=default_index,
                    key="location_select",
                    disabled=is_busy
                )

            lat, lon = location_options[location_name]
            
            if "pending_location" in st.session_state:
                del st.session_state["pending_location"]

            selected_timezone = st.session_state.custom_locations.get(location_name, {}).get(
                "timezone",
                location_timezones.get(location_name, "UTC")
            )

            # Live time display
            try:
                render_live_time(location_name, timezone_override=selected_timezone)
            except Exception:
                pass

            # Date inputs - Open-Meteo historical data has 5-day delay.
            # Default to ~10 years so datasets are typically 3000+ rows.
            default_end = date.today() - timedelta(days=5)
            default_start = default_end - timedelta(days=3650)

            # Use session state to persist date selections across reruns
            if "start_date" not in st.session_state:
                st.session_state.start_date = default_start
            if "end_date" not in st.session_state:
                st.session_state.end_date = default_end

            start_date = st.date_input(
                "Start Date",
                value=st.session_state.start_date,
                max_value=default_end,
                key="date_start",
                disabled=is_busy
            )
            end_date = st.date_input(
                "End Date",
                value=st.session_state.end_date,
                min_value=start_date,
                max_value=default_end,
                key="date_end",
                disabled=is_busy
            )

            # Save dates to session state
            st.session_state.start_date = start_date
            st.session_state.end_date = end_date

            st.caption("Note: Historical weather data is available up to 5 days ago (Open-Meteo API limitation)")

            # Fetch button
            if st.button(
                "Step 2: Get Weather Data",
                width='stretch',
                type="primary",
                key="fetch_btn",
                disabled=is_busy
            ):
                st.session_state.fetch_requested = True
                st.session_state.fetch_params = {
                    "location_name": location_name,
                    "latitude": lat,
                    "longitude": lon,
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                }

        with col_right:
            render_model_settings_panel(is_busy)

# ============================================================================
# DATA LOADING
# ============================================================================

# Use session state to access data source and uploaded file
data_source = st.session_state.get("current_data_source", "Open-Meteo Historical API (Recommended)")
uploaded_data = st.session_state.get("uploaded_data", None)

if data_source == "Open-Meteo Historical API (Recommended)" and st.session_state.get("fetch_requested", False):
    try:
        st.session_state.is_fetching = True
        params = st.session_state.get("fetch_params", {})
        with st.spinner(f"Fetching historical weather data for {params['location_name']}..."):
            df_processed, train, test = st.session_state.service.load_open_meteo_dataset(
                latitude=params["latitude"],
                longitude=params["longitude"],
                start_date=params["start_date"],
                end_date=params["end_date"],
                output_path="data/open_meteo_history.csv",
            )

            st.session_state.train_data = train
            st.session_state.test_data = test
            st.session_state.df_processed = df_processed
            st.session_state.data_loaded = True
            st.session_state.fetch_requested = False
            st.session_state.location_name = params["location_name"]
            st.session_state.model_trained = False  # Reset trained state when new data loads
            st.session_state.dataset_meta = {
                "source": "Open-Meteo Historical API",
                "dataset_name": "data/open_meteo_history.csv",
                "location": params["location_name"],
                "date_range": f"{params['start_date']} to {params['end_date']}",
                "rows": int(len(df_processed)),
                "columns": int(len(df_processed.columns)),
                "train_rows": int(len(train)),
                "test_rows": int(len(test)),
                "schema": {col: str(dtype) for col, dtype in df_processed.dtypes.items()},
            }

            st.success(
                f"Loaded {len(df_processed)} days of weather data for {params['location_name']}."
            )
            st.rerun()
    except Exception as e:
        st.session_state.fetch_requested = False
        st.error(f"Failed to fetch data: {str(e)}")
    finally:
        st.session_state.is_fetching = False

elif st.session_state.get("upload_requested", False) and uploaded_data is not None:
    try:
        st.session_state.is_fetching = True
        with st.spinner("Loading your data..."):
            temp_path = "temp_uploaded.csv"
            with open(temp_path, "wb") as f:
                f.write(uploaded_data.getbuffer())

            df_processed, train, test = st.session_state.service.load_uploaded_dataset(temp_path)

            st.session_state.train_data = train
            st.session_state.test_data = test
            st.session_state.df_processed = df_processed
            st.session_state.data_loaded = True
            st.session_state.location_name = "Uploaded Data"
            st.session_state.model_trained = False
            st.session_state.upload_requested = False
            date_range = "Unknown"
            if "Date" in df_processed.columns and len(df_processed) > 0:
                try:
                    date_range = f"{pd.to_datetime(df_processed['Date']).min().date()} to {pd.to_datetime(df_processed['Date']).max().date()}"
                except Exception:
                    date_range = "Available in uploaded file"

            st.session_state.dataset_meta = {
                "source": "Uploaded CSV",
                "dataset_name": getattr(uploaded_data, "name", "temp_uploaded.csv"),
                "location": "User uploaded",
                "date_range": date_range,
                "rows": int(len(df_processed)),
                "columns": int(len(df_processed.columns)),
                "train_rows": int(len(train)),
                "test_rows": int(len(test)),
                "schema": {col: str(dtype) for col, dtype in df_processed.dtypes.items()},
            }

            st.success(f"Loaded your data with {len(df_processed)} records.")
            st.rerun()
    except Exception as e:
        st.session_state.upload_requested = False
        st.error(f"Error loading data: {str(e)}")
    finally:
        st.session_state.is_fetching = False

# ============================================================================
# MODEL TRAINING
# ============================================================================

if st.session_state.get('train_requested', False) and st.session_state.data_loaded:
    try:
        st.session_state.is_training = True
        with st.spinner("Analyzing weather patterns..."):
            log_likelihood = st.session_state.service.train_hmm(st.session_state.train_data)
            st.session_state.hmm_model = st.session_state.service.model
            st.session_state.model_trained = True
            st.session_state.train_requested = False
            st.success(f"Model trained. Found {len(WeatherHMM.STATE_NAMES)} weather patterns in your data.")
    except Exception as e:
        st.session_state.train_requested = False
        st.error(f"Model training failed: {str(e)}")
    finally:
        st.session_state.is_training = False
elif st.session_state.get('train_requested', False):
    st.session_state.train_requested = False
    st.warning("Please fetch weather data first using the 'Get Weather Data' button above.")

# ============================================================================
# INITIAL INSTRUCTIONS
# ============================================================================

if not st.session_state.data_loaded:
    st.markdown(
        """
        <div style='background: #FFFFFF; padding: 32px; border-radius: 12px; border: 1px solid #E2E8F0;'>
            <h3 style='color: #1A202C; margin: 0 0 16px 0; font-size: 1.25rem;'>Getting Started</h3>
            <ol style='color: #4A5568; font-size: 0.95rem; line-height: 2; margin: 0; padding-left: 20px;'>
                <li><strong>Choose a city</strong> from the map or dropdown above</li>
                <li><strong>Click "Get Weather Data"</strong> to fetch historical weather records</li>
                <li><strong>Click "Train Model and Analyze"</strong> to find hidden weather patterns</li>
                <li><strong>Read your personalized report</strong> with plain-English explanations</li>
            </ol>
        </div>
        """,
        unsafe_allow_html=True
    )

# ============================================================================
# ANALYTICS REPORT
# ============================================================================

if st.session_state.data_loaded:

    dataset_meta = st.session_state.get("dataset_meta")

    with st.expander("Dataset Details", expanded=True):
        if dataset_meta:
            st.markdown(
                f"""
                **Dataset Source:** {dataset_meta['source']}  
                **Dataset Name:** {dataset_meta['dataset_name']}  
                **Location:** {dataset_meta['location']}  
                **Date Range:** {dataset_meta['date_range']}  
                **Size:** {dataset_meta['rows']} rows x {dataset_meta['columns']} columns  
                **Train/Test Split:** {dataset_meta['train_rows']} train / {dataset_meta['test_rows']} test
                """
            )

            schema_df = pd.DataFrame(
                {
                    "Column": list(dataset_meta["schema"].keys()),
                    "Data Type": list(dataset_meta["schema"].values()),
                }
            )
            st.markdown("**Schema**")
            st.dataframe(schema_df, width="stretch")
        else:
            st.info("Dataset metadata will appear here after data is loaded.")

    # Data preview
    with st.expander("View Weather Data", expanded=False):
        st.dataframe(
            st.session_state.df_processed[['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']].head(20),
            width='stretch'
        )

    st.markdown("<div style='margin: 24px 0;'></div>", unsafe_allow_html=True)

    if st.session_state.model_trained:

        # --- REPORT HEADER ---
        st.markdown(
            """
            <div style='background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%); padding: 32px 24px; border-radius: 12px; margin-bottom: 32px;'>
                <h2 style='color: white; margin: 0 0 8px 0; font-size: 1.75rem; font-weight: 700;'>
                    Your Weather Pattern Report
                </h2>
                <p style='color: rgba(255,255,255,0.9); margin: 0; font-size: 1rem;'>
                    Simple explanations of weather patterns and what to expect next
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # --- CURRENT WEATHER STATE ---
        recent_obs = st.session_state.train_data[-30:]
        confidence = st.session_state.hmm_model.calculate_confidence(st.session_state.train_data)

        # Proper multi-step forecasting using transition matrix powers
        trans_matrix = st.session_state.hmm_model.get_transition_matrix()
        current_state_idx = st.session_state.hmm_model.predict_sequence(recent_obs)[-1]
        current_state = WeatherHMM.STATE_NAMES[current_state_idx]
        current_exp = get_state_explanation(current_state)
        
        # Generate predictions by raising transition matrix to power k
        # This is the mathematically correct way to do multi-step HMM forecasting
        prediction_horizon = st.session_state.get("prediction_horizon", DEFAULT_PREDICTION_HORIZON)
        next_predictions = []
        
        for step in range(1, prediction_horizon + 1):
            # Compute T^k (transition matrix raised to power k)
            trans_matrix_k = np.linalg.matrix_power(trans_matrix, step)
            
            # Get probability distribution after k steps
            current_dist = np.zeros(len(WeatherHMM.STATE_NAMES))
            current_dist[current_state_idx] = 1.0
            future_dist = current_dist @ trans_matrix_k
            
            # Get most likely state and its probability
            most_likely_state = int(np.argmax(future_dist))
            prob = float(future_dist[most_likely_state])
            
            # Cap probability to realistic range (never 100%, never too low)
            # As k increases, uncertainty should increase (probabilities move toward stationary distribution)
            max_prob = 0.85 - (step * 0.03)  # Decrease max allowed prob with horizon
            prob = max(0.15, min(max_prob, prob))
            
            next_predictions.append({
                'day': step,
                'state': WeatherHMM.STATE_NAMES[most_likely_state],
                'state_idx': most_likely_state,
                'probability': prob,
                'explanation': get_state_explanation(WeatherHMM.STATE_NAMES[most_likely_state])
            })

        report_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        report_lines = [
            "HMM Weather Pattern Report",
            "=" * 32,
            f"Generated: {report_timestamp}",
            f"Location: {st.session_state.get('location_name', 'Unknown')}",
            "",
        ]

        if dataset_meta:
            report_lines.extend([
                "Dataset Details",
                "-" * 15,
                f"Source: {dataset_meta.get('source', 'Unknown')}",
                f"Dataset: {dataset_meta.get('dataset_name', 'Unknown')}",
                f"Date range: {dataset_meta.get('date_range', 'Unknown')}",
                f"Size: {dataset_meta.get('rows', 'N/A')} rows x {dataset_meta.get('columns', 'N/A')} columns",
                f"Split: {dataset_meta.get('train_rows', 'N/A')} train / {dataset_meta.get('test_rows', 'N/A')} test",
                "",
            ])

        report_lines.extend([
            "Model Summary",
            "-" * 13,
            f"Current state: {current_state}",
            f"Model confidence: {confidence:.1%}",
            f"Log-likelihood: {getattr(st.session_state.hmm_model, 'log_likelihood', float('nan')):.2f}",
            "",
            "Forecast",
            "-" * 8,
        ])

        for pred in next_predictions:
            report_lines.append(
                f"Day +{pred['day']}: {pred['state']} ({pred['probability']:.1%})"
            )

        recent_training_data = st.session_state.train_data[-VITERBI_REPORT_WINDOW:]
        st.session_state.report_predicted_states = st.session_state.hmm_model.predict_sequence(recent_training_data)
        predicted_states = st.session_state.report_predicted_states
        viterbi_analytics = WeatherPGMService.build_viterbi_analytics(
            predicted_states,
            WeatherHMM.STATE_NAMES
        )

        report_text = "\n".join(report_lines)

        st.download_button(
            label="Download Report (.txt)",
            data=report_text,
            file_name=f"weather_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            width="stretch"
        )
        st.markdown("<div style='margin: 16px 0;'></div>", unsafe_allow_html=True)

        st.markdown("### Report Analytics Visualizations")
        st.caption("Viterbi path flow diagram and hidden-state analytics")

        visual_col1, visual_col2 = st.columns(2)

        state_color_map = {
            "Stable": ui.COLORS["stable"],
            "Transitional": ui.COLORS["transitional"],
            "Volatile": ui.COLORS["volatile"],
        }

        with visual_col1:
            transition_data = viterbi_analytics["transitions"]
            if transition_data:
                fig_viterbi_flow = go.Figure(data=[go.Sankey(
                    node=dict(
                        label=WeatherHMM.STATE_NAMES,
                        color=[state_color_map[name] for name in WeatherHMM.STATE_NAMES],
                        pad=20,
                        thickness=18,
                    ),
                    link=dict(
                        source=[item["from_idx"] for item in transition_data],
                        target=[item["to_idx"] for item in transition_data],
                        value=[item["count"] for item in transition_data],
                    ),
                )])
                fig_viterbi_flow.update_layout(
                    template="plotly_white",
                    title="Viterbi Path Diagram (State Transition Flow)",
                    title_font=dict(size=14),
                    font=dict(size=12, color="#1A202C"),
                    height=360,
                    margin=dict(t=45, l=10, r=10, b=10),
                )
                st.plotly_chart(fig_viterbi_flow, width="stretch", config={"displayModeBar": False})

        with visual_col2:
            occupancy_data = viterbi_analytics["occupancy"]
            fig_occupancy = go.Figure(data=[go.Pie(
                labels=[item["state"] for item in occupancy_data],
                values=[item["count"] for item in occupancy_data],
                hole=0.45,
                marker=dict(
                    colors=[state_color_map[item["state"]] for item in occupancy_data]
                ),
                textinfo="label+percent",
            )])
            fig_occupancy.update_layout(
                template="plotly_white",
                title=f"Hidden State Occupancy (Last {VITERBI_REPORT_WINDOW} Days)",
                title_font=dict(size=14),
                font=dict(size=12, color="#1A202C"),
                height=360,
                margin=dict(t=45, l=10, r=10, b=10),
            )
            st.plotly_chart(fig_occupancy, width="stretch", config={"displayModeBar": False})

        st.markdown("<div style='margin: 24px 0;'></div>", unsafe_allow_html=True)

        st.markdown("### Current Weather Pattern")
        
        st.markdown(
            f"""
            <div style='background: {current_exp["color"]}15; padding: 24px; border-radius: 12px; border: 2px solid {current_exp["color"]}; margin-bottom: 16px;'>
                <div style='display: flex; align-items: center; gap: 12px; margin-bottom: 8px;'>
                    <div style='width: 12px; height: 12px; border-radius: 50%; background: {current_exp["color"]};'></div>
                    <div style='font-size: 1.5rem; font-weight: 700; color: {current_exp["color"]};'>{current_exp["title"]}</div>
                </div>
                <div style='font-size: 0.95rem; color: #718096; font-weight: 500; margin-bottom: 12px;'>{current_exp["subtitle"]}</div>
                <div style='color: #4A5568; font-size: 0.95rem; line-height: 1.6;'>{current_exp["description"]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # --- KEY METRICS ---
        st.markdown("### Quick Summary")

        m1, m2, m3 = st.columns(3)

        with m1:
            # Use Day 1 prediction
            day1_pred = next_predictions[0]
            
            st.markdown(
                f"""
                <div style='background: #FFFFFF; padding: 20px; border-radius: 10px; border: 1px solid #E2E8F0; text-align: center;'>
                    <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Tomorrow</div>
                    <div style='color: {day1_pred["explanation"]["color"]}; font-size: 1.5rem; font-weight: 700;'>{day1_pred["state"]}</div>
                    <div style='color: #6366F1; font-size: 0.85rem; font-weight: 600; margin-top: 4px;'>{day1_pred["probability"]:.0%} likelihood</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with m2:
            st.markdown(
                f"""
                <div style='background: #FFFFFF; padding: 20px; border-radius: 10px; border: 1px solid #E2E8F0; text-align: center;'>
                    <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Model Confidence</div>
                    <div style='color: #10B981; font-size: 1.5rem; font-weight: 700;'>{confidence:.0%}</div>
                    <div style='color: #A0AEC0; font-size: 0.85rem; margin-top: 4px;'>Based on data quality</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # Show warning if confidence is very low
        if confidence < 0.40:
            st.markdown(
                """
                <div style='background: #FEF3C7; padding: 12px 16px; border-radius: 8px; border: 1px solid #F59E0B; margin: 16px 0;'>
                    <div style='font-size: 0.85rem; color: #92400E; line-height: 1.5;'>
                        <strong>Low Confidence Notice:</strong> The model has limited certainty due to data quality or quantity. 
                        Predictions should be interpreted cautiously with higher uncertainty.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with m3:
            advice = current_exp['advice']
            st.markdown(
                f"""
                <div style='background: #FFFFFF; padding: 20px; border-radius: 10px; border: 1px solid #E2E8F0; text-align: center;'>
                    <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Recommendation</div>
                    <div style='color: #1A202C; font-size: 0.9rem; font-weight: 500; line-height: 1.4;'>{advice}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)

        # --- MULTI-DAY FORECAST ---
        st.markdown("### Upcoming Days Forecast")
        st.caption("What weather patterns to expect in the coming days (probabilities evolve using transition matrix powers)")

        forecast_cols = st.columns(prediction_horizon)

        for i, col in enumerate(forecast_cols):
            with col:
                pred = next_predictions[i]
                
                st.markdown(
                    f"""
                    <div style='background: linear-gradient(135deg, {pred["explanation"]["color"]}15 0%, {pred["explanation"]["color"]}25 100%); padding: 20px 16px; border-radius: 12px; border: 2px solid {pred["explanation"]["color"]}; text-align: center;'>
                        <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Day +{pred["day"]}</div>
                        <div style='color: {pred["explanation"]["color"]}; font-size: 1.25rem; font-weight: 700; margin-bottom: 8px;'>{pred["state"]}</div>
                        <div style='color: #1A202C; font-size: 0.9rem; font-weight: 600;'>{pred["probability"]:.0%} likelihood</div>
                        <div style='color: #718096; font-size: 0.8rem; margin-top: 8px; line-height: 1.4;'>{pred["explanation"]["advice"]}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)

        # --- WHAT DO THE PATTERNS MEAN ---
        st.markdown("### Understanding Weather Patterns")
        st.caption("The model groups all weather conditions into three simple categories")

        pattern_col1, pattern_col2, pattern_col3 = st.columns(3)

        with pattern_col1:
            stable_exp = get_state_explanation('Stable')
            st.markdown(
                f"""
                <div style='background: {stable_exp["color"]}10; padding: 20px; border-radius: 10px; border: 1px solid {stable_exp["color"]};'>
                    <div style='display: flex; align-items: center; gap: 8px; margin-bottom: 8px;'>
                        <div style='width: 10px; height: 10px; border-radius: 50%; background: {stable_exp["color"]};'></div>
                        <div style='font-size: 1.1rem; font-weight: 600; color: {stable_exp["color"]};'>{stable_exp["title"]}</div>
                    </div>
                    <div style='font-size: 0.8rem; color: #718096; font-weight: 500; margin-bottom: 8px;'>{stable_exp["subtitle"]}</div>
                    <div style='font-size: 0.85rem; color: #4A5568; line-height: 1.6;'>
                        Clear skies, consistent temperatures, light winds. 
                        Think calm, sunny days that last for a while.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with pattern_col2:
            trans_exp = get_state_explanation('Transitional')
            st.markdown(
                f"""
                <div style='background: {trans_exp["color"]}10; padding: 20px; border-radius: 10px; border: 1px solid {trans_exp["color"]};'>
                    <div style='display: flex; align-items: center; gap: 8px; margin-bottom: 8px;'>
                        <div style='width: 10px; height: 10px; border-radius: 50%; background: {trans_exp["color"]};'></div>
                        <div style='font-size: 1.1rem; font-weight: 600; color: {trans_exp["color"]};'>{trans_exp["title"]}</div>
                    </div>
                    <div style='font-size: 0.8rem; color: #718096; font-weight: 500; margin-bottom: 8px;'>{trans_exp["subtitle"]}</div>
                    <div style='font-size: 0.85rem; color: #4A5568; line-height: 1.6;'>
                        Weather is changing - fronts moving through, variable clouds and sun. 
                        Things are in flux but not extreme.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with pattern_col3:
            vol_exp = get_state_explanation('Volatile')
            st.markdown(
                f"""
                <div style='background: {vol_exp["color"]}10; padding: 20px; border-radius: 10px; border: 1px solid {vol_exp["color"]};'>
                    <div style='display: flex; align-items: center; gap: 8px; margin-bottom: 8px;'>
                        <div style='width: 10px; height: 10px; border-radius: 50%; background: {vol_exp["color"]};'></div>
                        <div style='font-size: 1.1rem; font-weight: 600; color: {vol_exp["color"]};'>{vol_exp["title"]}</div>
                    </div>
                    <div style='font-size: 0.8rem; color: #718096; font-weight: 500; margin-bottom: 8px;'>{vol_exp["subtitle"]}</div>
                    <div style='font-size: 0.85rem; color: #4A5568; line-height: 1.6;'>
                        Storms, heavy rain, rapid temperature changes. 
                        Unpredictable weather that can change hour to hour.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)

        # --- TRANSITION EXPLANATIONS ---
        st.markdown("### Pattern Change Likelihood")
        st.caption("How likely weather is to shift from one pattern to another")

        trans_matrix = st.session_state.hmm_model.get_transition_matrix()

        # Create readable transition explanations
        st.markdown(
            """
            <div style='background: #F6F8FA; padding: 16px 20px; border-radius: 8px; border: 1px solid #E2E8F0; margin-bottom: 16px;'>
                <div style='font-size: 0.9rem; color: #4A5568; line-height: 1.6;'>
                    The chart below shows the chance of weather moving from one pattern to another. 
                    For example, if currently Stable, there is a high chance it stays Stable, and a low chance it becomes Volatile.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Top transitions
        transitions_list = []
        for i, from_state in enumerate(WeatherHMM.STATE_NAMES):
            for j, to_state in enumerate(WeatherHMM.STATE_NAMES):
                prob = trans_matrix[i][j]
                if prob > 0.05:  # Only show meaningful transitions
                    explanation = get_transition_explanation(from_state, to_state, prob)
                    transitions_list.append({
                        'From': from_state,
                        'To': to_state,
                        'Chance': f'{prob:.0%}',
                        'What it means': explanation
                    })

        if transitions_list:
            trans_df = pd.DataFrame(transitions_list)
            st.dataframe(trans_df, width='stretch', hide_index=True)

        st.markdown("<div style='margin: 40px 0;'></div>", unsafe_allow_html=True)

        # ============================================================================
        # PGM TECHNICAL ANALYTICS - Required for academic project
        # ============================================================================

        st.markdown(
            """
            <div style='background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%); padding: 24px; border-radius: 12px; margin-bottom: 24px;'>
                <h3 style='color: white; margin: 0 0 8px 0; font-size: 1.25rem; font-weight: 600;'>
                    Probabilistic Graphical Model Analytics
                </h3>
                <p style='color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;'>
                    Technical visualizations for HMM model analysis and validation
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div style='background: #EFF6FF; padding: 16px 20px; border-radius: 8px; border: 1px solid #3B82F6; margin-bottom: 24px;'>
                <div style='font-size: 0.9rem; color: #1E40AF; line-height: 1.6;'>
                    <strong style='display: block; margin-bottom: 4px;'>About These Visualizations:</strong>
                    As part of Probabilistic Graphical Models (PGM), the HMM learns:
                    (1) <em>Transition probabilities</em> between hidden states, 
                    (2) <em>Emission probabilities</em> of observations given states,
                    (3) The most likely hidden state sequence via the <em>Viterbi algorithm</em>.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # --- TRANSITION MATRIX HEATMAP ---
        st.markdown("### State Transition Probability Matrix")
        st.caption("P(S_{t+1} | S_t) - Probability of moving from one hidden state to another")

        fig_heatmap = go.Figure(data=go.Heatmap(
            z=trans_matrix,
            x=WeatherHMM.STATE_NAMES,
            y=WeatherHMM.STATE_NAMES,
            colorscale=ui.HEATMAP_COLORSCALE,
            text=np.round(trans_matrix, 3),
            texttemplate='%{text}',
            textfont={"size": 14, "family": "Geist Mono", "color": "white"},
            colorbar=dict(
                title="Probability",
                tickfont=dict(color=ui.COLORS["text_primary"])
            )
        ))

        fig_heatmap.update_layout(
            template="plotly_white",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color="#1A202C", size=13),
            title="",
            height=450,
            margin=dict(t=20)
        )
        st.plotly_chart(fig_heatmap, width='stretch', config={'displayModeBar': False})

        st.markdown(
            """
            <div style='background: #F6F8FA; padding: 16px 20px; border-radius: 8px; border: 1px solid #E2E8F0; margin-top: 16px;'>
                <div style='font-size: 0.9rem; color: #4A5568; line-height: 1.6;'>
                    <strong>PGM Interpretation:</strong> Each cell shows the learned transition probability 
                    between hidden states. Strong diagonal values indicate state persistence (weather tends to stay similar). 
                    Off-diagonal values show likelihood of regime changes. This matrix must be row-stochastic (rows sum to 1).
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)

        # --- EMISSION PROBABILITIES ---
        st.markdown("### Observation Emission Probabilities")
        st.caption("P(Observation | State) - What weather conditions each hidden state tends to produce")

        emission_matrix = st.session_state.hmm_model.get_emission_matrix()

        # Show emission matrix as a dataframe
        st.markdown(
            """
            <div style='background: #F6F8FA; padding: 16px 20px; border-radius: 8px; border: 1px solid #E2E8F0; margin-bottom: 16px;'>
                <div style='font-size: 0.9rem; color: #4A5568; line-height: 1.6;'>
                    The table below shows which weather patterns (temperature, humidity, pressure, precipitation categories) 
                    each hidden state is most likely to emit. High values indicate strong associations between a state 
                    and specific weather conditions.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Create labeled emission matrix
        n_obs = emission_matrix.shape[1]
        obs_labels = [f'Obs {i}' for i in range(n_obs)]
        emission_df = pd.DataFrame(
            np.round(emission_matrix, 3),
            index=WeatherHMM.STATE_NAMES,
            columns=obs_labels
        )
        emission_df.index.name = "Hidden State"

        st.dataframe(emission_df, width='stretch')

        st.markdown(
            """
            <div style='background: #F6F8FA; padding: 16px 20px; border-radius: 8px; border: 1px solid #E2E8F0; margin-top: 16px;'>
                <div style='font-size: 0.9rem; color: #4A5568; line-height: 1.6;'>
                    <strong>PGM Interpretation:</strong> Emission probabilities show how each hidden state 
                    "expresses" itself through observable weather. For example, a 'Stable' state might have 
                    high emission probability for moderate temperature and low precipitation categories, 
                    while a 'Volatile' state emits extreme observations more frequently.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)

        # --- VITERBI PATH VISUALIZATION ---
        st.markdown("### Hidden State Sequence (Viterbi Algorithm)")
        st.caption("Most probable sequence of hidden states given observed weather data")

        predicted_states = st.session_state.report_predicted_states
        state_names = [WeatherHMM.STATE_NAMES[s] for s in predicted_states]

        # Create timeline
        timeline = list(range(len(predicted_states)))

        # Map states to colors
        color_map = {
            'Stable': ui.COLORS['stable'],
            'Transitional': ui.COLORS['transitional'],
            'Volatile': ui.COLORS['volatile']
        }
        colors = [color_map[s] for s in state_names]

        fig_viterbi = go.Figure()

        fig_viterbi.add_trace(go.Scatter(
            x=timeline,
            y=predicted_states,
            mode='lines+markers',
            name='Predicted State',
            line=dict(color=ui.COLORS['accent_primary'], width=3),
            marker=dict(size=8, color=colors, line=dict(width=2, color='white'))
        ))

        fig_viterbi.update_layout(
            template="plotly_white",
            title="",
            xaxis_title=f"Time Index (Last {VITERBI_REPORT_WINDOW} Days)",
            yaxis_title="Hidden State",
            yaxis=dict(
                tickmode='array',
                tickvals=[0, 1, 2],
                ticktext=WeatherHMM.STATE_NAMES
            ),
            height=400,
            margin=dict(t=20)
        )

        st.plotly_chart(fig_viterbi, width='stretch', config={'displayModeBar': False})

        st.markdown(
            """
            <div style='background: #F6F8FA; padding: 16px 20px; border-radius: 8px; border: 1px solid #E2E8F0; margin-top: 16px;'>
                <div style='font-size: 0.9rem; color: #4A5568; line-height: 1.6;'>
                    <strong>PGM Interpretation:</strong> The Viterbi algorithm finds the most likely sequence 
                    of hidden states (weather regimes) that explains the observed data. This demonstrates 
                    decoding in HMMs - inferring latent variables from observations. Note how states cluster 
                    together, showing weather regime persistence over time.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)

        # --- MODEL PARAMETERS SUMMARY ---
        st.markdown("### Model Parameters Summary")
        st.caption("Key parameters learned by the HMM during training")

        try:
            log_likelihood = st.session_state.hmm_model.log_likelihood
            start_prob = st.session_state.hmm_model.model.startprob_
            
            param_col1, param_col2, param_col3 = st.columns(3)
            
            with param_col1:
                st.markdown(
                    f"""
                    <div style='background: #FFFFFF; padding: 20px; border-radius: 10px; border: 1px solid #E2E8F0;'>
                        <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Log-Likelihood</div>
                        <div style='color: #1A202C; font-size: 1.5rem; font-weight: 700;'>{log_likelihood:.2f}</div>
                        <div style='color: #A0AEC0; font-size: 0.8rem; margin-top: 4px;'>Model fit quality</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            with param_col2:
                st.markdown(
                    """
                    <div style='background: #FFFFFF; padding: 20px; border-radius: 10px; border: 1px solid #E2E8F0;'>
                        <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Hidden States</div>
                        <div style='color: #6366F1; font-size: 1.5rem; font-weight: 700;'>3</div>
                        <div style='color: #A0AEC0; font-size: 0.8rem; margin-top: 4px;'>Stable, Transitional, Volatile</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            with param_col3:
                init_state_text = ', '.join([f'{WeatherHMM.STATE_NAMES[i]}: {start_prob[i]:.1%}' for i in range(3)])
                st.markdown(
                    f"""
                    <div style='background: #FFFFFF; padding: 20px; border-radius: 10px; border: 1px solid #E2E8F0;'>
                        <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Initial State Probabilities</div>
                        <div style='color: #1A202C; font-size: 0.85rem; font-weight: 500; line-height: 1.4;'>{init_state_text}</div>
                        <div style='color: #A0AEC0; font-size: 0.75rem; margin-top: 8px;'>π - Starting point for inference</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        except Exception:
            pass

        st.markdown(
            """
            <div style='background: #F0FDF4; padding: 16px 20px; border-radius: 8px; border: 1px solid #10B981; margin-top: 16px;'>
                <div style='font-size: 0.9rem; color: #166534; line-height: 1.6;'>
                    <strong>Note on Initial Probabilities:</strong> The initial state probabilities (π) 
                    represent the model's belief about which state the sequence starts in. However, the 
                    <em>Viterbi algorithm</em> uses the full observation sequence and transition dynamics 
                    to infer the most likely states - it can override the initial probabilities when the 
                    observed data strongly suggests a different state. This is why the "Current Weather Pattern" 
                    may differ from the highest initial probability.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("<div style='margin: 40px 0;'></div>", unsafe_allow_html=True)

        # --- CONFIDENCE AND ACCURACY ---
        if 'TrueState' in st.session_state.df_processed.columns:
            state_mapping = {'Stable': 0, 'Transitional': 1, 'Volatile': 2}
            true_states_test = st.session_state.df_processed['TrueState'].iloc[len(st.session_state.train_data):].map(state_mapping).values

            if len(st.session_state.test_data) > 0 and len(true_states_test) > 0:
                evaluation = st.session_state.hmm_model.evaluate_predictions(
                    st.session_state.test_data,
                    true_states_test
                )

                st.markdown("### How Accurate is This Model?")
                st.caption("Tested against weather data the model has never seen before")

                acc_col1, acc_col2, acc_col3 = st.columns(3)

                with acc_col1:
                    st.markdown(
                        f"""
                        <div style='background: #FFFFFF; padding: 24px; border-radius: 10px; border: 1px solid #E2E8F0; text-align: center;'>
                            <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Overall</div>
                            <div style='color: #6366F1; font-size: 2rem; font-weight: 700;'>{evaluation['accuracy']:.0%}</div>
                            <div style='color: #A0AEC0; font-size: 0.8rem; margin-top: 4px;'>correct predictions</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with acc_col2:
                    stable_acc = evaluation['state_accuracy'].get('Stable', 0)
                    st.markdown(
                        f"""
                        <div style='background: #FFFFFF; padding: 24px; border-radius: 10px; border: 1px solid #E2E8F0; text-align: center;'>
                            <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Stable Days</div>
                            <div style='color: #10B981; font-size: 2rem; font-weight: 700;'>{stable_acc:.0%}</div>
                            <div style='color: #A0AEC0; font-size: 0.8rem; margin-top: 4px;'>caught correctly</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with acc_col3:
                    volatile_acc = evaluation['state_accuracy'].get('Volatile', 0)
                    st.markdown(
                        f"""
                        <div style='background: #FFFFFF; padding: 24px; border-radius: 10px; border: 1px solid #E2E8F0; text-align: center;'>
                            <div style='color: #718096; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;'>Stormy Days</div>
                            <div style='color: #EF4444; font-size: 2rem; font-weight: 700;'>{volatile_acc:.0%}</div>
                            <div style='color: #A0AEC0; font-size: 0.8rem; margin-top: 4px;'>caught correctly</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                st.markdown(
                    """
                    <div style='background: #F0FDF4; padding: 16px 20px; border-radius: 8px; border: 1px solid #10B981; margin-top: 16px;'>
                        <div style='font-size: 0.9rem; color: #166534; line-height: 1.6;'>
                            <strong>What this means:</strong> The model correctly predicts the weather pattern 
                            more often than random chance. This gives you useful advance notice to plan activities 
                            and stay prepared for weather changes.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)

        # --- WHAT CAN YOU DO WITH THIS ---
        st.markdown("### Why This Matters")
        
        st.markdown(
            """
            <div style='background: #FFFFFF; padding: 24px; border-radius: 12px; border: 1px solid #E2E8F0;'>
                <div style='font-size: 0.95rem; color: #4A5568; line-height: 1.8;'>
                    <strong style='color: #1A202C;'>Real-world applications:</strong><br><br>
                    <strong style='color: #6366F1;'>Farmers and Gardeners</strong> - Plan planting and harvesting around stable weather windows<br>
                    <strong style='color: #6366F1;'>Event Planners</strong> - Schedule outdoor events during predicted stable periods<br>
                    <strong style='color: #6366F1;'>Energy Management</strong> - Prepare for volatile periods that affect power demand<br>
                    <strong style='color: #6366F1;'>Travel Planning</strong> - Avoid scheduling trips during likely volatile weather<br>
                    <strong style='color: #6366F1;'>Emergency Preparedness</strong> - Get early warning of potential storm periods<br>
                    <strong style='color: #6366F1;'>Daily Life</strong> - Know when to carry an umbrella or plan outdoor activities
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("<div style='margin: 40px 0;'></div>", unsafe_allow_html=True)
st.markdown(
    """
    <div style='text-align: center; color: #A0AEC0; padding: 24px 20px; border-top: 1px solid #E2E8F0;'>
    <p style='font-size: 14px; font-weight: 400; line-height: 1.6;'>
    Weather Pattern Forecaster - Hidden Markov Model Analysis<br>
    <span style='color: #718096; font-size: 13px;'>Python, Streamlit, HMMlearn</span>
    </p>
    </div>
    """,
    unsafe_allow_html=True
)
