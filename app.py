"""
HMM Weather State Predictor - Streamlit Application
Modern Brutalist Dark UI for Weather Prediction using Hidden Markov Models
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date, timedelta
from pathlib import Path
import json
import io
import sys
import traceback

# --- Global error listener for Streamlit ---
def global_streamlit_error_listener(func):
    def wrapper(*args, **kwargs):
        try:
            func(*args, **kwargs)
        except Exception as e:
            tb = traceback.format_exc()
            import streamlit as st
            st.error(f"An error occurred:\n\n{e}\n\nTraceback:\n{tb}\n\nThis error was captured by the global error listener. Please check the code at the location indicated above.")
    return wrapper

# Import custom modules
from src.application_service import WeatherPGMService
from src.model_engine import WeatherHMM
from src import ui_config as ui

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

@global_streamlit_error_listener
def main():
    st.set_page_config(
        page_title="HMM Weather Predictor",
        page_icon="☁️",
        layout="wide",
        initial_sidebar_state="collapsed" 
    )

    # (The rest of the code will be indented under main())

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

# ============================================================================
# INJECT CUSTOM CSS
# ============================================================================

st.markdown(ui.BRUTALIST_CSS, unsafe_allow_html=True)

# ============================================================================
# HEADER
# ============================================================================

from datetime import datetime

# Hero Section
st.markdown(
    """
    <div style='background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%); padding: 48px 32px; border-radius: 16px; margin-bottom: 32px;'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem; font-weight: 700; letter-spacing: -0.02em;'>
            Weather Regime Change Detection
        </h1>
        <p style='color: rgba(255,255,255,0.9); margin-top: 12px; font-size: 1.125rem; font-weight: 400;'>
            Probabilistic forecasting using Hidden Markov Models
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# Info Cards
col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        <div style='background: #FFFFFF; padding: 24px; border-radius: 12px; border: 1px solid #E2E8F0;'>
            <h3 style='color: #1A202C; margin: 0 0 12px 0; font-size: 1.125rem; font-weight: 600;'>Problem Statement</h3>
            <p style='color: #4A5568; margin: 0; font-size: 0.875rem; line-height: 1.6;'>
                Sudden weather regime shifts impact agriculture, energy, and planning. 
                This system detects regime changes and forecasts future states using interpretable probabilistic methods.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div style='background: #FFFFFF; padding: 24px; border-radius: 12px; border: 1px solid #E2E8F0;'>
            <h3 style='color: #1A202C; margin: 0 0 12px 0; font-size: 1.125rem; font-weight: 600;'>PGM Approach</h3>
            <p style='color: #4A5568; margin: 0; font-size: 0.875rem; line-height: 1.6;'>
                Hidden Markov Model learns transition probabilities between weather regimes (Stable, Transitional, Volatile). 
                Viterbi algorithm infers the most likely sequence of hidden states.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<div style='margin-bottom: 24px;'></div>", unsafe_allow_html=True)

# Display current date and time for all locations
import pytz

import time

location_timezones = {
    "London": "Europe/London",
    "Mumbai": "Asia/Kolkata",
    "New York": "America/New_York",
    "Tokyo": "Asia/Tokyo",
}

def render_live_time(selected_city):
    import streamlit as st
    import pytz
    import datetime as dt
    try:
        import streamlit_autorefresh
        streamlit_autorefresh.st_autorefresh(interval=1000, key="live_clock")
    except ImportError:
        pass  # If streamlit_autorefresh is not installed, just show static time

    tz = location_timezones[selected_city]
    now_local = dt.datetime.now(pytz.timezone(tz))
    now_utc = dt.datetime.utcnow()
    st.markdown(
        f'''
        <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 20px 24px; margin-bottom: 20px;">
            <span style="font-size: 16px; font-weight: 600; color: #1A202C;">Current Date and Time</span>
            <table style="width: 100%; margin-top: 12px; border-collapse: collapse;">
                <thead>
                    <tr style="background: #F6F8FA;">
                        <th style="text-align: left; padding: 8px 16px; color: #4A5568; font-weight: 500; font-size: 14px;">City</th>
                        <th style="text-align: left; padding: 8px 16px; color: #4A5568; font-weight: 500; font-size: 14px;">Local Date & Time</th>
                        <th style="text-align: left; padding: 8px 16px; color: #4A5568; font-weight: 500; font-size: 14px;">Timezone</th>
                        <th style="text-align: left; padding: 8px 16px; color: #4A5568; font-weight: 500; font-size: 14px;">UTC Time</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td style='padding: 8px 16px; font-weight: 600; color: #1A202C;'>{selected_city}</td>
                        <td style='padding: 8px 16px; color: #4A5568;'>{now_local.strftime('%Y-%m-%d %H:%M:%S')}</td>
                        <td style='padding: 8px 16px; color: #4A5568;'>{tz}</td>
                        <td style='padding: 8px 16px; color: #4A5568;'>{now_utc.strftime('%Y-%m-%d %H:%M:%S')}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        ''',
        unsafe_allow_html=True
    )

