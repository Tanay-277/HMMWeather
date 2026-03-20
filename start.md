Role: Senior AI Engineer & Full-Stack Python Developer.

Project Goal: Build a "Weather State Predictor" using a Hidden Markov Model (HMM) for a 1-month mini-project. The app must use a professional UI/UX and be ready for local execution with future Colab compatibility.

Technical Requirements:

Data Layer (data_manager.py):

Create a script to load a weather CSV (Columns: Date, Temp, Humidity, Pressure, Precipitation).

Implement Discretization: Convert continuous values into categorical "Observations" (e.g., Temp < 15°C = 'Cold', 15-25°C = 'Mild', > 25°C = 'Hot').

Handle missing values using forward-fill (time-series standard).

AI Core (model_engine.py):

Use hmmlearn.hmm.MultinomialHMM to model 3 hidden states: Stable, Transitional, Volatile.

Functions needed: train_model(data), get_transition_matrix(), and predict_sequence(obs_input) using the Viterbi Algorithm.

Include a function to calculate the "Log-Likelihood" to show model confidence.

UI/UX Layer (app.py):

Build a Streamlit dashboard with a modern dark-themed aesthetic.

Sidebar: File uploader for CSV, City selector, and a "Prediction Horizon" slider (1–5 days).

Main Dashboard: >        - Metric Cards: Display "Most Likely Tomorrow" with high-quality emojis (☀️, 🌧️, ☁️).

Charts: Use plotly.graph_objects to create a Transition Heatmap and a Probability Gauge.

Viterbi Path Visualization: A line chart showing how the hidden state changes over the input sequence.

Project Standards:

Use Python type hinting (def func(data: pd.DataFrame) -> np.ndarray:).

Include a requirements.txt and a README.md with installation steps for venv.

Ensure the code runs locally but can be copy-pasted into a single Colab cell if needed.

Deliverable: Provide the full code for all three files, ensuring they are modular and well-documented.