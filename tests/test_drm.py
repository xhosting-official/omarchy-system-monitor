import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location('drm_stats', Path(__file__).parents[1] / 'plugin/drm_stats.py')
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


def client(energy, capacity=1):
    return {'device':'0000:00:02.0','client':'42','driver':'i915',
            'engines':{'render':energy},'capacities':{'render':capacity}}


class DrmTests(unittest.TestCase):
    def test_standard_fdinfo_parse(self):
        row = m.parse_fdinfo('drm-driver: i915\ndrm-pdev: 0000:00:02.0\ndrm-client-id: 7\ndrm-engine-render: 1000000000 ns\ndrm-engine-capacity-render: 2\n')
        self.assertEqual(row['engines'], {'render':1000000000})
        self.assertEqual(row['capacities'], {'render':2})

    def test_duplicated_file_descriptors_do_not_double_gpu_load(self):
        stats = m.ClientStats()
        self.assertEqual(stats.update([client(0),client(0)],1),{})
        self.assertEqual(stats.update([client(1000000000),client(1000000000)],3)['0000:00:02.0'],50)

    def test_engine_capacity_normalizes_load(self):
        stats=m.ClientStats();stats.update([client(0,2)],1)
        self.assertEqual(stats.update([client(1000000000,2)],3)['0000:00:02.0'],25)

    def test_temporary_counter_regression_retains_high_water_mark(self):
        stats=m.ClientStats();stats.update([client(1000000000)],1)
        self.assertEqual(stats.update([client(900000000)],2),{})
        self.assertEqual(stats.update([client(2000000000)],3)['0000:00:02.0'],50)

    def test_non_drm_files_are_ignored(self):
        self.assertIsNone(m.parse_fdinfo('pos: 0\nflags: 0100000\n'))
