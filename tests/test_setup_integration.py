"""Run the actual shell/Python setup with temporary, recorded Omarchy boundaries."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class SetupIntegrationTests(unittest.TestCase):
    def run_setup(self, extras=False, package_failure=False, approve=True, executable_scripts=True):
        with tempfile.TemporaryDirectory() as name:
            base=Path(name);source=base/'source';binary=base/'bin';home=base/'home'
            (source/'tools').mkdir(parents=True);(source/'plugin/i18n').mkdir(parents=True);binary.mkdir();home.mkdir()
            for path in ('install.sh','tools/setup.py','tools/install-core.sh','plugin/platform_state.py'):
                shutil.copyfile(ROOT/path,source/path)
            (source/'manifest.json').write_text('{"id":"xhosting.system-monitor"}')
            for name in ('example.qml','example.js','example.py','example.json'):(source/'plugin'/name).write_text('{}')
            (source/'plugin/i18n/en.json').write_text('{}')
            (source/'check-dependencies.sh').write_text('#!/bin/bash\nexit 0\n');(source/'check-dependencies.sh').chmod(0o755 if executable_scripts else 0o644)
            (source/'tools/dependencies.py').write_text('''import os
from pathlib import Path
def inspect(component):
 ok=Path(os.environ['SETUP_READY']).exists() or os.environ['SETUP_EXTRAS']=='1'
 return [dict(name='git',package='git',ok=ok,required=True,version=None,minimum=None)]
def command_path(name):
 return '/test/tool' if name!='btop' or Path(os.environ['SETUP_READY']).exists() else None
''')
            omarchy=binary/'omarchy';omarchy.write_text('''#!/bin/bash
printf '%s\\n' "$*" >> "$SETUP_LOG"
if [[ $1 == pkg && $2 == add ]]; then
 [[ $SETUP_PACKAGE_FAILURE != 1 ]] || exit 7
 touch "$SETUP_READY"
fi
''');omarchy.chmod(0o755)
            for name in ('omarchy-shell','jq'):
                script=binary/name
                script.write_text('#!/bin/bash\nexit 0\n');script.chmod(0o755)
            config=home/'.config/omarchy';installed=config/'plugins/xhosting.system-monitor'
            if extras:
                installed.mkdir(parents=True)
                (installed/'manifest.json').write_text('{"id":"xhosting.system-monitor"}')
                (installed/'sentinel').write_text('existing widget')
                (config/'shell.json').write_text('{"existing":"preference"}')
            env=dict(os.environ,PATH=str(binary)+os.pathsep+os.environ['PATH'],HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),XDG_STATE_HOME=str(home/'.local/state'),LC_ALL='C',SETUP_LOG=str(base/'log'),SETUP_READY=str(base/'ready'),SETUP_EXTRAS='1' if extras else '0',SETUP_PACKAGE_FAILURE='1' if package_failure else '0')
            args=['/bin/bash',str(source/'install.sh'),'--language','en']
            args+=['--extras','--features','btop'] if extras else ['--local','--features','none']
            if approve:args+=['--yes']
            result=subprocess.run(args,env=env,capture_output=True,text=True,timeout=15)
            log=(base/'log').read_text().splitlines() if (base/'log').exists() else []
            files=sorted(str(p.relative_to(installed)) for p in installed.rglob('*') if p.is_file()) if installed.exists() else []
            preferences=(config/'shell.json').read_text() if (config/'shell.json').exists() else ''
            result.backup_modes=[p.stat().st_mode & 0o777 for p in (home/'.local/state/omarchy-system-monitor/backups').glob('*') if p.is_dir()]
            return result,log,files,preferences

    def test_missing_package_is_added_before_actual_local_widget_copy(self):
        result,log,files,_=self.run_setup()
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual(log[0],'pkg add git')
        self.assertIn('plugin/example.qml',files);self.assertIn('plugin/i18n/en.json',files)
        self.assertIn('restart shell',log)
        self.assertTrue(result.backup_modes);self.assertEqual(set(result.backup_modes),{0o700})

    def test_failed_required_package_prevents_any_widget_installation(self):
        result,log,files,_=self.run_setup(package_failure=True)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(log,['pkg add git']);self.assertEqual(files,[])

    def test_no_terminal_without_explicit_approval_changes_nothing(self):
        result,log,files,_=self.run_setup(approve=False)
        self.assertNotEqual(result.returncode,0);self.assertEqual(log,[]);self.assertEqual(files,[])

    def test_late_extra_uses_same_entrypoint_and_preserves_existing_widget(self):
        result,log,files,preferences=self.run_setup(extras=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual(log,['pkg add btop'])
        self.assertEqual(files,['manifest.json','sentinel'])
        self.assertEqual(json.loads(preferences),{'existing':'preference'})

    def test_zip_extraction_without_execute_bits_still_installs(self):
        result,log,files,_=self.run_setup(executable_scripts=False)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertIn('plugin/example.qml',files)
        self.assertEqual(log[0],'pkg add git')


class BootstrapTests(unittest.TestCase):
    def run_without_python(self,*args):
        with tempfile.TemporaryDirectory() as name:
            base=Path(name);binary=base/'bin';binary.mkdir()
            (binary/'dirname').symlink_to(shutil.which('dirname'))
            package=binary/'omarchy';package.write_text('#!/bin/bash\nprintf installed > "$BOOTSTRAP_MARKER"\n');package.chmod(0o755)
            env=dict(os.environ,PATH=str(binary),HOME=str(base),XDG_CONFIG_HOME=str(base/'config'),LC_ALL='C',BOOTSTRAP_MARKER=str(base/'marker'))
            result=subprocess.run(['/bin/bash',str(ROOT/'install.sh'),'--language','en',*args],env=env,capture_output=True,text=True,timeout=10)
            return result,(base/'marker').exists()

    def test_help_without_python_does_not_install_anything(self):
        result,installed=self.run_without_python('--help')
        self.assertEqual(result.returncode,0);self.assertFalse(installed)

    def test_python_bootstrap_never_assumes_approval_without_terminal(self):
        result,installed=self.run_without_python()
        self.assertNotEqual(result.returncode,0);self.assertFalse(installed)


if __name__=='__main__':unittest.main()
