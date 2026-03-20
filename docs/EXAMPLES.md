# 📖 Usage Examples - HMM Weather Predictor

This guide provides step-by-step examples for common use cases.

---

## 🎬 Example 1: First Time Setup & Run

### Step 1: Initial Setup

**Windows:**
```cmd
cd D:\Tanay-1\VIT\S6\$PRO\HMMWeather
setup.bat
```

**macOS/Linux:**
```bash
cd ~/HMMWeather
chmod +x setup.sh run.sh
./setup.sh
```

**Expected Output:**
```
========================================
HMM WEATHER STATE PREDICTOR - SETUP
========================================

[1/5] Creating project directories...
   - Directories created: src/, data/, .streamlit/

[2/5] Setting up Streamlit configuration...
   - Streamlit config created in .streamlit/config.toml

[3/5] Checking Python installation...
Python 3.11.0

[4/5] Creating virtual environment...
   - Virtual environment created: venv/

[5/5] Installing Python dependencies...
   - All dependencies installed successfully

========================================
SETUP COMPLETE!
========================================
```

### Step 2: Run the Application

```cmd
run.bat          # Windows
./run.sh         # macOS/Linux
```

### Step 3: Use the Web Interface

1. Browser opens at `http://localhost:8501`
2. You'll see the brutalist dark UI with sidebar
3. Ready to generate data and train model!

---

## 🌦️ Example 2: Generate Synthetic Data & Train

### In the Streamlit UI:

**Step 1: Select Data Source**
- Sidebar → "SELECT DATA SOURCE"
- Choose: "Generate Synthetic Data"
- Set slider to: 365 days
- Click: "🔄 GENERATE DATA"

**Expected Console Output:**
```
============================================================
WEATHER DATA PREPROCESSING PIPELINE
============================================================

✓ Loaded 365 rows from temp_synthetic.csv
✓ Filled 18 missing values
✓ Discretized observations into categories
✓ Encoded 27 unique observation types
✓ Split data: 292 train, 73 test
============================================================
✓ Pipeline complete!
============================================================
```

**Step 2: Train Model**
- Sidebar → Click "🚀 TRAIN MODEL"
- Wait 3-5 seconds

**Expected Output:**
```
✓ HMM trained successfully
  - States: 3
  - Observations: 27
  - Log-likelihood: -1234.56

✓ Model trained! Log-likelihood: -1234.56
```

**Step 3: Explore Results**
- View metric cards (current state, next-day prediction)
- Scroll to see transition heatmap
- Check Viterbi path visualization
- Review 3-day forecast cards

---

## 📊 Example 3: Upload Your Own CSV

### Step 1: Prepare Your CSV

Create `my_weather.csv`:
```csv
Date,Temp,Humidity,Pressure,Precipitation
2024-01-01,18.5,72.3,1012.5,0.0
2024-01-02,19.2,68.1,1013.8,1.2
2024-01-03,20.1,65.5,1014.2,0.0
2024-01-04,17.8,75.2,1011.9,3.5
...
```

**Requirements:**
- Exact column names: `Date`, `Temp`, `Humidity`, `Pressure`, `Precipitation`
- Date format: YYYY-MM-DD
- At least 100 rows recommended

### Step 2: Upload in UI

- Sidebar → Select "Upload CSV File"
- Drag & drop `my_weather.csv` or click to browse
- Data automatically processed

**Console Output:**
```
============================================================
WEATHER DATA PREPROCESSING PIPELINE
============================================================

✓ Loaded 150 rows from temp_uploaded.csv
✓ Filled 5 missing values
✓ Discretized observations into categories
✓ Encoded 24 unique observation types
✓ Split data: 120 train, 30 test
============================================================
✓ Loaded and processed uploaded data successfully
```

### Step 3: Train & Predict

- Click "🚀 TRAIN MODEL"
- Explore predictions as in Example 2

---

## 🔮 Example 4: Change Prediction Horizon

### Test Different Forecast Lengths

**1-Day Forecast:**
- Sidebar → "FORECAST HORIZON" slider → Set to 1
- View single day prediction
- Higher confidence (typically 70-85%)

**5-Day Forecast:**
- Sidebar → "FORECAST HORIZON" slider → Set to 5
- View 5 prediction cards
- Decreasing confidence (Day 1: 75%, Day 5: 55%)

**Comparison:**
- Scroll to "MULTI-HORIZON COMPARISON" section
- See gauges for 1, 3, and 5-day forecasts side-by-side
- Compare confidence levels

---

## 💾 Example 5: Export Predictions

### Export JSON Predictions

1. Scroll to "💾 EXPORT DATA" section
2. Click "📥 DOWNLOAD PREDICTIONS (JSON)"
3. File saved as: `predictions_20240320_143022.json`

**Sample JSON Output:**
```json
{
  "timestamp": "2024-03-20T14:30:22.123456",
  "city": "New Delhi",
  "current_state": "Stable",
  "forecast_horizon": 3,
  "predictions": [
    {
      "day": 1,
      "state": "Stable",
      "probability": 0.78
    },
    {
      "day": 2,
      "state": "Transitional",
      "probability": 0.65
    },
    {
      "day": 3,
      "state": "Transitional",
      "probability": 0.58
    }
  ],
  "model_confidence": 0.72,
  "log_likelihood": -1234.56
}
```

### Export Transition Matrix

1. Click "📥 DOWNLOAD TRANSITION MATRIX (CSV)"
2. File saved as: `transition_matrix_20240320_143022.csv`

