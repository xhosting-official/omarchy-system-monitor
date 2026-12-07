"""Exercise update/restart decisions without changing the real desktop."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class UpdateTests(unittest.TestCase):
    def run_update(self, mode, *args, remote='https://github.com/xhosting-official/omarchy-system-monitor.git'):
        with tempfile.TemporaryDirectory() as temporary:
            base=Path(temporary)
            plugin=base/'config/omarchy/plugins/xhosting.system-monitor'
            plugin.mkdir(parents=True)
            def git(*args):
                subprocess.run(['git','-C',str(plugin),*args],check=True,capture_output=True)
            git('init','-b','main')
            git('config','user.name','Update Test')
            git('config','user.email','test@users.noreply.github.com')
            git('commit','--allow-empty','-m','Initial test state')
            git('remote','add','origin',remote)
            binary=base/'bin';binary.mkdir()
            script=base/'update.sh';script.write_text((ROOT/'update.sh').read_text())
            preflight=base/'check-dependencies.sh'
            preflight.write_text('#!/bin/bash\n[[ $OSM_TEST_MODE != preflight-failed ]]\n')
            preflight.chmod(0o755)
            command=binary/'omarchy'
            command.write_text('''#!/usr/bin/env bash
set -eu
if [[ $1 == plugin && $2 == update ]]; then
  case "$OSM_TEST_MODE" in
    changed) git -C "$XDG_CONFIG_HOME/omarchy/plugins/xhosting.system-monitor" commit --quiet --allow-empty -m Updated ;;
    failed) exit 7 ;;
  esac
elif [[ $1 == restart && $2 == shell ]]; then
  touch "$OSM_TEST_MARKER"
else
  exit 99
fi
''')
            command.chmod(0o755)
            env=os.environ.copy()
            env.update({'PATH':str(binary)+os.pathsep+env['PATH'],'XDG_CONFIG_HOME':str(base/'config'),
                        'OSM_TEST_MODE':mode,'OSM_TEST_MARKER':str(base/'restarted')})
            result=subprocess.run(['bash',str(script),*args],env=env,capture_output=True,text=True)
            return result.returncode,(base/'restarted').exists()

    def test_changed_commit_restarts_shell(self):
        self.assertEqual(self.run_update('changed','--yes'),(0,True))

    def test_unchanged_commit_preserves_shell(self):
        self.assertEqual(self.run_update('unchanged','--yes'),(0,False))

    def test_explicit_reload_recovers_already_updated_files(self):
        self.assertEqual(self.run_update('unchanged','--reload'),(0,True))

    def test_failed_update_does_not_restart_shell(self):
        self.assertEqual(self.run_update('failed','--yes'),(7,False))

    def test_failed_dependencies_prevent_update_and_restart(self):
        self.assertEqual(self.run_update('preflight-failed','--yes'),(1,False))

    def test_unexpected_origin_is_rejected(self):
        code,restarted=self.run_update('changed',remote='https://example.invalid/another-repository.git')
        self.assertNotEqual(code,0)
        self.assertFalse(restarted)


if __name__=='__main__': unittest.main()
