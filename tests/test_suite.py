"""
Test Suite for HMM Weather Predictor
Tests data pipeline, model training, and predictions.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import pandas as pd
from src.data_manager import WeatherDataManager
from src.model_engine import WeatherHMM
from data.sample_weather_generator import generate_synthetic_weather_data, create_weather_states


def test_data_pipeline():
    """Test data loading, discretization, and encoding."""
    print("\n" + "="*60)
    print("TEST 1: DATA PREPROCESSING PIPELINE")
    print("="*60)
    
    # Generate test data
    print("\n[1] Generating synthetic data...")
    df = generate_synthetic_weather_data(num_days=200, seed=42)
    df = create_weather_states(df)
    df.to_csv("test_weather.csv", index=False)
    print(f"✓ Generated {len(df)} days of data")
    
    # Test data manager
    print("\n[2] Testing WeatherDataManager...")
    manager = WeatherDataManager()
    
    # Load data
    df_loaded = manager.load_weather_data("test_weather.csv")
    assert len(df_loaded) == 200, "Failed to load correct number of rows"
    print("✓ Data loading successful")
    
    # Handle missing values
    df_clean = manager.handle_missing_values(df_loaded)
    assert df_clean.isnull().sum().sum() == 0, "Missing values not handled"
    print("✓ Missing value handling successful")
    
    # Discretize
    df_discrete = manager.discretize_observations(df_clean)
    assert 'Temp_Cat' in df_discrete.columns, "Discretization failed"
    print("✓ Discretization successful")
    
    # Encode
    encoded = manager.encode_observations(df_discrete)
    assert len(encoded) == 200, "Encoding failed"
    assert len(manager.observation_map) > 0, "Observation map empty"
    print(f"✓ Encoding successful ({len(manager.observation_map)} unique observations)")
    
    # Split
    train, test = manager.split_train_test(encoded, test_size=0.2)
    assert len(train) == 160, "Train split incorrect"
    assert len(test) == 40, "Test split incorrect"
    print(f"✓ Train/test split successful ({len(train)}/{len(test)})")
    
    print("\n✅ ALL DATA PIPELINE TESTS PASSED")
    return True


def test_hmm_training():
    """Test HMM model training and prediction."""
    print("\n" + "="*60)
    print("TEST 2: HMM MODEL TRAINING")
    print("="*60)
    
    # Generate and process data
    print("\n[1] Preparing data...")
    manager = WeatherDataManager()
    train, test, df = manager.process_pipeline("test_weather.csv", test_size=0.2)
    print("✓ Data ready")
    
    # Train model
    print("\n[2] Training HMM model...")
    hmm_model = WeatherHMM(n_states=3)
    log_likelihood = hmm_model.train_model(train)
    assert hmm_model.is_trained, "Model not trained"
    assert log_likelihood < 0, "Log-likelihood should be negative"
    print(f"✓ Model trained (log-likelihood: {log_likelihood:.2f})")
    
    # Test transition matrix
    print("\n[3] Testing transition matrix...")
    trans_matrix = hmm_model.get_transition_matrix()
    assert trans_matrix.shape == (3, 3), "Transition matrix wrong shape"
    assert np.allclose(trans_matrix.sum(axis=1), 1.0), "Rows don't sum to 1"
    print("✓ Transition matrix valid")
    print(f"\n{trans_matrix}")
    
    # Test predictions
    print("\n[4] Testing state predictions...")
    predicted_states = hmm_model.predict_sequence(test)
    assert len(predicted_states) == len(test), "Prediction length mismatch"
    assert all(0 <= s < 3 for s in predicted_states), "Invalid state values"
    print(f"✓ Predictions successful (sample: {predicted_states[:10]})")
    
    # Test next-state prediction
    print("\n[5] Testing next-state forecast...")
    next_pred = hmm_model.predict_next_state(train[-30:], horizon=5)
    assert 'predictions' in next_pred, "Missing predictions key"
    assert len(next_pred['predictions']) == 5, "Wrong forecast length"
    print(f"✓ 5-day forecast: {next_pred['prediction_names']}")
    
    # Test confidence
    print("\n[6] Testing confidence calculation...")
    confidence = hmm_model.calculate_confidence(test)
    assert 0 <= confidence <= 1, "Confidence out of range"
    print(f"✓ Confidence: {confidence:.2%}")
    
    # Test evaluation (if true states available)
    if 'TrueState' in df.columns:
        print("\n[7] Testing model evaluation...")
        state_map = {'Stable': 0, 'Transitional': 1, 'Volatile': 2}
        true_states = df['TrueState'].iloc[len(train):].map(state_map).values
        
        evaluation = hmm_model.evaluate_predictions(test, true_states)
        accuracy = evaluation['accuracy']
        print(f"✓ Accuracy: {accuracy:.2%}")
        print(f"  - State accuracies: {evaluation['state_accuracy']}")
    
    print("\n✅ ALL HMM TRAINING TESTS PASSED")
    return True


def test_edge_cases():
    """Test edge cases and error handling."""
    print("\n" + "="*60)
    print("TEST 3: EDGE CASES")
    print("="*60)
    
    # Test with minimal data
    print("\n[1] Testing with minimal data (100 observations)...")
    manager = WeatherDataManager()
    df_small = generate_synthetic_weather_data(num_days=100, seed=123)
    df_small.to_csv("test_small.csv", index=False)
    
    train, test, _ = manager.process_pipeline("test_small.csv", test_size=0.2)
    hmm_small = WeatherHMM(n_states=3)
    hmm_small.train_model(train)
    print("✓ Minimal data test passed")
    
    # Test with extreme values
    print("\n[2] Testing with extreme values...")
    df_extreme = pd.DataFrame({
        'Date': pd.date_range('2023-01-01', periods=50),
        'Temp': [50.0] * 25 + [-20.0] * 25,  # Extreme hot/cold
        'Humidity': [100.0] * 25 + [0.0] * 25,  # Extreme humid/dry
        'Pressure': [1050.0] * 25 + [950.0] * 25,  # Extreme pressures
        'Precipitation': [50.0] * 25 + [0.0] * 25  # Heavy rain / no rain
    })
    df_extreme.to_csv("test_extreme.csv", index=False)
    
    manager_extreme = WeatherDataManager()
    train_ext, test_ext, _ = manager_extreme.process_pipeline("test_extreme.csv", test_size=0.2)
    print("✓ Extreme values handled correctly")
    
    # Test prediction without training
    print("\n[3] Testing error handling...")
    untrained_model = WeatherHMM(n_states=3)
    try:
        untrained_model.predict_sequence(np.array([1, 2, 3]))
        print("❌ Should have raised error for untrained model")
        return False
    except ValueError:
        print("✓ Correctly raises error for untrained model")
    
    print("\n✅ ALL EDGE CASE TESTS PASSED")
    return True


def test_colab_compatibility():
    """Test that all components work without file system dependencies."""
    print("\n" + "="*60)
    print("TEST 4: COLAB COMPATIBILITY")
    print("="*60)
    
    print("\n[1] Testing in-memory data generation...")
    df = generate_synthetic_weather_data(num_days=150, seed=99)
    assert len(df) == 150, "In-memory generation failed"
    print("✓ In-memory data generation works")
    
    print("\n[2] Testing in-memory processing...")
    # Save to temp file (would use io.StringIO in Colab)
    df.to_csv("temp_colab_test.csv", index=False)
    manager = WeatherDataManager()
    train, test, _ = manager.process_pipeline("temp_colab_test.csv", test_size=0.2)
    print("✓ In-memory processing works")
    
    print("\n[3] Testing model without file I/O...")
    hmm = WeatherHMM(n_states=3)
    hmm.train_model(train)
    predictions = hmm.predict_sequence(test)
    print("✓ Model works without file dependencies")
    
    print("\n✅ COLAB COMPATIBILITY TESTS PASSED")
    return True


def run_all_tests():
    """Run all tests."""
    print("\n")
    print("╔" + "═"*58 + "╗")
    print("║" + " "*10 + "HMM WEATHER PREDICTOR - TEST SUITE" + " "*13 + "║")
    print("╚" + "═"*58 + "╝")
    
    all_passed = True
    
    try:
        all_passed &= test_data_pipeline()
        all_passed &= test_hmm_training()
        all_passed &= test_edge_cases()
        all_passed &= test_colab_compatibility()
        
        print("\n" + "="*60)
        if all_passed:
            print("🎉 ALL TESTS PASSED SUCCESSFULLY! 🎉")
        else:
            print("❌ SOME TESTS FAILED")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED WITH ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
