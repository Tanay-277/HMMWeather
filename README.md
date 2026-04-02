# ⛈️ HMM Weather State Predictor

**Modern Brutalist Dark UI for Weather State Prediction using Hidden Markov Models**

Predict weather states (Stable, Transitional, Volatile) from time-series weather data using Hidden Markov Models (HMM). Features a professional brutalist dark-themed Streamlit interface with real-time training, Viterbi path visualization, and multi-day forecasting.

---

## 🎯 Project Overview

This project implements a **Weather State Predictor** using Hidden Markov Models to classify weather patterns into three hidden states based on observed meteorological data:

- **Stable** ☀️ - Consistent weather with low volatility
- **Transitional** 🌧️ - Changing weather patterns
- **Volatile** ☁️ - Highly variable weather conditions

### Key Features

✅ **HMM Implementation** - MultinomialHMM with Viterbi algorithm for state sequence prediction  
✅ **Modern Brutalist UI** - Dark theme with stark contrasts, bold typography, and raw aesthetics  
✅ **Real-time Training** - Interactive model training with instant feedback  
✅ **Synthetic Data Generation** - Built-in weather data generator with seasonal patterns  
✅ **Interactive Visualizations** - Transition heatmaps, Viterbi paths, probability gauges  
✅ **Multi-day Forecasting** - Predict 1-5 days ahead with confidence scores  
✅ **Export Functionality** - Download predictions (JSON), transition matrices (CSV), Viterbi paths  
✅ **Google Colab Compatible** - Can be adapted for single-cell notebook execution  

---

## 🏗️ Architecture

```
HMMWeather/
├── app.py                          # Main Streamlit application
├── data_manager.py                 # Data loading & preprocessing
├── model_engine.py                 # HMM training & prediction
├── sample_weather_generator.py     # Synthetic data generation
├── ui_config.py                    # Brutalist UI styles & constants
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .streamlit/
│   └── config.toml                 # Streamlit theme configuration (create manually)
├── src/                            # (Optional) Modular organization
│   ├── data_manager.py
│   ├── model_engine.py
│   └── ui_config.py
└── data/                           # (Optional) Store CSV files
    └── sample_weather_generator.py
```

---

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Instructions

#### 1. Clone or Download the Project

```bash
cd HMMWeather
```

#### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `streamlit` - Web UI framework
- `hmmlearn` - Hidden Markov Model implementation
- `pandas` - Data manipulation
- `numpy` - Numerical computing
- `plotly` - Interactive visualizations
- `scikit-learn` - ML utilities
- `scipy` - Scientific computing

#### 4. Create `.streamlit` Directory (if not exists)

**Windows:**
```bash
mkdir .streamlit
```

**macOS/Linux:**
```bash
mkdir -p .streamlit
```

#### 5. Create Streamlit Configuration

Create `.streamlit/config.toml` with the following content:

```toml
[theme]
primaryColor = "#FF3366"
backgroundColor = "#0A0A0A"
secondaryBackgroundColor = "#1A1A1A"
textColor = "#FFFFFF"
font = "monospace"

[server]
headless = true
port = 8501

[browser]
gatherUsageStats = false
```

---

## 🚀 Usage

### Running Locally

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Using the Application

#### Step 1: Load Data

**Option A: Generate Synthetic Data**
1. Select "Generate Synthetic Data" in the sidebar
2. Choose number of days (100-730)
3. Click "🔄 GENERATE DATA"

**Option B: Upload CSV**
1. Select "Upload CSV File" in the sidebar
2. Upload a CSV with columns: `Date`, `Temp`, `Humidity`, `Pressure`, `Precipitation`
3. Data will be automatically processed

#### Step 2: Train the Model

1. Click "🚀 TRAIN MODEL" in the sidebar
2. Wait for training to complete (~5-10 seconds)
3. Model metrics will appear in the main view

#### Step 3: Explore Predictions

- **Metric Cards** - Current state, next-day prediction, confidence
- **Transition Heatmap** - State-to-state probability matrix
- **Viterbi Path** - Hidden state sequence visualization
- **Multi-day Forecast** - 1-5 day ahead predictions

#### Step 4: Export Results

- Download predictions as JSON
- Export transition matrix as CSV
- Save Viterbi path for analysis

---

## 📊 Data Format

### CSV Requirements

Your CSV file must contain the following columns:

| Column        | Type  | Description                     | Example  |
|---------------|-------|---------------------------------|----------|
| Date          | Date  | Observation date (YYYY-MM-DD)   | 2023-01-01 |
| Temp          | Float | Temperature in °C               | 22.5     |
| Humidity      | Float | Relative humidity (%)           | 65.3     |
| Pressure      | Float | Atmospheric pressure (hPa)      | 1013.2   |
| Precipitation | Float | Precipitation amount (mm)       | 2.5      |

### Example CSV

```csv
Date,Temp,Humidity,Pressure,Precipitation
2023-01-01,18.5,72.3,1012.5,0.0
2023-01-02,19.2,68.1,1013.8,1.2
2023-01-03,20.1,65.5,1014.2,0.0
```

---

## 🎨 Brutalist UI Design

### Design Philosophy

The interface follows **Brutalist Design** principles:

