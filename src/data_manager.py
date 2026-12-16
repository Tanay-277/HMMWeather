"""
Data Manager - Weather Data Loading and Preprocessing
Handles CSV loading, discretization, encoding, and train/test splitting.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, List, Any
from pathlib import Path


class WeatherDataManager:
    """Manages weather data preprocessing for HMM training."""
    
    # Discretization bins
    TEMP_BINS: List[float] = [-np.inf, 15, 25, np.inf]
    TEMP_LABELS: List[str] = ['Cold', 'Mild', 'Hot']
    
    HUMIDITY_BINS: List[float] = [-np.inf, 40, 70, np.inf]
    HUMIDITY_LABELS: List[str] = ['Low', 'Medium', 'High']
    
    PRESSURE_BINS: List[float] = [-np.inf, 1010, 1020, np.inf]
    PRESSURE_LABELS: List[str] = ['Low', 'Normal', 'High']
    
    PRECIP_BINS: List[float] = [-np.inf, 0.1, 5, np.inf]
    PRECIP_LABELS: List[str] = ['None', 'Light', 'Heavy']

    # Additional variable bins/labels (simple quantile-based or fixed for now)
    SURFACE_PRESSURE_BINS: List[float] = [-np.inf, 1010, 1020, np.inf]
    SURFACE_PRESSURE_LABELS: List[str] = ['Low', 'Normal', 'High']

    RELATIVE_HUMIDITY_BINS: List[float] = [-np.inf, 40, 70, np.inf]
    RELATIVE_HUMIDITY_LABELS: List[str] = ['Low', 'Medium', 'High']

    WIND_SPEED_BINS: List[float] = [-np.inf, 2, 6, np.inf]
    WIND_SPEED_LABELS: List[str] = ['Calm', 'Breezy', 'Windy']

    SOIL_MOISTURE_BINS: List[float] = [-np.inf, 0.1, 0.3, np.inf]
    SOIL_MOISTURE_LABELS: List[str] = ['Dry', 'Moist', 'Wet']

    VPD_BINS: List[float] = [-np.inf, 0.5, 1.5, np.inf]
    VPD_LABELS: List[str] = ['Low', 'Medium', 'High']

    # Open-Meteo weather code to hidden-state mapping
    # WMO weather interpretation codes grouped into project states
    WEATHER_CODE_TO_STATE: Dict[int, str] = {
        # Sunny / clear-like
        0: 'Sunny', 1: 'Sunny', 2: 'Sunny',
        # Cloudy / fog-like
        3: 'Cloudy', 45: 'Cloudy', 48: 'Cloudy',
        # Rainy / precipitation / thunder / snow
        51: 'Rainy', 53: 'Rainy', 55: 'Rainy',
        56: 'Rainy', 57: 'Rainy',
        61: 'Rainy', 63: 'Rainy', 65: 'Rainy',
        66: 'Rainy', 67: 'Rainy',
        71: 'Rainy', 73: 'Rainy', 75: 'Rainy', 77: 'Rainy',
        80: 'Rainy', 81: 'Rainy', 82: 'Rainy',
        85: 'Rainy', 86: 'Rainy',
        95: 'Rainy', 96: 'Rainy', 99: 'Rainy'
    }
    HIDDEN_STATE_ORDER: List[str] = ['Sunny', 'Rainy', 'Cloudy']
    
    def __init__(self):
        """Initialize the data manager."""
        self.raw_data: pd.DataFrame = None
        self.discretized_data: pd.DataFrame = None
        self.encoded_observations: np.ndarray = None
        self.observation_map: Dict[str, int] = {}
        self.reverse_observation_map: Dict[int, str] = {}
        self.bin_edges: Dict[str, np.ndarray] = {}
        
    def load_weather_data(self, file_path: str) -> pd.DataFrame:
        """
        Load weather data from CSV file.
        
        Args:
            file_path: Path to CSV file with columns: Date, Temp, Humidity, Pressure, Precipitation
            
        Returns:
            Loaded DataFrame
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If required columns are missing
        """
        if not Path(file_path).exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        df = pd.read_csv(file_path)

        # Normalize Open-Meteo and alternate schemas to internal names
        df = self.standardize_open_meteo_columns(df)
        
        # Validate required columns
        required_cols = ['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']
        missing_cols = set(required_cols) - set(df.columns)
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        # Convert Date column to datetime
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Sort by date
        df = df.sort_values('Date').reset_index(drop=True)
        
        self.raw_data = df
        print(f"Loaded {len(df)} rows from {file_path}")
        
        return df
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values using forward-fill (time-series standard).
        
        Args:
            df: DataFrame with potential missing values
            
        Returns:
            DataFrame with missing values filled
        """
        df = df.copy()
        
        # Count missing before
        missing_before = df.isnull().sum().sum()
        
        # Forward fill for time-series continuity
        numeric_cols = [
            'Temp', 'Humidity', 'Pressure', 'Precipitation',
            'SurfacePressure', 'RelativeHumidity', 'WindSpeed', 'SoilMoisture', 'VaporPressureDeficit'
        ]
        present_cols = [col for col in numeric_cols if col in df.columns]
        df[present_cols] = df[present_cols].ffill()
        
        # If first rows are NaN, back-fill
        df[present_cols] = df[present_cols].bfill()
        
        # Count missing after
        missing_after = df.isnull().sum().sum()
        
        if missing_before > 0:
            print(f"Filled {missing_before - missing_after} missing values")
        
        return df
    
    def standardize_open_meteo_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardize input schema to internal column names.

        Supports Open-Meteo style columns:
        - temperature_2m_mean
        - relative_humidity_2m_mean
        - surface_pressure_mean
        - precipitation_sum
        - weather_code / weathercode (optional)
        """
        df = df.copy()

        rename_map = {
            'time': 'Date',
            'date': 'Date',
            'temperature_2m_mean': 'Temp',
            'relative_humidity_2m_mean': 'Humidity',
            'surface_pressure_mean': 'Pressure',
            'precipitation_sum': 'Precipitation',
            'weathercode': 'weather_code',
            # Additional variables
            'surface_pressure_mean': 'SurfacePressure',
            'relative_humidity_2m_mean': 'RelativeHumidity',
            'windspeed_10m_mean': 'WindSpeed',
            'soil_moisture_0_7cm_mean': 'SoilMoisture',
            'vapor_pressure_deficit_mean': 'VaporPressureDeficit'
        }

        applicable_map = {k: v for k, v in rename_map.items() if k in df.columns}
        if applicable_map:
            df = df.rename(columns=applicable_map)

        return df

    def map_weather_code_to_hidden_state(self, weather_code: Any) -> str:
        """
        Map Open-Meteo weather code to hidden weather state.

        Returns one of: Sunny, Rainy, Cloudy.
        Unknown codes default to Cloudy for conservative behavior.
        """
        try:
            code = int(weather_code)
        except (TypeError, ValueError):
            return 'Cloudy'

        return self.WEATHER_CODE_TO_STATE.get(code, 'Cloudy')

    def add_hidden_state_from_weather_code(
        self,
        df: pd.DataFrame,
        code_column: str = 'weather_code'
    ) -> pd.DataFrame:
        """
        Add hidden-state labels/ids from Open-Meteo weather code column if available.
        """
        df = df.copy()
        if code_column not in df.columns:
            return df

        df['HiddenState'] = df[code_column].apply(self.map_weather_code_to_hidden_state)

        state_to_id = {name: idx for idx, name in enumerate(self.HIDDEN_STATE_ORDER)}
        df['HiddenStateId'] = df['HiddenState'].map(state_to_id).astype(int)

        return df

    def discretize_observations(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """
        Convert continuous values into categorical observations.
        
        Discretization:
        - Temperature: Cold (<15°C), Mild (15-25°C), Hot (>25°C)
        - Humidity: Low (<40%), Medium (40-70%), High (>70%)
        - Pressure: Low (<1010 hPa), Normal (1010-1020 hPa), High (>1020 hPa)
        - Precipitation: None (<0.1mm), Light (0.1-5mm), Heavy (>5mm)
        
        Args:
            df: DataFrame with continuous weather values
            
        Returns:
            DataFrame with discretized categorical columns
        """
        df = df.copy()
        
        # Quantile binning for all continuous variables
        def quantile_bin(series, labels):
            if fit:
                values = series.dropna().to_numpy(dtype=float)
                if len(values) == 0 or not np.isfinite(values).all():
                    raise ValueError(f'No finite training values for {series.name}')
                edges = np.unique(np.quantile(values, np.linspace(0, 1, len(labels) + 1)))
                if len(edges) < 2:
                    edges = np.array([-np.inf, np.inf])
                else:
                    edges[0], edges[-1] = -np.inf, np.inf
                self.bin_edges[series.name] = edges
            if series.name not in self.bin_edges:
                raise ValueError('Fit training bins before transforming test data')
            edges = self.bin_edges[series.name]
            return pd.cut(series, bins=edges, labels=labels[:len(edges)-1], include_lowest=True)

        df['Temp_Cat'] = quantile_bin(df['Temp'], self.TEMP_LABELS)
        df['Humidity_Cat'] = quantile_bin(df['Humidity'], self.HUMIDITY_LABELS)
        df['Pressure_Cat'] = quantile_bin(df['Pressure'], self.PRESSURE_LABELS)
        df['Precip_Cat'] = quantile_bin(df['Precipitation'], self.PRECIP_LABELS)

        # Additional variables (if present)
        if 'SurfacePressure' in df.columns:
            df['SurfacePressure_Cat'] = quantile_bin(df['SurfacePressure'], self.SURFACE_PRESSURE_LABELS)
        if 'RelativeHumidity' in df.columns:
            df['RelativeHumidity_Cat'] = quantile_bin(df['RelativeHumidity'], self.RELATIVE_HUMIDITY_LABELS)
        if 'WindSpeed' in df.columns:
            df['WindSpeed_Cat'] = quantile_bin(df['WindSpeed'], self.WIND_SPEED_LABELS)
        if 'SoilMoisture' in df.columns:
            df['SoilMoisture_Cat'] = quantile_bin(df['SoilMoisture'], self.SOIL_MOISTURE_LABELS)
        if 'VaporPressureDeficit' in df.columns:
            df['VPD_Cat'] = quantile_bin(df['VaporPressureDeficit'], self.VPD_LABELS)
        
        self.discretized_data = df
        print(f"Discretized observations into categories (quantile binning)")
        
        return df
    
    def encode_observations(self, df: pd.DataFrame, fit: bool = True) -> np.ndarray:
        """
        Encode categorical observations as integers for HMM.
        
        Creates combined observation strings (e.g., "Cold-High-Normal-None")
        and maps them to integer codes.
        
        Args:
            df: DataFrame with discretized categories
            
        Returns:
            Array of integer-encoded observations
        """
        # Combine categories into single observation string
        cat_cols = ['Temp_Cat', 'Humidity_Cat', 'Pressure_Cat', 'Precip_Cat']
        # Add new variable categories if present
        for col in ['SurfacePressure_Cat', 'RelativeHumidity_Cat', 'WindSpeed_Cat', 'SoilMoisture_Cat', 'VPD_Cat']:
            if col in df.columns:
                cat_cols.append(col)
        observation_strings = df[cat_cols].astype(str).agg('-'.join, axis=1)
        
        # Create mapping from unique observations to integers
        unique_obs = observation_strings.unique()
        if fit:
            self.observation_map = {'<unseen>': 0, **{obs: idx + 1 for idx, obs in enumerate(unique_obs)}}
            self.reverse_observation_map = {idx: obs for obs, idx in self.observation_map.items()}
        elif not self.observation_map:
            raise ValueError('Fit training vocabulary before transforming test data')
        
        # Encode observations
        self.encoded_observations = observation_strings.map(self.observation_map).fillna(0).to_numpy(dtype=int)
        
        print(f"Encoded {len(unique_obs)} unique observation types")
        
        return self.encoded_observations

    def estimate_hmm_parameters_from_labels(
        self,
        observations: np.ndarray,
        hidden_state_ids: np.ndarray,
        smoothing: float = 1e-6
    ) -> Dict[str, np.ndarray]:
        """
        Estimate supervised HMM matrices from labeled state sequence.

        Returns:
            - pi: initial state distribution
            - A: transition matrix, shape (n_states, n_states)
            - B: emission matrix, shape (n_states, n_observations)
        """
        if len(observations) != len(hidden_state_ids):
            raise ValueError("observations and hidden_state_ids must have same length")

        n_states = len(self.HIDDEN_STATE_ORDER)
        n_observations = len(self.observation_map)

        pi = np.full(n_states, smoothing, dtype=float)
        A = np.full((n_states, n_states), smoothing, dtype=float)
        B = np.full((n_states, n_observations), smoothing, dtype=float)

        if len(hidden_state_ids) > 0:
            pi[int(hidden_state_ids[0])] += 1.0

        for i in range(len(hidden_state_ids) - 1):
            s_from = int(hidden_state_ids[i])
            s_to = int(hidden_state_ids[i + 1])
            A[s_from, s_to] += 1.0

        for s, o in zip(hidden_state_ids, observations):
            B[int(s), int(o)] += 1.0

        pi /= pi.sum()
        A /= A.sum(axis=1, keepdims=True)
        B /= B.sum(axis=1, keepdims=True)

        return {'pi': pi, 'A': A, 'B': B}
    
    def split_train_test(
        self,
        observations: np.ndarray,
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Split observations into train and test sets (chronological split).
        
        Args:
            observations: Array of encoded observations
            test_size: Proportion of data for testing (default: 0.2)
            
        Returns:
            Tuple of (train_observations, test_observations)
        """
        split_idx = int(len(observations) * (1 - test_size))
        
        train = observations[:split_idx]
        test = observations[split_idx:]
        
        print(f"Split data: {len(train)} train, {len(test)} test")
        
        return train, test
    
    def process_pipeline(
        self,
        file_path: str,
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame]:
        """
        Complete preprocessing pipeline: load → handle missing → discretize → encode → split.
        
        Args:
            file_path: Path to CSV file
            test_size: Test set proportion
            
        Returns:
            Tuple of (train_data, test_data, discretized_df)
        """
        print("\n" + "="*60)
        print("WEATHER DATA PREPROCESSING PIPELINE")
        print("="*60)
        
        # Load data
        df = self.load_weather_data(file_path)
        
        if not 0 < test_size < 1:
            raise ValueError('test_size must be between zero and one')
        split = int(len(df) * (1 - test_size))
        if split < 2 or split >= len(df):
            raise ValueError('Need nonempty train/test sequences and at least two training rows')
        # Split before fitting imputation, bins or vocabulary. No held-out values
        # contribute to learned preprocessing parameters.
        training = self.handle_missing_values(df.iloc[:split].copy())
        testing = pd.concat([training.tail(1), df.iloc[split:].copy()], ignore_index=True)
        testing = self.handle_missing_values(testing).iloc[1:].copy()
        training = self.discretize_observations(self.add_hidden_state_from_weather_code(training), fit=True)
        testing = self.discretize_observations(self.add_hidden_state_from_weather_code(testing), fit=False)
        train = self.encode_observations(training, fit=True)
        test = self.encode_observations(testing, fit=False)
        self.encoded_observations = np.concatenate([train, test])
        df = pd.concat([training, testing], ignore_index=True)
        self.discretized_data = df
        
        print("="*60)
        print(f"Pipeline complete!")
        print("="*60 + "\n")
        
        return train, test, df
    
    def get_observation_label(self, obs_code: int) -> str:
        """
        Get human-readable label for observation code.
        
        Args:
            obs_code: Integer observation code
            
        Returns:
            Observation label string
        """
        return self.reverse_observation_map.get(obs_code, "Unknown")

