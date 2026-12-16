import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from src.data_manager import WeatherDataManager
from src.model_engine import WeatherHMM


class ModelRegressionTests(unittest.TestCase):
    def test_training_alphabet_handles_gaps_and_reserved_unseen_symbol(self):
        model = WeatherHMM(n_states=2)
        model.train_model(np.array([1, 3] * 20))
        self.assertEqual(model.n_observations, 4)
        self.assertTrue(np.all(model.model.emissionprob_[:, 0] > 0))
        self.assertEqual(len(model.predict_sequence(np.array([0, 3, 1]))), 3)
        self.assertTrue(np.isfinite(model.calculate_confidence(np.array([0, 3, 1]))))

    def test_heldout_values_do_not_change_training_bins_or_vocabulary(self):
        managers = []
        trains = []
        with tempfile.TemporaryDirectory() as directory:
            for index, heldout in enumerate([100, 100000]):
                frame = pd.DataFrame({
                    'Date': pd.date_range('2026-01-01', periods=20),
                    'Temp': list(range(16)) + [heldout] * 4,
                    'Humidity': list(range(40, 56)) + [heldout] * 4,
                    'Pressure': list(range(1000, 1016)) + [heldout] * 4,
                    'Precipitation': list(range(16)) + [heldout] * 4,
                })
                path = Path(directory) / f'{index}.csv'
                frame.to_csv(path, index=False)
                manager = WeatherDataManager()
                train, test, _ = manager.process_pipeline(str(path))
                managers.append(manager); trains.append(train)
                self.assertTrue(np.all(test < len(manager.observation_map)))
        np.testing.assert_array_equal(trains[0], trains[1])
        self.assertEqual(managers[0].observation_map, managers[1].observation_map)
        for key in managers[0].bin_edges:
            np.testing.assert_array_equal(managers[0].bin_edges[key], managers[1].bin_edges[key])


if __name__ == '__main__':
    unittest.main()
