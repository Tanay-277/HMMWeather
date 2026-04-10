import unittest

from src.application_service import WeatherPGMService


class TestViterbiAnalytics(unittest.TestCase):
    def test_build_viterbi_analytics_counts_and_transitions(self):
        predicted_states = [0, 1, 1, 2, 0]
        state_names = ["Stable", "Transitional", "Volatile"]

        analytics = WeatherPGMService.build_viterbi_analytics(predicted_states, state_names)

        occupancy = {item["state"]: item["count"] for item in analytics["occupancy"]}
        self.assertEqual(occupancy["Stable"], 2)
        self.assertEqual(occupancy["Transitional"], 2)
        self.assertEqual(occupancy["Volatile"], 1)

        transitions = {
            (item["from_state"], item["to_state"]): item["count"]
            for item in analytics["transitions"]
        }
        self.assertEqual(transitions[("Stable", "Transitional")], 1)
        self.assertEqual(transitions[("Transitional", "Transitional")], 1)
        self.assertEqual(transitions[("Transitional", "Volatile")], 1)
        self.assertEqual(transitions[("Volatile", "Stable")], 1)


if __name__ == "__main__":
    unittest.main()
