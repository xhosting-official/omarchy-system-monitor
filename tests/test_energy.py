import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location('energy', Path(__file__).parents[1] / 'energy-reader.py')
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class EnergyTests(unittest.TestCase):
    def test_energy_to_power_conversion(self):
        self.assertEqual(m.watts(50000000, 70000000, 2, 100000000), 10)

    def test_energy_counter_wrap(self):
        self.assertEqual(m.watts(9000000, 1000000, 2, 10000000), 1)

    def test_invalid_sample_does_not_invent_a_reading(self):
        self.assertIsNone(m.watts(0, 10, 0, 100))
        self.assertIsNone(m.watts(0, 10, 2, 0))
        self.assertIsNone(m.watts(0, 10**20, 2, 10**21))
