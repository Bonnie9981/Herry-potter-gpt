import unittest

from scripts.simulation_dry_run import run_dry_run


class SimulationDryRunTests(unittest.TestCase):
    def test_isolated_day_mechanics_and_save_round_trip(self):
        result = run_dry_run()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["clock_end"], "1991-09-01T08:10:00")
        self.assertEqual(result["save_round_trip"], "PASS")
        self.assertEqual(result["scope"], "mechanics-only; synthetic locations and entities; no canon claims")


if __name__ == "__main__":
    unittest.main()
