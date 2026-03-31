"""
HMM Weather State Predictor - Streamlit Application
Modern Brutalist Dark UI for Weather Prediction using Hidden Markov Models
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json
import io

# Import custom modules
from src.data_manager import WeatherDataManager
from src.model_engine import WeatherHMM
from data.sample_weather_generator import generate_synthetic_weather_data, create_weather_states
from src import ui_config as ui

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="HMM Weather Predictor",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="collapsed" 
)



# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if 'data_manager' not in st.session_state:
    st.session_state.data_manager = WeatherDataManager()

if 'hmm_model' not in st.session_state:
    st.session_state.hmm_model = WeatherHMM(n_states=3)

if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False

if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False

# ============================================================================
# HEADER
# ============================================================================

# Clean, standard-sized header
st.title("☁️ Weather State Predictor")
st.markdown("Predict weather states (Stable, Transitional, Volatile) using Hidden Markov Models. Features real-time training, Viterbi algorithm pathing, and probabilistic forecasting.")
# ============================================================================
# SIDEBAR - CONTROLS
# ============================================================================

# ============================================================================
# MAIN CONTROLS SECTION
# ============================================================================

# Create the white-box container for controls
with st.expander("🛠️ CONFIGURATION & MODEL CONTROLS", expanded=True):
    # Two main columns as seen in the screenshot
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.write("**Data Management**")
        data_source = st.radio("Select Data Source:", ["Generate Synthetic Data", "Upload CSV File"], horizontal=True)
        
        # FIX: Initialize these variables so they always exist!
        uploaded_data = None
        synthetic_days = 365
        
        if data_source == "Upload CSV File":
            uploaded_data = st.file_uploader("Upload Weather CSV", type=['csv'], label_visibility="collapsed")
        else:
            synthetic_days = st.slider("Number of Days to Simulate:", 100, 730, 365)
            # Make sure this button actually triggers the data generation
            if st.button("Generate Weather Data", use_container_width=True):
                st.session_state.generating_data = True

    with col_right:
        st.write("**Prediction Settings**")
        city = st.selectbox("Target Location (Metadata):", ["London", "Mumbai", "New York", "Tokyo"])
        prediction_horizon = st.slider("Forecast Horizon (Days):", 1, 5, 2)
        
        st.write("") # Spacer
        # The Blue Action Button
        if st.button("🚀 Train Weather Model", use_container_width=True, type="primary"):
            st.session_state.train_requested = True
# ============================================================================
# MAIN CONTENT
# ============================================================================

# --- DATA LOADING ---
if data_source == "Generate Synthetic Data" and st.session_state.get('generating_data', False):
    with st.spinner("Generating synthetic weather data..."):
        # Generate data
        df_synthetic = generate_synthetic_weather_data(num_days=synthetic_days, seed=42)
        df_synthetic = create_weather_states(df_synthetic)
        
        # Save temporarily
        temp_path = "temp_synthetic.csv"
        df_synthetic.to_csv(temp_path, index=False)
        
        # Load through data manager
        st.session_state.data_manager = WeatherDataManager()
        train, test, df_processed = st.session_state.data_manager.process_pipeline(temp_path, test_size=0.2)
        
        st.session_state.train_data = train
        st.session_state.test_data = test
        st.session_state.df_processed = df_processed
        st.session_state.data_loaded = True
        st.session_state.generating_data = False
        
        st.success(f"✓ Generated and loaded {len(df_synthetic)} days of synthetic weather data")

elif uploaded_data is not None:
    try:
        with st.spinner("Loading uploaded data..."):
            # Save uploaded file temporarily
            temp_path = "temp_uploaded.csv"
            with open(temp_path, 'wb') as f:
                f.write(uploaded_data.getbuffer())
            
            # Process through data manager
            st.session_state.data_manager = WeatherDataManager()
            train, test, df_processed = st.session_state.data_manager.process_pipeline(temp_path, test_size=0.2)
            
            st.session_state.train_data = train
            st.session_state.test_data = test
            st.session_state.df_processed = df_processed
            st.session_state.data_loaded = True
            
            st.success(f"✓ Loaded and processed uploaded data successfully")
    
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")

# --- MODEL TRAINING ---
if st.session_state.get('train_requested', False) and st.session_state.data_loaded:
    with st.spinner("Training HMM model..."):
        # Create new model
        st.session_state.hmm_model = WeatherHMM(n_states=3)
        
        # Train on training data
        log_likelihood = st.session_state.hmm_model.train_model(st.session_state.train_data)
        
        st.session_state.model_trained = True
        st.session_state.train_requested = False
        
        st.success(f"✓ Model trained! Log-likelihood: {log_likelihood:.2f}")


# --- DISPLAY SECTIONS ---
if not st.session_state.data_loaded:
    # Professional Instructions
    st.info("""
    ### Welcome to the Weather Predictor
    To begin, expand the **Configuration & Model Controls** section above:
    1. Choose a **Data Source** (Synthetic or CSV).
    2. Click **Generate** or **Upload**.
    3. Click the blue **Train Weather Model** button.
    """)

else:
    # Show data preview
    with st.expander("Data Preview", expanded=False):
        st.subheader("Raw Weather Data")
        st.dataframe(
            st.session_state.df_processed[['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']].head(20),
            use_container_width=True
        )
        
        st.subheader("Discretized Observations")
        st.dataframe(
            st.session_state.df_processed[['Date', 'Temp_Cat', 'Humidity_Cat', 'Pressure_Cat', 'Precip_Cat']].head(20),
            use_container_width=True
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
            st.metric(label="CURRENT STATE", value=f"☀️ {current_state}")

        with m2:
            st.metric(label="NEXT DAY PREDICTION", value=f"☁️ {next_state}", delta=f"{next_prob:.0%}")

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
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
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
        
        st.plotly_chart(fig_viterbi, use_container_width=True)
        
        st.markdown("---")
        
        # --- MULTI-DAY FORECAST ---
        st.subheader(f"☀️ {prediction_horizon}-Day Forecast")
        
        forecast_cols = st.columns(prediction_horizon)
        
        for i, col in enumerate(forecast_cols):
            with col:
                day_num = i + 1
                pred_state = next_pred['prediction_names'][i]
                pred_prob = next_pred['probabilities'][i]
                pred_emoji = ui.STATE_EMOJIS.get(pred_state, "🌈")
                
                with st.container(border=True):
                    st.subheader(f"Day +{day_num}")
                    st.metric(label=f"{pred_emoji} {pred_state}", value=f"{pred_prob:.1%}")
        
        st.markdown("---")
        
        # --- ACCURACY TRACKING (if true states available) ---
        if 'TrueState' in st.session_state.df_processed.columns:
            st.subheader("🎯 MODEL ACCURACY TRACKING")
            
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
                st.subheader("📊 Confusion Matrix")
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
                st.plotly_chart(fig_confusion, use_container_width=True)
            
            st.markdown("---")
        
        # --- MULTI-HORIZON COMPARISON ---
        st.subheader("🔍 MULTI-HORIZON COMPARISON")
        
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
                
                st.plotly_chart(fig_gauge, use_container_width=True)
        
        st.markdown("---")
        
        # --- EXPORT SECTION ---
        st.subheader("Export Data")
        
        export_col1, export_col2, export_col3 = st.columns(3)
        
        with export_col1:
            # Export predictions as JSON
            predictions_export = {
                'timestamp': datetime.now().isoformat(),
                'city': city,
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
            st.download_button(
                label="📥 DOWNLOAD PREDICTIONS (JSON)",
                data=json_str,
                file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with export_col2:
            # Export transition matrix as CSV
            trans_df = pd.DataFrame(
                trans_matrix,
                index=WeatherHMM.STATE_NAMES,
                columns=WeatherHMM.STATE_NAMES
            )
            csv_buffer = io.StringIO()
            trans_df.to_csv(csv_buffer)
            
            st.download_button(
                label="📥 DOWNLOAD TRANSITION MATRIX (CSV)",
                data=csv_buffer.getvalue(),
                file_name=f"transition_matrix_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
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
            st.download_button(
                label="📥 DOWNLOAD VITERBI PATH (JSON)",
                data=viterbi_json,
                file_name=f"viterbi_path_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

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