**Sample CSV:**
```csv
,Stable,Transitional,Volatile
Stable,0.82,0.15,0.03
Transitional,0.25,0.55,0.20
Volatile,0.10,0.30,0.60
```

**Interpretation:**
- Row: Current state
- Column: Next state
- Value: Probability of transition
- Example: P(Stable → Stable) = 0.82 (82% chance)

### Export Viterbi Path

1. Click "📥 DOWNLOAD VITERBI PATH (JSON)"
2. File saved with state sequence

---

## 🧪 Example 6: Run Automated Tests

### Test Data Pipeline

```bash
# Activate virtual environment first
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

python test_suite.py
```

**Expected Output:**
```
╔══════════════════════════════════════════════════════════╗
║          HMM WEATHER PREDICTOR - TEST SUITE            ║
╚══════════════════════════════════════════════════════════╝

============================================================
TEST 1: DATA PREPROCESSING PIPELINE
============================================================

[1] Generating synthetic data...
✓ Generated 200 days of data

[2] Testing WeatherDataManager...
✓ Data loading successful
✓ Missing value handling successful
✓ Discretization successful
✓ Encoding successful (27 unique observations)
✓ Train/test split successful (160/40)

✅ ALL DATA PIPELINE TESTS PASSED

============================================================
TEST 2: HMM MODEL TRAINING
============================================================

[1] Preparing data...
✓ Data ready

[2] Training HMM model...
✓ Model trained (log-likelihood: -876.43)

...

🎉 ALL TESTS PASSED SUCCESSFULLY! 🎉
============================================================
```

---

## 📈 Example 7: Interpreting Results

### Understanding the Transition Matrix

```
             Stable  Transitional  Volatile
Stable         0.75          0.20      0.05
Transitional   0.30          0.45      0.25
Volatile       0.15          0.35      0.50
```

**Reading:**
- **Stable → Stable (0.75)**: 75% chance weather stays stable
- **Stable → Volatile (0.05)**: 5% chance sudden shift to volatile
- **Volatile → Volatile (0.50)**: 50% chance volatile continues

**Most Stable State:** Stable (diagonal = 0.75)
**Most Volatile State:** Volatile (diagonal = 0.50)

### Understanding Viterbi Path

The line chart shows predicted hidden states over time:
- **Flat lines** = Consistent state (stable weather)
- **Jumps** = State transitions (weather changing)
- **Color coding**:
  - Green dots = Stable
  - Yellow dots = Transitional
  - Red dots = Volatile

### Understanding Confidence

**Model Confidence (0-100%):**
- **>70%**: High confidence, trust predictions
- **50-70%**: Moderate confidence, some uncertainty
- **<50%**: Low confidence, use with caution

**Factors Affecting Confidence:**
- Data quality (missing values reduce confidence)
- Dataset size (more data = higher confidence)
- Pattern consistency (chaotic data = lower confidence)

---

## 🎨 Example 8: Customizing the UI

### Change Theme Colors

Edit `ui_config.py`:

```python
COLORS: Dict[str, str] = {
    # Change accent color from pink to blue
    "accent_pink": "#00CCFF",  # Original: "#FF3366"
    
    # Make background lighter
    "background": "#1A1A1A",   # Original: "#0A0A0A"
    
    # Change success color
    "accent_green": "#00FF00",  # Original: "#00FF88"
}
```

### Modify CSS

Edit `ui_config.py` → `BRUTALIST_CSS`:

```python
# Change header size
h1 {
    font-size: 64px !important;  # Original: 48px
}

# Add glow effect to buttons
.stButton button:hover {
    box-shadow: 0 0 20px #FF3366;
}
```

---

## 🐛 Example 9: Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'streamlit'"

**Solution:**
```bash
# Activate virtual environment
venv\Scripts\activate    # Windows
source venv/bin/activate # macOS/Linux

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Data won't load"

**Check CSV format:**
```python
import pandas as pd
df = pd.read_csv("your_file.csv")
print(df.columns.tolist())

# Should print:
# ['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']
```

**Fix column names:**
```python
# If columns are different, rename them
df.columns = ['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']
df.to_csv("fixed_file.csv", index=False)
```

### Issue: "Model training fails"

**Check data size:**
```python
df = pd.read_csv("your_file.csv")
print(f"Rows: {len(df)}")  # Should be >= 100
```

**Generate more data:**
```python
from sample_weather_generator import generate_synthetic_weather_data

df = generate_synthetic_weather_data(num_days=365)
df.to_csv("larger_dataset.csv", index=False)
```

---

## 💡 Pro Tips

1. **Better Predictions:**
   - Use 300+ days of data
   - Ensure minimal missing values
   - Real weather data works best

2. **Faster Training:**
   - Stick to 100-500 days for quick iterations
   - Use Streamlit caching (already implemented)

3. **Visualization:**
   - Zoom on Plotly charts (click & drag)
   - Download charts as PNG (camera icon)
   - Hover for detailed values

4. **Export for Analysis:**
   - Use JSON exports in Python/R
   - Import CSV in Excel for visualization
   - Track predictions over time

---

## 🚀 Next Steps

After mastering these examples:
1. Try real weather data from your location
2. Experiment with different state counts (edit `n_states`)
3. Modify discretization bins for your region
4. Build a prediction tracking dashboard
5. Integrate with weather APIs

**Happy Predicting! ⛈️**
