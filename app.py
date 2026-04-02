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
# HEADER
# ============================================================================

from datetime import datetime

st.title("Weather Regime Change Detection and Forecasting (PGM Project)")
st.markdown(
    """
    **PGM Project Context:**  
    This project applies Probabilistic Graphical Models (PGMs) to real-world weather data.  
    We use a Hidden Markov Model (HMM)—a classic PGM—to model hidden weather regimes and their transitions over time.

    **Problem Statement:**  
    Sudden shifts in weather regimes (e.g., from stable to volatile) can impact agriculture, energy, and daily planning.  
    The goal is to detect regime changes and forecast future weather states using interpretable probabilistic methods.

    **PGM Solution:**  
    - The HMM is a directed graphical model with latent (hidden) states and observed variables.
    - Weather observations (temperature, humidity, pressure, precipitation) are discretized and modeled as emissions.
    - The HMM learns transition probabilities between hidden regimes (Stable, Transitional, Volatile).
    - The Viterbi algorithm infers the most likely sequence of hidden states.
    - Probabilistic forecasts and regime change analytics are provided.

    **Use Case:**  
    - Identify periods of stable, transitional, or volatile weather for risk management.
    - Support operational decisions in agriculture, utilities, and event planning.
    - Demonstrate interpretable, probabilistic forecasting using open data.
    """
)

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
        <div style="background: #f7f7fa; border: 1px solid #e0e0e0; border-radius: 8px; padding: 18px 24px; margin-bottom: 18px;">
            <span style="font-size: 18px; font-weight: 700; color: #333;">Current Date and Time</span>
            <table style="width: 100%; margin-top: 10px; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f0f0f0;">
                        <th style="text-align: left; padding: 6px 18px; color: #666;">City</th>
                        <th style="text-align: left; padding: 6px 18px; color: #666;">Local Date & Time</th>
                        <th style="text-align: left; padding: 6px 18px; color: #666;">Timezone</th>
                        <th style="text-align: left; padding: 6px 18px; color: #666;">UTC Time</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td style='padding: 6px 18px; font-weight: 600; color: #222;'>{selected_city}</td>
                        <td style='padding: 6px 18px; color: #444;'>{now_local.strftime('%Y-%m-%d %H:%M:%S')}</td>
                        <td style='padding: 6px 18px; color: #888;'>{tz}</td>
                        <td style='padding: 6px 18px; color: #444;'>{now_utc.strftime('%Y-%m-%d %H:%M:%S')}</td>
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

