"""Temperature writes use fake backends only; tests never touch hardware."""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('thermal_control', ROOT / 'thermal-control.py')
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class ThermalTests(unittest.TestCase):
    def test_only_integer_five_degree_targets_within_ceiling_are_allowed(self):
        for value in ('50', '75', '95'):
            self.assertEqual(m.target_value(value, 95), int(value))
        for value in ('49', '51', '100', '125', '-5', '75.0', '75;id', '--help', '075', '', 'nan'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                m.target_value(value, 95)

    def test_ryzen_limit_requires_one_bounded_exact_table_row(self):
        row = '| THM LIMIT CORE | 95.000 | tctl-temp |\n'
        self.assertEqual(m.parse_ryzen_limit(row), 95)
        for value in ('', row + row, row.replace('95.000', '0.000'), row.replace('95.000', 'nan'),
                      row.replace('95.000', '200.000'), row.replace('CORE', 'GFX')):
            with self.subTest(value=value), self.assertRaises(ValueError):
                m.parse_ryzen_limit(value)

    def operate(self, action, argument=None, existing=None, readings=(95, 75)):
        backend = Mock(name='hardware')
        backend.name = 'ryzenadj'; backend.identity = 'test'; backend.factory = 100
        backend.current.side_effect = readings
        state = existing if existing is not None else {}
        with patch.object(m, 'Backend', return_value=backend), patch.object(m, 'read', return_value='boot'), \
             patch.object(m, 'read_state', return_value=state), patch.object(m, 'publish') as publish:
            value = m.operate(action, argument)
        return value, backend, publish

    def test_initialization_captures_lower_firmware_limit_without_writing(self):
        state, backend, publish = self.operate('init', readings=(95,))
        self.assertEqual(state['ceiling'], 95)
        self.assertEqual(state['baseline'], 95)
        backend.write.assert_not_called()

    def test_lowering_target_is_confirmed_by_a_second_hardware_read(self):
        state, backend, publish = self.operate('set', '75')
        backend.write.assert_called_once_with(75)
        self.assertEqual(state['current'], 75)
        self.assertEqual(state['status'], 'ready')
        self.assertEqual(publish.call_args_list[0].args[0]['status'], 'applying')

    def test_request_above_captured_firmware_ceiling_never_writes(self):
        backend = Mock(); backend.name = 'ryzenadj'; backend.identity = 'test'; backend.factory = 100; backend.current.return_value = 95
        with patch.object(m, 'Backend', return_value=backend), patch.object(m, 'read', return_value='boot'), \
             patch.object(m, 'read_state', return_value={}), patch.object(m, 'publish'), self.assertRaises(ValueError):
            m.operate('set', '100')
        backend.write.assert_not_called()

    def test_failed_readback_cannot_publish_success(self):
        backend = Mock(); backend.name = 'ryzenadj'; backend.identity = 'test'; backend.factory = 100
        backend.current.side_effect = [95, 90]
        with patch.object(m, 'Backend', return_value=backend), patch.object(m, 'read', return_value='boot'), \
             patch.object(m, 'read_state', return_value={}), patch.object(m, 'publish') as publish, self.assertRaises(ValueError):
            m.operate('set', '75')
        self.assertEqual(publish.call_args.args[0]['status'], 'error')

    def test_restore_keeps_the_original_captured_limit(self):
        original = {'boot':'boot','identity':'test','backend':'ryzenadj','baseline':95,'ceiling':95,'factory':100}
        state, backend, publish = self.operate('reset', existing=original, readings=(75, 95))
        backend.write.assert_called_once_with(95)
        self.assertEqual(state['current'], 95)

    def test_unknown_amd_model_without_factory_proof_is_disabled(self):
        with tempfile.TemporaryDirectory() as name, patch.object(m, 'SYS', Path(name)), patch.object(m, 'PROC', Path(name)), \
             patch.object(m, 'cpu_identity', return_value=('AuthenticAMD','AMD Ryzen Unknown')), self.assertRaises(ValueError):
            m.Backend()

    def test_intel_uses_only_the_named_kernel_offset_attribute(self):
        with tempfile.TemporaryDirectory() as name, patch.object(m, 'SYS', Path(name)), patch.object(m, 'PROC', Path(name)), \
             patch.object(m, 'cpu_identity', return_value=('GenuineIntel','Example CPU')):
            root = Path(name)
            hw = root/'class/hwmon/hwmon0'; hw.mkdir(parents=True)
            (hw/'name').write_text('coretemp'); (hw/'temp1_crit').write_text('100000')
            device = root/'bus/pci/devices/test'; device.mkdir(parents=True)
            (device/'vendor').write_text('0x8086')
            (device/'driver').symlink_to(root/'processor_thermal_device_pci')
            path = device/'tcc_offset_degree_celsius'; path.write_text('5')
            backend = m.Backend()
            self.assertEqual(backend.current(), 95)
            backend.write(75)
            self.assertEqual(path.read_text().strip(), '25')
            with self.assertRaises(ValueError): backend.write(30)

    def test_unprivileged_and_unexpected_arguments_are_rejected(self):
        with patch.object(m.os, 'geteuid', return_value=1000), self.assertRaises(ValueError):
            m.main(['set','75'])
        with patch.object(m.os, 'geteuid', return_value=0):
            for arguments in ([], ['--root','/tmp'], ['set','75','extra'], ['reset','95']):
                with self.subTest(arguments=arguments), self.assertRaises(ValueError): m.main(arguments)

    def test_virtual_machine_guard_runs_before_backend_discovery(self):
        with tempfile.TemporaryDirectory() as name, patch.object(m, 'PROC', Path(name)), \
             patch.object(m, 'cpu_identity') as identity:
            (Path(name) / 'cpuinfo').write_text('flags : fpu sse hypervisor avx\n')
            with self.assertRaisesRegex(ValueError, 'virtual machines'):
                m.Backend()
            identity.assert_not_called()


if __name__ == '__main__':
    unittest.main()