# The city selection happens later, so we defer rendering until after location_name is set.
# ============================================================================
# SIDEBAR - CONTROLS
# ============================================================================

# ============================================================================
# MAIN CONTROLS SECTION
# ============================================================================

# Create the configuration container
with st.expander("⚙️ Configuration and Model Controls", expanded=True):
    
    # Location options dictionary
    location_options = {
        "London": (51.5072, -0.1276),
        "Mumbai": (19.0760, 72.8777),
        "New York": (40.7128, -74.0060),
        "Tokyo": (35.6762, 139.6503),
    }
    
    # Data Source Selection First
    st.markdown("### 📊 Data Source")
    data_source = st.radio(
        "Choose your data source:",
        ["Open-Meteo Historical API", "Upload Academic CSV"],
        horizontal=True
    )
    
    st.markdown("<div style='margin: 24px 0;'></div>", unsafe_allow_html=True)
    
    uploaded_data = None
    
    if data_source == "Upload Academic CSV":
        # CSV Upload Section
        col_info, col_upload = st.columns([2, 1])
        
        with col_info:
            st.markdown(
                """
                **CSV Template Required:**  
                The uploaded CSV must contain the following columns (case-sensitive):  
                - `Date` (YYYY-MM-DD)
                - `Temp` (°C)
                - `Humidity` (%)
                - `Pressure` (hPa)
                - `Precipitation` (mm)
                """
            )
        
        with col_upload:
            uploaded_data = st.file_uploader(
                "Upload Weather CSV",
                type=["csv"],
                label_visibility="collapsed"
            )
            
    else:
        # Open-Meteo API Section
        # MAP FIRST (above selections)
        st.markdown("### 🗺️ Select Location")
        st.caption("Click on a marker to select a location or use the dropdown below")
        
        import streamlit_folium
        import folium
        
        # Get current location
        location_keys = list(location_options.keys())
        default_index = 0
        if "pending_location" in st.session_state:
            try:
                default_index = location_keys.index(st.session_state["pending_location"])
            except ValueError:
                default_index = 0
            del st.session_state["pending_location"]
        
        # Use session state to get location_name or default to first
        if "location_select" in st.session_state:
            location_name = st.session_state["location_select"]
        else:
            location_name = location_keys[default_index]
        
        lat, lon = location_options[location_name]
        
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
        
        map_data = streamlit_folium.st_folium(m, width=None, height=400, returned_objects=["last_object_clicked"])
        
        if map_data and map_data.get("last_object_clicked"):
            clicked_lat = map_data["last_object_clicked"]["lat"]
            clicked_lon = map_data["last_object_clicked"]["lng"]
            for city, (clat, clon) in location_options.items():
                if abs(clicked_lat - clat) < 0.1 and abs(clicked_lon - clon) < 0.1 and city != location_name:
                    st.session_state["pending_location"] = city
                    st.rerun()
                    break
        
        st.markdown("<div style='margin: 24px 0;'></div>", unsafe_allow_html=True)
        
        # NOW SELECTIONS BELOW THE MAP
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("### 📍 Location & Time Range")
            
            # Location selectbox
            location_name = st.selectbox(
                "Location:",
                location_keys,
                index=default_index,
                key="location_select"
            )
            lat, lon = location_options[location_name]
            
            # Live time display for selected location and UTC (always in sync)
            try:
                render_live_time(location_name)
            except Exception:
                pass
            
            # Date inputs
            default_end = date.today() - timedelta(days=5)
            default_start = default_end - timedelta(days=365)
            
            start_date = st.date_input("Start Date", value=default_start, max_value=default_end)
            end_date = st.date_input("End Date", value=default_end, min_value=start_date, max_value=default_end)
            
            # Fetch button
            if st.button("🔄 Fetch Weather Data", use_container_width=True, type="primary", key="fetch_btn"):
                st.session_state.fetch_requested = True
                st.session_state.fetch_params = {
                    "location_name": location_name,
                    "latitude": lat,
                    "longitude": lon,
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                }
        
        with col_right:
            st.markdown("### 🎯 Model Configuration")
            prediction_horizon = st.slider("Forecast Horizon (Days):", 1, 5, 2)
            
            st.markdown("<div style='margin: 48px 0 24px 0;'></div>", unsafe_allow_html=True)
            
            if st.button("🤖 Train Weather Model", use_container_width=True, type="primary", key="train_btn"):
                st.session_state.train_requested = True
        
        # After rerun, if a pending location is set, update the selectbox default
        if "pending_location" in st.session_state:
            location_name = st.session_state["pending_location"]
            del st.session_state["pending_location"]