# (Removed add_external_features: external dataset integration is out of scope for academic mini-project)


    def assign_season(self, df: pd.DataFrame, date_col: str = "Date") -> pd.DataFrame:
        """
        Assign a 'Season' column to the DataFrame based on the date.

        - Monsoon: June (6), July (7), August (8), September (9)
        - Winter: December (12), January (1), February (2)
        - Summer: March (3), April (4), May (5)
        - Other: 'Other'

        Args:
            df: DataFrame with a date column
            date_col: Name of the date column

        Returns:
            DataFrame with a new 'Season' column
        """
        df = df.copy()
        months = df[date_col].dt.month
        conditions = [
            months.isin([6, 7, 8, 9]),
            months.isin([12, 1, 2]),
            months.isin([3, 4, 5])
        ]
        choices = ['Monsoon', 'Winter', 'Summer']
        df['Season'] = np.select(conditions, choices, default='Other')
        print("Assigned 'Season' column based on date.")
        return df

    def detect_monsoon_transition(self, df: pd.DataFrame, column: str = "Precipitation", pen: int = 10) -> pd.DataFrame:
        """
        Detect monsoon transition using change point detection (ruptures).
        Adds a 'MonsoonTransition' column: 1 at detected change point, 0 elsewhere.

        Args:
            df: DataFrame with time-series data
            column: Column to analyze for change points (default: Precipitation)
            pen: Penalty value for change point detection

        Returns:
            DataFrame with 'MonsoonTransition' column
        """
        try:
            import ruptures as rpt
        except ImportError:
            print("ruptures library not installed. Skipping monsoon transition detection.")
            df['MonsoonTransition'] = 0
            return df

        df = df.copy()
        signal = df[column].values
        algo = rpt.Pelt(model="rbf").fit(signal)
        result = algo.predict(pen=pen)
        df['MonsoonTransition'] = 0
        for idx in result:
            if idx < len(df):
                df.at[idx, 'MonsoonTransition'] = 1
        print(f"Detected {len(result)} change points for monsoon transition in '{column}'.")
        return df

# Example usage
if __name__ == "__main__":
    # Test the data manager
    manager = WeatherDataManager()
    
    # Process synthetic data
    train, test, df = manager.process_pipeline(
        "synthetic_weather.csv",
        test_size=0.2
    )
    
    # Assign season
    df = manager.assign_season(df)
    
    print(f"\nSample discretized data:")
    print(df[['Date', 'Season', 'Temp', 'Temp_Cat', 'Humidity', 'Humidity_Cat']].head(10))
    
    print(f"\nSample encoded observations: {train[:10]}")
    print(f"Decoded: {[manager.get_observation_label(x) for x in train[:10]]}")
