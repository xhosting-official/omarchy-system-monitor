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
             patch.object(m, 'read_state', return_value=state), patch.object(m, 'read_saved', return_value=None), \
             patch.object(m, 'save_target', side_effect=lambda backend,target,ceiling:{'target':target}), \
             patch.object(m, 'clear_saved'), patch.object(m, 'publish') as publish:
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
             patch.object(m, 'read_state', return_value={}), patch.object(m, 'read_saved',return_value=None), patch.object(m, 'publish'), self.assertRaises(ValueError):
            m.operate('set', '100')
        backend.write.assert_not_called()

    def test_failed_readback_cannot_publish_success(self):
        backend = Mock(); backend.name = 'ryzenadj'; backend.identity = 'test'; backend.factory = 100
        backend.current.side_effect = [95, 90]
        with patch.object(m, 'Backend', return_value=backend), patch.object(m, 'read', return_value='boot'), \
             patch.object(m, 'read_state', return_value={}), patch.object(m, 'read_saved',return_value=None), patch.object(m, 'publish') as publish, self.assertRaises(ValueError):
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


class PersistenceTests(unittest.TestCase):
    def backend(self, readings=(100,75), factory=100):
        value=Mock();value.name='ryzenadj';value.identity='test';value.factory=factory
        value.current.side_effect=readings
        return value

    def policy(self, target=75):
        return {'version':1,'identity':'test','backend':'ryzenadj','target':target,'ceiling':100}

    def test_policy_rejects_changed_hardware_and_invalid_bounds(self):
        backend=self.backend()
        self.assertEqual(m.validate_saved(self.policy(),backend)['target'],75)
        for change in ({'identity':'other'},{'backend':'other'},{'target':True},{'target':76},
                       {'target':130},{'ceiling':200},{'version':True},{'version':2}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                m.validate_saved(dict(self.policy(),**change),backend)

    def test_cold_boot_rechecks_limits_and_applies_saved_target(self):
        backend=self.backend()
        old={'boot':'old-boot','identity':'test','backend':'ryzenadj','baseline':100,'ceiling':100}
        with patch.object(m,'Backend',return_value=backend),patch.object(m,'read',return_value='new-boot'), \
             patch.object(m,'read_state',return_value=old),patch.object(m,'read_saved',return_value=self.policy()), \
             patch.object(m,'publish'),patch.object(m,'save_target') as save:
            result=m.operate('init')
        backend.write.assert_called_once_with(75)
        self.assertEqual(result['boot'],'new-boot')
        self.assertEqual(result['baseline'],100)
        self.assertEqual(result['saved_target'],75)
        save.assert_not_called()

    def test_lower_current_firmware_ceiling_wins_over_saved_target(self):
        backend=self.backend((90,90))
        with patch.object(m,'Backend',return_value=backend),patch.object(m,'read',return_value='boot'), \
             patch.object(m,'read_state',return_value={}),patch.object(m,'read_saved',return_value=self.policy(95)),patch.object(m,'publish'):
            result=m.operate('init')
        backend.write.assert_called_once_with(90)
        self.assertEqual(result['saved_target'],95)
        self.assertEqual(result['current'],90)

    def test_new_factory_ceiling_is_respected(self):
        backend=self.backend((80,75),factory=85)
        with patch.object(m,'Backend',return_value=backend),patch.object(m,'read',return_value='boot'), \
             patch.object(m,'read_state',return_value={}),patch.object(m,'read_saved',return_value=self.policy()),patch.object(m,'publish'):
            result=m.operate('init')
        self.assertEqual(result['ceiling'],80)
        backend.write.assert_called_once_with(75)

    def test_bad_saved_policy_does_not_write_at_boot(self):
        backend=self.backend((100,))
        with patch.object(m,'Backend',return_value=backend),patch.object(m,'read',return_value='boot'), \
             patch.object(m,'read_state',return_value={}),patch.object(m,'read_saved',side_effect=ValueError('bad policy')),patch.object(m,'publish'):
            result=m.operate('init')
        backend.write.assert_not_called()
        self.assertTrue(result['persistence_error'])

    def test_failed_readback_never_saves_target(self):
        backend=self.backend((100,90))
        with patch.object(m,'Backend',return_value=backend),patch.object(m,'read',return_value='boot'), \
             patch.object(m,'read_state',return_value={}),patch.object(m,'read_saved',return_value=None), \
             patch.object(m,'publish'),patch.object(m,'save_target') as save,self.assertRaises(ValueError):
            m.operate('set','75')
        save.assert_not_called()

    def test_successful_set_is_saved_only_after_readback(self):
        backend=self.backend()
        def save(device,target,ceiling):
            self.assertEqual(backend.current.call_count,2)
            self.assertEqual((target,ceiling),(75,100))
            return self.policy()
        with patch.object(m,'Backend',return_value=backend),patch.object(m,'read',return_value='boot'), \
             patch.object(m,'read_state',return_value={}),patch.object(m,'read_saved',return_value=None), \
             patch.object(m,'publish'),patch.object(m,'save_target',side_effect=save):
            result=m.operate('set','75')
        self.assertEqual(result['saved_target'],75)

    def test_reset_clears_automatic_startup_policy_after_confirmation(self):
        backend=self.backend((75,100))
        old={'boot':'boot','identity':'test','backend':'ryzenadj','baseline':100,'ceiling':100}
        with patch.object(m,'Backend',return_value=backend),patch.object(m,'read',return_value='boot'), \
             patch.object(m,'read_state',return_value=old),patch.object(m,'read_saved',return_value=self.policy()), \
             patch.object(m,'publish'),patch.object(m,'clear_saved') as clear:
            result=m.operate('reset')
        clear.assert_called_once()
        self.assertIsNone(result['saved_target'])

    def test_saved_file_is_private_atomic_and_can_be_cleared(self):
        with tempfile.TemporaryDirectory() as name,patch.object(m,'CONFIG',Path(name)),patch.object(m,'trusted_directory'):
            backend=self.backend()
            m.save_target(backend,75,100)
            path=Path(name)/'thermal.json'
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            import json
            self.assertEqual(json.loads(path.read_text())['target'],75)
            self.assertEqual(len(list(Path(name).iterdir())),1)
            m.clear_saved()
            self.assertFalse(path.exists())


if __name__ == '__main__':
    unittest.main()