# ============================================================================
# MAIN CONTENT
# ============================================================================

# --- DATA LOADING ---
if data_source == "Open-Meteo Historical API" and st.session_state.get("fetch_requested", False):
    try:
        params = st.session_state.get("fetch_params", {})
        with st.spinner("Fetching Open-Meteo historical dataset..."):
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

            st.success(
                f"Loaded Open-Meteo dataset ({len(df_processed)} records) for {params['location_name']}"
            )
    except Exception as e:
        st.error(f"Open-Meteo data fetch failed: {str(e)}")

elif uploaded_data is not None:
    try:
        with st.spinner("Loading uploaded data..."):
            temp_path = "temp_uploaded.csv"
            with open(temp_path, "wb") as f:
                f.write(uploaded_data.getbuffer())

            df_processed, train, test = st.session_state.service.load_uploaded_dataset(temp_path)

            st.session_state.train_data = train
            st.session_state.test_data = test
            st.session_state.df_processed = df_processed
            st.session_state.data_loaded = True
            st.session_state.location_name = "Uploaded Dataset"

            st.success("Uploaded dataset loaded and processed successfully.")
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")

# --- MODEL TRAINING ---
if st.session_state.get('train_requested', False) and st.session_state.data_loaded:
    with st.spinner("Training HMM model..."):
        log_likelihood = st.session_state.service.train_hmm(st.session_state.train_data)
        st.session_state.hmm_model = st.session_state.service.model
        
        st.session_state.model_trained = True
        st.session_state.train_requested = False
        
        st.success(f"Model trained successfully. Log-likelihood: {log_likelihood:.2f}")


# --- DISPLAY SECTIONS ---
if not st.session_state.data_loaded:
    # Professional Instructions
    st.info("""
    ### How to Use This Tool
    1. Select a data source: Open-Meteo API (for real data) or upload your own CSV (see template).
    2. Choose a city/location and review its map and timezone.
    3. Set the date range for historical weather data.
    4. Fetch and load the dataset.
    5. Train the Hidden Markov Model (PGM) for regime detection and forecasting.
    6. Explore predictions, analytics, and export results.
    """)

