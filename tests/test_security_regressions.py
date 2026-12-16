"""Verify that default web ingestion does not retain or share CSV files."""
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from src.application_service import WeatherPGMService


class RequestFileIsolationTests(unittest.TestCase):
    def test_default_ingestion_is_unique_and_cleans_up(self):
        service = WeatherPGMService()
        paths = []

        def process(path, test_size):
            self.assertTrue(Path(path).is_file())
            paths.append(path)
            return 'train', 'test', 'processed'

        with patch('src.application_service.fetch_open_meteo_daily', return_value=pd.DataFrame({'Temp': [20]})), \
             patch.object(service.data_manager, 'process_pipeline', side_effect=process):
            for _ in range(2):
                result = service.load_open_meteo_dataset(19, 73, '2026-01-01', '2026-01-02')
                self.assertEqual(result, ('processed', 'train', 'test'))
        self.assertEqual(len(set(paths)), 2)
        self.assertTrue(all(not Path(path).exists() for path in paths))

    def test_failed_preprocessing_also_cleans_up(self):
        service = WeatherPGMService()
        paths = []

        def fail(path, test_size):
            paths.append(path)
            raise ValueError('Invalid CSV')

        with patch('src.application_service.fetch_open_meteo_daily', return_value=pd.DataFrame({'Temp': [20]})), \
             patch.object(service.data_manager, 'process_pipeline', side_effect=fail):
            with self.assertRaises(ValueError):
                service.load_open_meteo_dataset(19, 73, '2026-01-01', '2026-01-02')
        self.assertFalse(Path(paths[0]).exists())


if __name__ == '__main__':
    unittest.main()
