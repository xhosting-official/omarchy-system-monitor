import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC=importlib.util.spec_from_file_location('dependencies',Path(__file__).parents[1]/'tools/dependencies.py')
m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)


class DependencyTests(unittest.TestCase):
    def test_failed_preflight_makes_no_installation_changes(self):
        root=Path(__file__).parents[1]
        with tempfile.TemporaryDirectory() as temporary:
            base=Path(temporary)
            (base/'tools').mkdir()
            script=base/'tools/install-core.sh';script.write_text((root/'tools/install-core.sh').read_text())
            checker=base/'check-dependencies.sh';checker.write_text('#!/bin/bash\nexit 1\n');checker.chmod(0o755)
            env=os.environ.copy();env.update({'XDG_CONFIG_HOME':str(base/'config'),'XDG_STATE_HOME':str(base/'state')})
            result=subprocess.run(['bash',str(script),'--local'],env=env,capture_output=True)
            self.assertNotEqual(result.returncode,0)
            self.assertFalse((base/'config').exists());self.assertFalse((base/'state').exists())

    def check(self,missing=(),old=None,component='core',require_smartctl=False,qt=((6,12,1),(6,12,1))):
        versions={name:'.'.join(map(str,value)) for name,value in m.MINIMUMS.items()}
        versions.update(old or {})
        with patch.object(m,'command_path',side_effect=lambda name:None if name in missing else '/test/'+name), \
             patch.object(m,'output',side_effect=lambda args:versions.get(Path(args[0]).name,'')), \
             patch.object(m,'qt_versions',return_value=qt):
            return m.inspect(component,require_smartctl)

    def test_missing_required_commands_block_installation(self):
        rows=self.check(missing=['git','lsblk'])
        failed={r['name'] for r in rows if r['required'] and not r['ok']}
        self.assertEqual(failed,{'git','lsblk'})

    def test_optional_tools_do_not_block_installation(self):
        rows=self.check(missing=['smartctl','btop','nvidia-smi'])
        self.assertTrue(all(r['ok'] or not r['required'] for r in rows))

    def test_older_versions_are_reported(self):
        rows=self.check(old={'omarchy':'4.5.0','lsblk':'2.36.0','quickshell':'0.2.0'})
        self.assertEqual({r['name'] for r in rows if r['required'] and not r['ok']},{'omarchy','lsblk','quickshell'})

    def test_missing_or_old_qml_library_is_required(self):
        for qt in [((6,12,1),None),((6,12,1),(6,7,0))]:
            row=next(r for r in self.check(qt=qt) if r['name']=='Qt')
            self.assertFalse(row['ok']);self.assertTrue(row['required'])

    def test_smart_installer_can_bootstrap_then_verify_its_tool(self):
        for required in [False,True]:
            rows=self.check(missing=['smartctl'],component='smart',require_smartctl=required)
            row=next(r for r in rows if r['name']=='smartctl')
            self.assertEqual(row['required'],required);self.assertFalse(row['ok'])

    def test_power_reader_does_not_require_gpu_or_desktop_tools(self):
        rows=self.check(component='power')
        self.assertNotIn('quickshell',{r['name'] for r in rows})
        self.assertIn('systemctl',{r['name'] for r in rows})

    def test_package_hints_distinguish_aur_and_do_not_replace_gpu_drivers(self):
        value={'name':'ryzenadj','package':'ryzenadj','version':None,'minimum':None}
        self.assertEqual(m.install_hint(value),'omarchy pkg aur add ryzenadj')
        self.assertEqual(m.install_hint(dict(value,name='nvidia-smi',package='nvidia-utils')),'')

    def test_version_parsing(self):
        self.assertEqual(m.parse_version('lsblk from util-linux 2.42.4'),(2,42,4))
        self.assertEqual(m.parse_version('4.6.0-1'),(4,6,0))
        self.assertIsNone(m.parse_version('not installed'))