else:
    # Show data preview
    with st.expander("📋 Data Preview", expanded=False):
        st.markdown("#### Raw Weather Data")
        st.dataframe(
            st.session_state.df_processed[['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']].head(20),
            use_container_width=True
        )
        
        st.markdown("#### Discretized Observations")
        st.dataframe(
            st.session_state.df_processed[['Date', 'Temp_Cat', 'Humidity_Cat', 'Pressure_Cat', 'Precip_Cat']].head(20),
            use_container_width=True
        )
    
    st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
    
    # If model is trained, show predictions and visualizations
    if st.session_state.model_trained:
        
        
        # --- METRIC CARDS ---
        st.markdown("### 📊 Key Metrics")
        st.markdown("<div style='margin-bottom: 16px;'></div>", unsafe_allow_html=True)
        
        # 1. First, calculate the predictions and define the variables!
        recent_obs = st.session_state.train_data[-30:]
        next_pred = st.session_state.hmm_model.predict_next_state(recent_obs, horizon=prediction_horizon)
        confidence = st.session_state.hmm_model.calculate_confidence(st.session_state.train_data)
        
        current_state = next_pred['current_state_name']
        next_state = next_pred['prediction_names'][0]
        next_prob = next_pred['probabilities'][0]
        
        # 2. Now draw the columns using the variables we just defined
        m1, m2, m3, m4 = st.columns(4)

        with m1:
            st.metric(label="Current State", value=f"{current_state}")

        with m2:
            st.metric(label="Next Day Prediction", value=f"{next_state}", delta=f"{next_prob:.0%}")

        with m3:
            st.metric(label="Model Log-Likelihood", value=f"{st.session_state.hmm_model.log_likelihood:.2f}")

        with m4:
            st.metric(label="Prediction Confidence", value=f"{confidence:.1%}")
        
        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
        
        # --- TRANSITION MATRIX HEATMAP ---
        st.markdown("### 🔥 State Transition Heatmap")
        
        trans_matrix = st.session_state.hmm_model.get_transition_matrix()
        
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
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
        
        # --- VITERBI PATH VISUALIZATION ---
        st.markdown("### 📈 Viterbi Path (Predicted Sequence)")
        
        # Predict states for training data
        predicted_states = st.session_state.hmm_model.predict_sequence(st.session_state.train_data[-100:])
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
            xaxis_title="Time Index",
            yaxis_title="Hidden State",
            yaxis=dict(
                tickmode='array',
                tickvals=[0, 1, 2],
                ticktext=WeatherHMM.STATE_NAMES
            ),
            height=400,
            margin=dict(t=20)
        )
        
        st.plotly_chart(fig_viterbi, use_container_width=True)
        
        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
        
        # --- MULTI-DAY FORECAST ---
        st.markdown(f"### 🌤️ {prediction_horizon}-Day Forecast")
        
        forecast_cols = st.columns(prediction_horizon)
        
        for i, col in enumerate(forecast_cols):
            with col:
                day_num = i + 1
                pred_state = next_pred['prediction_names'][i]
                pred_prob = next_pred['probabilities'][i]
                
                # Color based on state
                state_colors = {
                    'Stable': '#10B981',
                    'Transitional': '#F59E0B',
                    'Volatile': '#EF4444'
                }
                state_color = state_colors.get(pred_state, '#6366F1')
                
                st.markdown(
                    f"""
                    <div style='background: #FFFFFF; padding: 20px; border-radius: 12px; border: 2px solid {state_color};'>
                        <div style='text-align: center;'>
                            <div style='color: #A0AEC0; font-size: 0.75rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px;'>Day +{day_num}</div>
                            <div style='color: {state_color}; font-size: 1.5rem; font-weight: 700; font-family: Geist Sans, sans-serif; margin-bottom: 4px;'>{pred_state}</div>
                            <div style='color: #1A202C; font-size: 1.125rem; font-weight: 600; font-family: Geist Mono, monospace;'>{pred_prob:.1%}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        
        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
        
        # --- ACCURACY TRACKING (if true states available) ---
        if 'TrueState' in st.session_state.df_processed.columns:
            st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
            st.markdown("### 🎯 Model Accuracy Tracking")
            
            # Map true states to integers
            state_mapping = {'Stable': 0, 'Transitional': 1, 'Volatile': 2}
            true_states_train = st.session_state.df_processed['TrueState'].iloc[:len(st.session_state.train_data)].map(state_mapping).values
            true_states_test = st.session_state.df_processed['TrueState'].iloc[len(st.session_state.train_data):].map(state_mapping).values
            
            # Evaluate on test set
            if len(st.session_state.test_data) > 0 and len(true_states_test) > 0:
                evaluation = st.session_state.hmm_model.evaluate_predictions(
                    st.session_state.test_data,
                    true_states_test
                )
                
                # Display accuracy metrics
                acc_col1, acc_col2, acc_col3 = st.columns(3)
                
                with acc_col1:
                    st.metric(
                        label="OVERALL ACCURACY",
                        value=f"{evaluation['accuracy']:.1%}"
                    )
                
                with acc_col2:
                    stable_acc = evaluation['state_accuracy'].get('Stable', 0)
                    st.metric(
                        label="STABLE STATE ACCURACY",
                        value=f"{stable_acc:.1%}"
                    )
                
                with acc_col3:
                    volatile_acc = evaluation['state_accuracy'].get('Volatile', 0)
                    st.metric(
                        label="VOLATILE STATE ACCURACY",
                        value=f"{volatile_acc:.1%}"
                    )
                
                # Confusion Matrix
                st.subheader("Confusion Matrix")
                confusion_matrix = evaluation['confusion_matrix']
                
                fig_confusion = go.Figure(data=go.Heatmap(
                    z=confusion_matrix,
                    x=WeatherHMM.STATE_NAMES,
                    y=WeatherHMM.STATE_NAMES,
                    colorscale=ui.HEATMAP_COLORSCALE,
                    text=confusion_matrix.astype(int),
                    texttemplate='%{text}',
                    textfont={"size": 14, "family": "Geist Mono", "color": "white"},
                    colorbar=dict(
                        title="Count",
                        tickfont=dict(color=ui.COLORS["text_primary"])
                    )
                ))
                
                fig_confusion.update_layout(
                    template="plotly_white",
                    title="Confusion Matrix (True vs Predicted)",
                    xaxis_title="Predicted State",
                    yaxis_title="True State",
                    height=500
                )
                st.plotly_chart(fig_confusion, use_container_width=True)
            
            st.markdown("---")
        
        # --- MULTI-HORIZON COMPARISON ---
        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
        st.markdown("### 📊 Multi-Horizon Comparison")
        
        comparison_horizons = [1, 3, 5]
        comparison_cols = st.columns(len(comparison_horizons))
        
        for idx, horizon in enumerate(comparison_horizons):
            with comparison_cols[idx]:
                # Get prediction for this horizon
                horizon_pred = st.session_state.hmm_model.predict_next_state(recent_obs, horizon=horizon)
                
                # Create probability gauge
                final_state = horizon_pred['prediction_names'][-1]
                final_prob = horizon_pred['probabilities'][-1]
                
                # Gauge chart
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=final_prob * 100,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': f"{horizon}-Day Forecast<br>{final_state}", 'font': {'size': 14, 'color': ui.COLORS['text_primary']}},
                    number={'suffix': "%", 'font': {'size': 24, 'color': ui.COLORS['text_primary']}},
                    gauge={
                        'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': ui.COLORS['border']},
                        'bar': {'color': ui.COLORS['accent_primary']},
                        'bgcolor': ui.COLORS['surface'],
                        'borderwidth': 2,
                        'bordercolor': ui.COLORS['border'],
                        'steps': [
                            {'range': [0, 50], 'color': ui.COLORS['surface_light']},
                            {'range': [50, 75], 'color': ui.COLORS['surface_light']},
                            {'range': [75, 100], 'color': ui.COLORS['accent_success']}
                        ],
                    }
                ))
                
                fig_gauge.update_layout(
                    paper_bgcolor=ui.COLORS['surface'],
                    plot_bgcolor=ui.COLORS['surface'],
                    font={'family': 'Geist Sans', 'color': ui.COLORS['text_primary']},
                    height=300
                )
                
                st.plotly_chart(fig_gauge, use_container_width=True)
        
        st.markdown("<div style='margin: 32px 0;'></div>", unsafe_allow_html=True)
        
        # --- EXPORT SECTION ---
        st.markdown("### 💾 Export Data")
        
        export_col1, export_col2, export_col3 = st.columns(3)
        
        with export_col1:
            # Export predictions as JSON
            predictions_export = {
                'timestamp': datetime.now().isoformat(),
                'city': st.session_state.get('location_name', 'Unknown'),
                'current_state': next_pred['current_state_name'],
                'forecast_horizon': prediction_horizon,
                'predictions': [
                    {
                        'day': i+1,
                        'state': next_pred['prediction_names'][i],
                        'probability': float(next_pred['probabilities'][i])
                    }
                    for i in range(prediction_horizon)
                ],
                'model_confidence': float(confidence),
                'log_likelihood': float(st.session_state.hmm_model.log_likelihood)
            }
            
            json_str = json.dumps(predictions_export, indent=2)
            try:
                st.download_button(
                    label="Download Predictions (JSON)",
                    data=json_str,
                    file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            except Exception as e:
                st.error(f"Download failed: {e}")
        
        with export_col2:
            # Export transition matrix as CSV
            trans_df = pd.DataFrame(
                trans_matrix,
                index=WeatherHMM.STATE_NAMES,
                columns=WeatherHMM.STATE_NAMES
            )
            csv_buffer = io.StringIO()
            trans_df.to_csv(csv_buffer)
            
            try:
                st.download_button(
                    label="Download Transition Matrix (CSV)",
                    data=csv_buffer.getvalue(),
                    file_name=f"transition_matrix_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            except Exception as e:
                st.error(f"Download failed: {e}")
        
        with export_col3:
            # Export Viterbi path
            viterbi_export = {
                'timestamp': datetime.now().isoformat(),
                'sequence_length': len(predicted_states),
                'states': [
                    {
                        'index': i,
                        'state_id': int(predicted_states[i]),
                        'state_name': state_names[i]
                    }
                    for i in range(len(predicted_states))
                ]
            }
            
            viterbi_json = json.dumps(viterbi_export, indent=2)
            try:
                st.download_button(
                    label="Download Viterbi Path (JSON)",
                    data=viterbi_json,
                    file_name=f"viterbi_path_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            except Exception as e:
                st.error(f"Download failed: {e}")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #A0AEC0; padding: 32px 20px;'>
    <p style='font-size: 14px; font-weight: 400; line-height: 1.6;'>
    Built with Python • Streamlit • HMMlearn • Plotly<br>
    <span style='color: #4A5568; font-size: 13px;'>Analytical Weather Prediction • Viterbi Algorithm Integration</span>
    </p>
    </div>
    """, 
    unsafe_allow_html=True
)
