import json
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'plugin'))
import platform_state as m


class PlatformTests(unittest.TestCase):
    def test_only_reported_counter_increases_mark_recent_thermal_events(self):
        with tempfile.TemporaryDirectory() as name, patch.object(m,'SYS',Path(name)), \
             patch.object(m,'thermal_state',return_value={}), patch.object(m.subprocess,'run',return_value=SimpleNamespace(stdout='performance\n',returncode=0)):
            path = Path(name)/'devices/system/cpu/cpu0/thermal_throttle'
            path.mkdir(parents=True); counter = path/'core_throttle_count'; counter.write_text('5')
            reader = m.PlatformState()
            self.assertFalse(reader.sample(100)['recent_thermal_events'])
            counter.write_text('6')
            self.assertTrue(reader.sample(102)['recent_thermal_events'])
            self.assertFalse(reader.sample(113)['recent_thermal_events'])
            counter.write_text('0')
            self.assertFalse(reader.sample(115)['recent_thermal_events'])

    def test_missing_counters_do_not_claim_no_throttling(self):
        with tempfile.TemporaryDirectory() as name, patch.object(m,'SYS',Path(name)), \
             patch.object(m,'thermal_state',return_value={}), patch.object(m.subprocess,'run',return_value=SimpleNamespace(stdout='unexpected\n',returncode=0)):
            state=m.PlatformState().sample(100)
            self.assertIsNone(state['recent_thermal_events'])
            self.assertEqual(state['profile'],'')

    def test_cache_must_be_owned_by_root_and_not_user_writable(self):
        with tempfile.TemporaryDirectory() as name, patch.object(m,'RUN',Path(name)):
            path=Path(name)/'thermal.json';path.write_text('{}')
            for mode, uid in [(stat.S_IFREG | 0o666,0),(stat.S_IFREG | 0o644,1000),(stat.S_IFLNK | 0o777,0)]:
                with patch.object(Path,'lstat',return_value=SimpleNamespace(st_mode=mode,st_uid=uid,st_size=2)):
                    self.assertEqual(m.thermal_state()['status'],'unavailable')

    def test_cache_boot_identity_and_bounds_are_checked(self):
        with tempfile.TemporaryDirectory() as name, patch.object(m,'RUN',Path(name)), patch.object(m.time,'time',return_value=1000):
            path=Path(name)/'thermal.json'
            valid={'status':'ready','boot':'boot','current':75,'ceiling':95,'factory':100,'confirmed_at':999,'backend':'ryzenadj','persistence_supported':True}
            info=SimpleNamespace(st_mode=stat.S_IFREG | 0o644,st_uid=0,st_size=512)
            original=m.read
            with patch.object(Path,'lstat',return_value=info), patch.object(m,'read',side_effect=lambda p:'boot' if p.name=='boot_id' else original(p)):
                path.write_text(json.dumps(valid));self.assertEqual(m.thermal_state()['status'],'ready')
                for change in ({'boot':'other'},{'current':110},{'ceiling':130},{'confirmed_at':2000},{'current':True}):
                    path.write_text(json.dumps(dict(valid,**change)))
                    self.assertEqual(m.thermal_state()['status'],'unavailable')
                    self.assertTrue(m.thermal_state()['persistence_supported'])


class CapabilityTests(unittest.TestCase):
    def test_commands_and_privileged_reader_are_required_for_extras(self):
        with tempfile.TemporaryDirectory() as name,patch.object(m,'PROC',Path(name)), \
             patch.object(m,'helper_installed',return_value=True),patch.object(m,'trusted_reader',return_value=True), \
             patch.object(m,'executable',side_effect=lambda name:name=='pkexec'):
            (Path(name)/'cpuinfo').write_text('vendor_id : AuthenticAMD\n')
            value=m.capabilities()
            self.assertFalse(value['btop']);self.assertFalse(value['notifications']);self.assertFalse(value['smart']);self.assertFalse(value['thermal'])
            self.assertEqual(value['thermal_missing'],['ryzenadj'])
        with patch.object(m,'helper_installed',return_value=False),patch.object(m,'trusted_reader',return_value=False),patch.object(m,'executable',return_value=True):
            value=m.capabilities()
            self.assertFalse(value['smart']);self.assertFalse(value['thermal'])
            self.assertTrue(value['btop']);self.assertTrue(value['notifications'])

    def test_unsafe_reader_file_does_not_enable_smart_controls(self):
        for mode,uid in [(stat.S_IFREG|0o666,0),(stat.S_IFREG|0o644,1000),(stat.S_IFLNK|0o777,0)]:
            with patch.object(Path,'lstat',return_value=SimpleNamespace(st_mode=mode,st_uid=uid)):
                self.assertFalse(m.trusted_reader('smart'))

    def test_capabilities_are_refreshed_after_late_installation(self):
        with tempfile.TemporaryDirectory() as name,patch.object(m,'SYS',Path(name)), \
             patch.object(m,'capabilities',side_effect=[{'notifications':False},{'notifications':True}]) as detect, \
             patch.object(m,'thermal_state',return_value={}),patch.object(m,'helper_installed',return_value=False), \
             patch.object(m.subprocess,'run',return_value=SimpleNamespace(stdout='',returncode=1)):
            reader=m.PlatformState()
            self.assertFalse(reader.sample(100)['capabilities']['notifications'])
            self.assertFalse(reader.sample(105)['capabilities']['notifications'])
            self.assertTrue(reader.sample(110)['capabilities']['notifications'])
            self.assertEqual(detect.call_count,2)

    def test_old_smartctl_does_not_enable_smart_controls(self):
        with patch.object(m,'executable',return_value=True):
            for version,expected in [('6.6',False),('7.0',True),('7.5',True),('unknown',False)]:
                with patch.object(m.subprocess,'run',return_value=SimpleNamespace(stdout='smartctl '+version,returncode=0)):
                    self.assertEqual(m.smart_available(),expected)
