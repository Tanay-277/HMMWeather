# 🚀 Quick Start Guide - HMM Weather Predictor

## ⚡ 5-Minute Setup

### Windows Users

1. **Double-click `setup.bat`** or run in Command Prompt:
   ```cmd
   setup.bat
   ```

2. **Activate virtual environment:**
   ```cmd
   venv\Scripts\activate
   ```

3. **Run the application:**
   ```cmd
   streamlit run app.py
   ```

4. **Open your browser** at `http://localhost:8501`

---

### macOS/Linux Users

1. **Make setup script executable and run:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```

4. **Open your browser** at `http://localhost:8501`

---

## 🎮 Using the App

### Step 1: Generate Data
- In the sidebar, select "Generate Synthetic Data"
- Choose 365 days
- Click "🔄 GENERATE DATA"

### Step 2: Train Model
- Click "🚀 TRAIN MODEL" in sidebar
- Wait 5-10 seconds for training

### Step 3: Explore Predictions
- View current state and next-day prediction
- Explore transition heatmap
- Check Viterbi path visualization
- Adjust forecast horizon (1-5 days)


### Step 4: Export Results
- Download predictions as JSON
- Export transition matrix as CSV
- Save Viterbi path for analysis

---

## 📁 Project Structure

After setup, your directory should look like:

```
HMMWeather/
├── venv/                    # Virtual environment (created by setup)
├── .streamlit/
│   └── config.toml          # Streamlit theme (created by setup)
├── src/                     # (Optional) Modular code
├── data/                    # (Optional) CSV storage
├── app.py                   # Main application ⭐
├── data_manager.py          # Data preprocessing
├── model_engine.py          # HMM implementation
├── sample_weather_generator.py  # Synthetic data
├── ui_config.py             # UI styles
├── requirements.txt         # Dependencies
├── README.md                # Full documentation
├── QUICKSTART.md            # This file
├── setup.bat                # Windows setup script
└── setup.sh                 # macOS/Linux setup script
```

---

## 🛠️ Manual Setup (Alternative)

If the setup script doesn't work:

1. **Create directories:**
   ```bash
   mkdir src data .streamlit
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Copy config file:**
   ```bash
   cp config.toml.template .streamlit/config.toml
   ```

6. **Run the app:**
   ```bash
   streamlit run app.py
   ```

---

## 🐛 Troubleshooting

### "Python is not recognized"
- Install Python 3.8+ from [python.org](https://www.python.org/)
- Make sure to check "Add Python to PATH" during installation

### "pip: command not found"
- Python installation may be incomplete
- Try: `python -m pip install -r requirements.txt`

### "Streamlit won't start"
- Make sure virtual environment is activated (you should see `(venv)` in terminal)
- Try: `python -m streamlit run app.py`

### "Data won't load"
- Click "🔄 GENERATE DATA" to create synthetic data first
- Or upload a CSV with columns: Date, Temp, Humidity, Pressure, Precipitation

---

## 📊 Sample CSV Format

If you want to upload your own data:

```csv
Date,Temp,Humidity,Pressure,Precipitation
2023-01-01,18.5,72.3,1012.5,0.0
2023-01-02,19.2,68.1,1013.8,1.2
2023-01-03,20.1,65.5,1014.2,0.0
2023-01-04,17.8,75.2,1011.9,3.5
```

**Requirements:**
- Column names must match exactly
- Date format: YYYY-MM-DD
- At least 100 rows recommended
- Numeric values for Temp, Humidity, Pressure, Precipitation

---

## 🎨 UI Features

The brutalist dark theme includes:
- ⬛ Near-black background (#0A0A0A)
- ⬜ Stark white text (#FFFFFF)
- 🟥 Bold pink accents (#FF3366)
- 🟩 Neon green for success (#00FF88)
- 🔠 Monospace fonts (Space Mono)
- 📐 Hard edges, no rounded corners
- 📊 High-contrast visualizations

---

## 💡 Tips

- **Best performance:** Use 200-500 days of data
- **Faster training:** Smaller datasets train faster
- **Better predictions:** More data = more accurate state transitions
- **Try different horizons:** Compare 1-day vs 5-day forecasts
- **Export data:** Download JSON predictions for further analysis

---

## 📚 Next Steps

- Read the full [README.md](README.md) for technical details
- Explore the code in `model_engine.py` to understand HMM
- Modify `ui_config.py` to customize colors and styles
- Generate longer datasets in `sample_weather_generator.py`

---

## 🆘 Need Help?

Check the full documentation in **README.md** or review the error messages in the Streamlit interface.

**Happy Predicting! ⛈️**