# Create the white-box container for controls
with st.expander("Configuration and Model Controls", expanded=True):
    col_left, col_right = st.columns(2)

    # Live time display for selected location and UTC
    # Always use the current value from the selectbox for location_name
    location_options = {
        "London": (51.5072, -0.1276),
        "Mumbai": (19.0760, 72.8777),
        "New York": (40.7128, -74.0060),
        "Tokyo": (35.6762, 139.6503),
    }

    # Data Management section
    with col_left:
        st.write("**Data Management**")
        data_source = st.radio(
            "Select Data Source:",
            ["Open-Meteo Historical API", "Upload Academic CSV"],
            horizontal=True
        )

        uploaded_data = None

        if data_source == "Upload Academic CSV":
            st.markdown(
                """
                **CSV Template Required:**  
                The uploaded CSV must contain the following columns (case-sensitive):  
                - `Date` (YYYY-MM-DD)
                - `Temp` (°C)
                - `Humidity` (%)
                - `Pressure` (hPa)
                - `Precipitation` (mm)

                Example:

                | Date       | Temp | Humidity | Pressure | Precipitation |
                |------------|------|----------|----------|---------------|
                | 2023-01-01 | 12.5 | 80       | 1012     | 0.0           |
                | 2023-01-02 | 13.1 | 78       | 1010     | 0.2           |
                """
            )
            uploaded_data = st.file_uploader(
                "Upload Weather CSV",
                type=["csv"],
                label_visibility="collapsed"
            )
        else:
            # Only one selectbox for location, used for both time and dataset
            # Always use selectbox, but update its default if pending_location is set
            location_keys = list(location_options.keys())
            default_index = 0
            if "pending_location" in st.session_state:
                try:
                    default_index = location_keys.index(st.session_state["pending_location"])
                except ValueError:
                    default_index = 0
                del st.session_state["pending_location"]
            location_name = st.selectbox("Open-Meteo Location:", location_keys, index=default_index, key="location_select")
            lat, lon = location_options[location_name]

            # Live time display for selected location and UTC (always in sync)
            try:
                render_live_time(location_name)
            except Exception:
                pass

            default_end = date.today() - timedelta(days=5)
            default_start = default_end - timedelta(days=365)

            start_date = st.date_input("Start Date", value=default_start, max_value=default_end)
            end_date = st.date_input("End Date", value=default_end, min_value=start_date, max_value=default_end)

            fetch_col, map_col = st.columns([1, 2])
            with fetch_col:
                if st.button("Fetch Open-Meteo Dataset", use_container_width=True, key="fetch_btn"):
                    st.session_state.fetch_requested = True
                    st.session_state.fetch_params = {
                        "location_name": location_name,
                        "latitude": lat,
                        "longitude": lon,
                        "start_date": start_date.isoformat(),
                        "end_date": end_date.isoformat(),
                    }
            with map_col:
                st.markdown("#### Reference Map (OpenStreetMap Markers)")
                import streamlit_folium
                import folium

                def on_marker_click(city):
                    st.session_state["location_select"] = city

                m = folium.Map(location=[lat, lon], zoom_start=3, tiles="OpenStreetMap")
                for city, (clat, clon) in location_options.items():
                    if city == location_name:
                        folium.Marker(
                            [clat, clon],
                            popup=city,
                            icon=folium.Icon(color="red")
                        ).add_to(m)
                        folium.CircleMarker([clat, clon], radius=15, color="red", fill=True, fill_opacity=0.2).add_to(m)
                    else:
                        folium.Marker(
                            [clat, clon],
                            popup=city,
                            icon=folium.Icon(color="blue"),
                            tooltip="Click to select"
                        ).add_to(m)
                map_data = streamlit_folium.st_folium(m, width=500, height=350, returned_objects=["last_object_clicked"])
                if map_data and map_data.get("last_object_clicked"):
                    clicked_lat = map_data["last_object_clicked"]["lat"]
                    clicked_lon = map_data["last_object_clicked"]["lng"]
                    for city, (clat, clon) in location_options.items():
                        if abs(clicked_lat - clat) < 0.1 and abs(clicked_lon - clon) < 0.1 and city != location_name:
                            st.session_state["pending_location"] = city
                            st.rerun()
                            break

            # After rerun, if a pending location is set, update the selectbox default
            if "pending_location" in st.session_state:
                location_name = st.session_state["pending_location"]
                del st.session_state["pending_location"]

    with col_right:
        st.write("**Prediction Settings**")
        prediction_horizon = st.slider("Forecast Horizon (Days):", 1, 5, 2)

        st.write("")
        if st.button("Train Weather Model", use_container_width=True, type="primary", key="train_btn"):
            st.session_state.train_requested = True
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
    with st.expander("Data Preview", expanded=False):
        st.subheader("Raw Weather Data")
        st.dataframe(
            st.session_state.df_processed[['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']].head(20),
            width="stretch"
        )
        
        st.subheader("Discretized Observations")
        st.dataframe(
            st.session_state.df_processed[['Date', 'Temp_Cat', 'Humidity_Cat', 'Pressure_Cat', 'Precip_Cat']].head(20),
            width="stretch"
        )
    
    st.markdown("---")
    
    # If model is trained, show predictions and visualizations
    if st.session_state.model_trained:
        
        
        # --- METRIC CARDS ---
        st.subheader("Model Metrics")
        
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
            st.metric(label="CURRENT STATE", value=f"{current_state}")

        with m2:
            st.metric(label="NEXT DAY PREDICTION", value=f"{next_state}", delta=f"{next_prob:.0%}")

        with m3:
            st.metric(label="MODEL LOG-LIKELIHOOD", value=f"{st.session_state.hmm_model.log_likelihood:.2f}")

        with m4:
            st.metric(label="PREDICTION CONFIDENCE", value=f"{confidence:.1%}")
        
        # --- TRANSITION MATRIX HEATMAP ---
        st.subheader("State Transition Heatmap")
        
        trans_matrix = st.session_state.hmm_model.get_transition_matrix()
        
        fig_heatmap = go.Figure(data=go.Heatmap(
            z=trans_matrix,
            x=WeatherHMM.STATE_NAMES,
            y=WeatherHMM.STATE_NAMES,
            colorscale=ui.HEATMAP_COLORSCALE,
            text=np.round(trans_matrix, 3),
            texttemplate='%{text}',
            textfont={"size": 16, "family": "Space Mono", "color": "white"},
            colorbar=dict(
                title="Probability",
                tickfont=dict(color=ui.COLORS["text_primary"])
            )
        ))
        
        fig_heatmap.update_layout(
            template="plotly_white",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color="#111111", size=14), 
            title="State Transition Probability Analysis",
            height=450
        )
        st.plotly_chart(fig_heatmap, width="stretch")
        
        st.markdown("---")
        
        # --- VITERBI PATH VISUALIZATION ---
        st.subheader("Viterbi Path (Predicted Sequence)")
        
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
            line=dict(color=ui.COLORS['accent_blue'], width=3),
            marker=dict(size=8, color=colors, line=dict(width=2, color='white'))
        ))
        
        fig_viterbi.update_layout(
            template="plotly_white",
            title="Hidden State Evolution (Last 100 Observations)",
            xaxis_title="Time Index",
            yaxis_title="Hidden State",
            yaxis=dict(
                tickmode='array',
                tickvals=[0, 1, 2],
                ticktext=WeatherHMM.STATE_NAMES
            ),
            height=400
        )
        
        st.plotly_chart(fig_viterbi, width="stretch")
        
        st.markdown("---")
        
        # --- MULTI-DAY FORECAST ---
        st.subheader(f"{prediction_horizon}-Day Forecast")
        
        forecast_cols = st.columns(prediction_horizon)
        
        for i, col in enumerate(forecast_cols):
            with col:
                day_num = i + 1
                pred_state = next_pred['prediction_names'][i]
                pred_prob = next_pred['probabilities'][i]
                with st.container(border=True):
                    st.subheader(f"Day +{day_num}")
                    st.metric(label=f"{pred_state}", value=f"{pred_prob:.1%}")
        
        st.markdown("---")
        
        # --- ACCURACY TRACKING (if true states available) ---
        if 'TrueState' in st.session_state.df_processed.columns:
            st.subheader("Model Accuracy Tracking")
            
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
                    textfont={"size": 16, "family": "Space Mono", "color": "white"},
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
                st.plotly_chart(fig_confusion, width="stretch")
            
            st.markdown("---")
        
        # --- MULTI-HORIZON COMPARISON ---
        st.subheader("Multi-Horizon Comparison")
        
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
                    title={'text': f"{horizon}-DAY FORECAST<br>{final_state}", 'font': {'size': 16, 'color': ui.COLORS['text_primary']}},
                    number={'suffix': "%", 'font': {'size': 24, 'color': ui.COLORS['text_primary']}},
                    gauge={
                        'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': ui.COLORS['border']},
                        'bar': {'color': ui.COLORS['accent_pink']},
                        'bgcolor': ui.COLORS['surface'],
                        'borderwidth': 2,
                        'bordercolor': ui.COLORS['border_bright'],
                        'steps': [
                            {'range': [0, 50], 'color': ui.COLORS['surface']},
                            {'range': [50, 75], 'color': ui.COLORS['surface_light']},
                            {'range': [75, 100], 'color': ui.COLORS['accent_green']}
                        ],
                    }
                ))
                
                fig_gauge.update_layout(
                    paper_bgcolor=ui.COLORS['background'],
                    plot_bgcolor=ui.COLORS['surface'],
                    font={'family': 'Space Mono', 'color': ui.COLORS['text_primary']},
                    height=300
                )
                
                st.plotly_chart(fig_gauge, width="stretch")
        
        st.markdown("---")
        
        # --- EXPORT SECTION ---
        st.subheader("Export Data")
        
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
    <div style='text-align: center; color: #666666; padding: 20px;'>
    <p style='font-size: 13px; font-family: sans-serif;'>
    Built with Python • Streamlit • HMMlearn • Plotly<br>
    Analytical Weather Prediction • Viterbi Algorithm Integration
    </p>
    </div>
    """, 
    unsafe_allow_html=True
)
