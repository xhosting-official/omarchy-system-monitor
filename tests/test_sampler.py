import importlib.util
import math
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / 'plugin'))
SPEC = importlib.util.spec_from_file_location('sampler', Path(__file__).parents[1] / 'plugin/sampler.py')
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class MetricsTests(unittest.TestCase):
    def test_cpu_clock_sources_and_hardware_limits_use_hz(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(m, 'SYS', Path(temporary)):
            for cpu, fields in {
                0: {'cpuinfo_cur_freq':'3210000', 'scaling_cur_freq':'4000000',
                    'cpuinfo_min_freq':'400000', 'cpuinfo_max_freq':'5200000'},
                1: {'scaling_cur_freq':'2800000', 'cpuinfo_min_freq':'600000', 'cpuinfo_max_freq':'4800000'},
            }.items():
                directory=Path(temporary)/f'devices/system/cpu/cpu{cpu}/cpufreq'
                directory.mkdir(parents=True)
                for name, value in fields.items(): (directory/name).write_text(value)
            clocks, low, high=m.cpu_frequencies('processor : 2\ncpu MHz : 1750.5\n', [0,1,2,3])
        self.assertEqual(clocks, {0:3210000000, 1:2800000000, 2:1750500000})
        self.assertEqual((low,high), (400000000,5200000000))

    def test_unavailable_cpu_clocks_do_not_invent_limits(self):
        with patch.object(m, 'read', return_value=''):
            self.assertEqual(m.cpu_frequencies('processor : 0\ncpu MHz : 0\n', [0]), ({},None,None))

    def test_only_active_nvidia_devices_are_queried(self):
        sample=m.Sampler.__new__(m.Sampler)
        sample.gpu_refresh=-100;sample.nvidia_devices=[Path('/gpu/0000:01:00.0'),Path('/gpu/0000:02:00.0')]
        sample.amd=[];sample.other_gpus=[]
        output='NVIDIA GPU, 40, 30, 100, 8000, 20, 1200, 6000, 00000000:01:00.0\n'
        with patch.object(m,'read',side_effect=lambda path, default='': 'suspended' if '02:00.0' in str(path) else 'active'), \
             patch.object(m,'command',return_value=output) as cmd:
            rows=sample.gpus(100)
        self.assertIn('--id=0000:01:00.0',cmd.call_args.args[0])
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]['usage'],30)
        self.assertTrue(rows[1]['sleeping'])
        self.assertIsNone(rows[1]['temp'])

    def test_generic_intel_sysfs_adapter_and_clock(self):
        with tempfile.TemporaryDirectory() as temporary:
            device=Path(temporary)/'0000:00:02.0';device.mkdir()
            (device/'vendor').write_text('0x8086')
            (device/'gpu_busy_percent').write_text('37')
            (device/'gt_cur_freq_mhz').write_text('1200')
            sample=m.Sampler.__new__(m.Sampler)
            sample.gpu_refresh=100;sample.nvidia_devices=[];sample.nvidia=[];sample.amd=[]
            sample.other_gpus=[device];sample.client_refresh=100;sample.client_usage={}
            rows=sample.gpus(101)
            self.assertEqual(rows[0]['vendor'],'Intel')
            self.assertEqual(rows[0]['clock_mhz'],1200)
            self.assertEqual(rows[0]['usage'],37)
            self.assertIsNone(rows[0]['temp'])

    def test_unsupported_adapter_does_not_invent_zero_metrics(self):
        with tempfile.TemporaryDirectory() as temporary:
            device=Path(temporary)/'unknown';device.mkdir()
            sample=m.Sampler.__new__(m.Sampler)
            sample.gpu_refresh=100;sample.nvidia_devices=[];sample.nvidia=[];sample.amd=[]
            sample.other_gpus=[device];sample.client_refresh=100;sample.client_usage={}
            row=sample.gpus(101)[0]
            self.assertEqual(row['vendor'],'DRM')
            self.assertIsNone(row['usage'])
            self.assertIsNone(row['clock_mhz'])
            self.assertIsNone(row['power'])

    def test_smt_threads_are_grouped_by_physical_package_and_core(self):
        old = {0: (100, 50), 1: (100, 50), 2: (100, 50)}
        new = {0: (200, 70), 1: (200, 110), 2: (200, 100)}
        rows = m.core_usage(old, new, {0: (0, 0), 1: (0, 0), 2: (1, 0)})
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['usage'], 60)
        self.assertEqual([x['id'] for x in rows[0]['logical']], [0, 1])
        self.assertEqual(rows[1]['package'], 1)

    def test_cpu_hotplug_starts_with_zero_load(self):
        rows = m.core_usage({}, {2: (100000, 90000)}, {})
        self.assertEqual(rows[0]['usage'], 0)

    def test_total_cpu_time_matches_equal_smt_core_average(self):
        # Four threads spend 80, 20, 40 and 0 ticks working out of 100 each.
        previous = ('cpu 0 0 0 400 0 0 0 0\n'
                    'cpu0 0 0 0 100\ncpu1 0 0 0 100\n'
                    'cpu2 0 0 0 100\ncpu3 0 0 0 100\n')
        current = ('cpu 140 0 0 660 0 0 0 0\n'
                   'cpu0 80 0 0 120\ncpu1 20 0 0 180\n'
                   'cpu2 40 0 0 160\ncpu3 0 0 0 200\n')
        cores = m.core_usage(m.logical_counters(previous), m.logical_counters(current),
                             {0: (0, 0), 1: (0, 0), 2: (0, 1), 3: (0, 1)})
        total = m.cpu_percent(m.cpu_counters(previous), m.cpu_counters(current))
        self.assertEqual([core['usage'] for core in cores], [50, 20])
        self.assertEqual(total, 35)
        self.assertEqual(total, sum(core['usage'] for core in cores) / len(cores))

    def test_total_weights_threads_when_cores_have_different_smt_counts(self):
        previous = {0: (100, 100), 1: (100, 100), 2: (100, 100)}
        current = {0: (200, 120), 1: (200, 180), 2: (200, 200)}
        cores = m.core_usage(previous, current, {0: (0, 0), 1: (0, 0), 2: (0, 1)})
        total = m.cpu_percent((300, 300), (600, 500))
        self.assertEqual([core['usage'] for core in cores], [50, 0])
        self.assertEqual(total, 33.3)
        self.assertNotEqual(total, sum(core['usage'] for core in cores) / len(cores))
        self.assertEqual(total, round(sum(core['usage'] * len(core['logical']) for core in cores) / 3, 1))

    def test_guest_time_not_counted_twice(self):
        self.assertEqual(m.cpu_counters('cpu 100 20 30 400 5 6 7 8 40 10'), (576, 405))

    def test_cpu_percent_handles_reset_and_zero_interval(self):
        self.assertEqual(m.cpu_percent((1000, 500), (1100, 525)), 75)
        self.assertEqual(m.cpu_percent((1000, 500), (1000, 500)), 0)
        self.assertEqual(m.cpu_percent((1000, 500), (100, 50)), 0)

    def test_counter_reset_never_becomes_negative_traffic(self):
        self.assertEqual(m.rates((10000, 50), (100, 150), 2), (0, 50))

    def test_new_interface_starts_with_zero_rate(self):
        sample = m.Sampler.__new__(m.Sampler)
        sample.previous_net = {}
        with patch.object(sample, 'net_counters', return_value={'eth0': (500000, 900000)}), \
             patch.object(m, 'read', side_effect=lambda path, default='': 'up' if str(path).endswith('operstate') else ''):
            result = sample.network(2)
        self.assertEqual(result['down'], 0)
        self.assertEqual(result['up'], 0)

    def test_btrfs_subvolumes_and_bind_mounts_count_once(self):
        disk = {'children': [{'fstype': 'btrfs', 'mountpoints': ['/', '/var/log', '/var/cache/pacman/pkg']} ]}
        stats = SimpleNamespace(f_blocks=1000, f_frsize=4096, f_bfree=300, f_bavail=280)
        with patch.object(m.os, 'statvfs', return_value=stats) as stat:
            result = m.mounted_usage(disk)
        self.assertEqual(stat.call_count, 1)
        self.assertEqual(result['total'], 4096000)
        self.assertEqual(result['free'], 280 * 4096)
        self.assertEqual(result['mounts'], ['/'])

    def test_inaccessible_mount_can_fall_back_to_another_mount(self):
        stats = SimpleNamespace(f_blocks=10, f_frsize=4096, f_bfree=3, f_bavail=2)
        disk = {'fstype': 'ext4', 'mountpoints': ['/a', '/another']}
        with patch.object(m.os, 'statvfs', side_effect=[PermissionError(), stats]):
            self.assertEqual(m.mounted_usage(disk)['mounts'], ['/another'])

    def test_unmounted_disk_is_not_automatically_mounted(self):
        with patch.object(m.os, 'statvfs') as stat:
            result = m.mounted_usage({'fstype': 'ext4', 'mountpoints': []})
        self.assertFalse(result['mounted'])
        stat.assert_not_called()

    def test_unknown_driver_values_are_unavailable_not_nan(self):
        for value in ('[N/A]', 'N/A', 'nan', 'inf', None):
            self.assertIsNone(m.number(value))
        self.assertEqual(m.number('43.5'), 43.5)

    def test_sleeping_nvidia_is_not_woken_up(self):
        sample = m.Sampler.__new__(m.Sampler)
        sample.gpu_refresh = -100
        sample.nvidia_devices = [Path('/gpu')]
        sample.amd = []
        sample.other_gpus = []
        with patch.object(m, 'read', return_value='suspended'), patch.object(m, 'command') as cmd:
            result = sample.gpus(100)
        cmd.assert_not_called()
        self.assertTrue(result[0]['sleeping'])
        self.assertIsNone(result[0]['temp'])

    def test_names_are_bounded_and_control_characters_removed(self):
        self.assertEqual(m.text('a\nb\x00c', 2), 'ab')
        self.assertEqual(len(m.text('x' * 200)), 96)


if __name__ == '__main__':
    unittest.main()