- **Raw Aesthetics** - Unpolished, functional, no unnecessary decoration
- **Bold Typography** - Monospace fonts, ALL CAPS headers, high letter-spacing
- **Stark Contrasts** - Pure black background with bright white text
- **Geometric Shapes** - Hard edges, no rounded corners, visible borders
- **Neon Accents** - High-contrast pink (#FF3366), green (#00FF88), blue (#00CCFF)

### Color Palette

```
Background:  #0A0A0A (near-black)
Surface:     #1A1A1A (dark gray)
Text:        #FFFFFF (stark white)
Accent:      #FF3366 (bold pink/red)
Success:     #00FF88 (neon green)
Warning:     #FFFF00 (bright yellow)
```

### Typography

- **Font Family:** Space Mono (monospace)
- **Headers:** ALL CAPS, 700 weight, 0.1em letter-spacing
- **Body:** Regular weight, 0.05em letter-spacing

---

## 🧠 How the HMM Works

### Model Architecture

1. **Hidden States (3):**
   - Stable (0)
   - Transitional (1)
   - Volatile (2)

2. **Observations:**
   - Temperature: Cold (<15°C), Mild (15-25°C), Hot (>25°C)
   - Humidity: Low (<40%), Medium (40-70%), High (>70%)
   - Pressure: Low (<1010 hPa), Normal (1010-1020 hPa), High (>1020 hPa)
   - Precipitation: None (<0.1mm), Light (0.1-5mm), Heavy (>5mm)

3. **Training Process:**
   - Discretize continuous weather values into categories
   - Encode observations as integer sequences
   - Train MultinomialHMM using Baum-Welch algorithm
   - Calculate transition probabilities between states

4. **Prediction:**
   - Use **Viterbi algorithm** to find most likely state sequence
   - Predict next N states based on transition probabilities
   - Calculate confidence from log-likelihood

---

## 🔬 Technical Implementation

### Data Preprocessing Pipeline

```python
from data_manager import WeatherDataManager

manager = WeatherDataManager()
train, test, df = manager.process_pipeline("weather.csv", test_size=0.2)
```

**Steps:**
1. Load CSV data
2. Handle missing values (forward-fill)
3. Discretize continuous values
4. Encode as integer observations
5. Split into train/test sets (80/20)

### Model Training

```python
from model_engine import WeatherHMM

hmm = WeatherHMM(n_states=3)
log_likelihood = hmm.train_model(train_data)
```

### Predictions

```python
# Predict state sequence
states = hmm.predict_sequence(test_data)

# Forecast next N days
forecast = hmm.predict_next_state(recent_observations, horizon=5)
```

---

## 🧪 Testing

### Generate and Test with Synthetic Data

```bash
# Generate sample data
python sample_weather_generator.py

# Test data manager
python data_manager.py

# Test HMM model
python model_engine.py
```

### Expected Output

```
✓ Generated and loaded 365 days of synthetic weather data
✓ Loaded 365 rows from synthetic_weather.csv
✓ Filled 18 missing values
✓ Discretized observations into categories
✓ Encoded 27 unique observation types
✓ Split data: 292 train, 73 test
✓ HMM trained successfully
  - States: 3
  - Observations: 27
  - Log-likelihood: -1234.56
```

---

## 📱 Google Colab Compatibility

To run in Google Colab, combine all modules into a single cell:

```python
# Install dependencies
!pip install streamlit hmmlearn plotly scikit-learn

# Copy all module code (data_manager.py, model_engine.py, etc.)
# Then run the Streamlit app with:
!streamlit run app.py & npx localtunnel --port 8501
```

**Note:** Streamlit requires port tunneling in Colab (use `localtunnel` or `ngrok`)

---

## 🎯 Future Enhancements

- [ ] Multi-location comparison
- [ ] Real weather API integration (OpenWeatherMap)
- [ ] LSTM model comparison
- [ ] Seasonal pattern analysis
- [ ] Prediction accuracy dashboard
- [ ] Email/SMS alerts for state changes
- [ ] Mobile-responsive UI
- [ ] Docker containerization

---

## 📌 Task Progress

- [ ] Analyze requirements and map to code changes
- [ ] Add additional weather variables (Surface Pressure, Relative Humidity, Wind Speed, Soil Moisture, Vapor Pressure Deficit)
- [ ] Integrate external datasets (Climate Indices, Elevation)
- [ ] Implement seasonality handling (seasonal HMMs)
- [ ] Implement quantile binning for discretization
- [ ] Add domain-specific event detection (monsoon transition)
- [ ] Implement optimal hidden state selection (BIC/AIC)
- [ ] Ensure Gaussian HMM is used for interpretability
- [ ] Update/add tests for new features
---

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'hmmlearn'"

**Solution:**
```bash
pip install hmmlearn
```

### Issue: "FileNotFoundError: .streamlit/config.toml"

**Solution:** Create the `.streamlit` folder and `config.toml` file manually (see Installation step 5)

### Issue: "Data not loading"

**Solution:** Ensure CSV has exact column names: `Date`, `Temp`, `Humidity`, `Pressure`, `Precipitation`

### Issue: "Model training fails"

**Solution:** Check that you have at least 100 data points and no completely missing columns

---

## 📄 License

This project is created for educational purposes as part of a 1-month mini-project.

---

## 👨‍💻 Author

**Senior AI Engineer & Full-Stack Python Developer**

Built with ❤️ using:
- Python 3.x
- Streamlit
- hmmlearn
- Plotly
- Modern Brutalist Design Principles

---

## 📚 References

- [Hidden Markov Models (Wikipedia)](https://en.wikipedia.org/wiki/Hidden_Markov_model)
- [hmmlearn Documentation](https://hmmlearn.readthedocs.io/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Viterbi Algorithm](https://en.wikipedia.org/wiki/Viterbi_algorithm)
- [Brutalism in Web Design](https://brutalistwebsites.com/)

---

**Happy Predicting! ⛈️**
