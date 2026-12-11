"""Consent, package boundaries and later extras; never install packages or call sudo."""
import contextlib
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
SPEC=importlib.util.spec_from_file_location('setup_wizard',ROOT/'tools/setup.py')
m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)


def row(name='git',package='git',ok=True,version=None,minimum=None,required=True):
    return dict(name=name,package=package,ok=ok,version=version,minimum=minimum,required=required)


class SetupTests(unittest.TestCase):
    def run_setup(self,args,rows=None,answers=(),executables=True,vendor='amd',power=True,current=True,ready=True):
        calls=[]
        with contextlib.ExitStack() as stack:
            output=stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(patch.object(m.os,'geteuid',return_value=1000))
            stack.enter_context(patch.object(m.sys.stdin,'isatty',return_value=bool(answers)))
            stack.enter_context(patch.object(m.sys.stdout,'isatty',return_value=bool(answers)))
            stack.enter_context(patch.object(m,'validate_location'))
            stack.enter_context(patch.object(m.dependencies,'inspect',side_effect=rows or [[row()],[row()]]))
            stack.enter_context(patch.object(m.dependencies,'command_path',return_value='/usr/bin/tool' if executables else None))
            stack.enter_context(patch.object(m,'thermal_vendor',return_value=vendor))
            stack.enter_context(patch.object(m,'package_installed',return_value=True))
            stack.enter_context(patch.object(m,'power_supported',return_value=power))
            stack.enter_context(patch.object(m,'helper_current',return_value=current))
            stack.enter_context(patch.object(m,'thermal_ready',return_value=ready))
            stack.enter_context(patch.object(m,'command',side_effect=lambda args:calls.append([str(x) for x in args])))
            stack.enter_context(patch('builtins.input',side_effect=answers))
            code=m.main(['--language','en',*args])
            return code,calls,output.getvalue()

    def test_missing_packages_are_deduplicated_and_driver_packages_are_not_installed(self):
        packages,blocked=m.package_plan([row(ok=False),row(ok=False),row('nvidia-smi','nvidia-utils',False,required=False),row('HTTPS certificates','ca-certificates',False,required=False)])
        self.assertEqual(packages,['ca-certificates','git']);self.assertEqual(blocked,[])

    def test_old_system_requires_native_os_update_not_a_partial_upgrade(self):
        packages,blocked=m.package_plan([row('quickshell','quickshell',False,(0,2,0),(0,3,0))])
        self.assertEqual(packages,[]);self.assertEqual(blocked,['quickshell'])
        code,calls,_=self.run_setup(['--yes'],rows=[[row('omarchy','omarchy',False,(4,5,0),(4,6,0))]])
        self.assertEqual(code,1);self.assertEqual(calls,[])

    def test_missing_omarchy_commands_cannot_trigger_os_reinstallation(self):
        packages,blocked=m.package_plan([row('omarchy-shell','omarchy',False)])
        self.assertEqual(packages,[]);self.assertEqual(blocked,['omarchy-shell'])

    def test_noninteractive_setup_never_assumes_consent(self):
        code,calls,_=self.run_setup([])
        self.assertEqual(code,2);self.assertEqual(calls,[])

    def test_declining_final_plan_leaves_packages_and_widget_untouched(self):
        code,calls,_=self.run_setup(['--features','btop'],rows=[[row(ok=False)]],answers=['n'])
        self.assertEqual(code,130);self.assertEqual(calls,[])

    def test_dry_run_never_executes_planned_changes_or_asks_for_consent(self):
        code,calls,output=self.run_setup(['--dry-run','--features','smart,power,thermal,btop,notifications'],rows=[[row(ok=False)]],executables=False)
        self.assertEqual(code,0);self.assertEqual(calls,[])
        self.assertIn('smartmontools',output);self.assertIn('ryzenadj',output)

    def test_yes_approves_only_required_packages_and_widget_not_unnamed_extras(self):
        code,calls,_=self.run_setup(['--yes'],rows=[[row(ok=False)],[row()]])
        self.assertEqual(code,0)
        self.assertEqual(calls[0],['omarchy','pkg','add','git'])
        self.assertEqual(len(calls),2);self.assertTrue(calls[1][1].endswith('tools/install-core.sh'))
        self.assertFalse(any('sudo' in call for call in calls))

    def test_required_dependency_still_missing_prevents_widget_file_changes(self):
        code,calls,_=self.run_setup(['--yes'],rows=[[row(ok=False)],[row(ok=False)]])
        self.assertEqual(code,1);self.assertEqual(calls,[['omarchy','pkg','add','git']])

    def test_extras_only_does_not_replace_widget_or_restart_shell(self):
        code,calls,_=self.run_setup(['--extras','--yes','--features','smart,power,thermal,btop'])
        self.assertEqual(code,0);self.assertEqual(calls,[])

    def test_notifications_are_enabled_only_when_explicitly_selected(self):
        code,calls,_=self.run_setup(['--extras','--yes','--features','notifications'])
        self.assertEqual(code,0)
        self.assertEqual(calls,[['omarchy','bar','set','xhosting.system-monitor','alerts','true']])

    def test_unsupported_thermal_hardware_never_installs_aur_or_root_helper(self):
        code,calls,output=self.run_setup(['--extras','--yes','--features','thermal'],vendor='')
        self.assertEqual(code,1);self.assertEqual(calls,[]);self.assertIn('skipped',output)

    def test_smu_is_not_installed_by_yes_without_separate_choice(self):
        with patch.object(m,'install_smu') as install:
            code,calls,_=self.run_setup(['--extras','--yes','--features','thermal'],ready=False)
        self.assertEqual(code,1);install.assert_not_called();self.assertEqual(calls,[['sudo','--','/usr/local/bin/omarchy-system-monitor-thermal','status']])

    def test_smu_requires_explicit_module_choice_and_supported_amd(self):
        with patch.object(m,'install_smu',return_value=True) as install:
            code,calls,_=self.run_setup(['--extras','--yes','--features','thermal','--with-smu'],ready=False)
        self.assertEqual(code,0);install.assert_called_once();self.assertEqual(calls,[['sudo','--','/usr/local/bin/omarchy-system-monitor-thermal','status']])
        with patch.object(m,'install_smu') as install:
            code,calls,_=self.run_setup(['--extras','--yes','--features','thermal','--with-smu'],ready=False,vendor='intel')
        self.assertEqual(code,1);install.assert_not_called()

    def test_feature_input_cannot_become_a_command_or_package(self):
        for value in ('none,thermal','thermal;id','--help','nvidia-utils','smart,,power'):
            with self.subTest(value=value),self.assertRaises(ValueError):m.selected_features(value)
        with patch.object(m,'command') as command,self.assertRaises(ValueError):m.install_packages(['--noconfirm'])
        command.assert_not_called()
        with patch.object(m,'command') as command,self.assertRaises(ValueError):m.install_packages(['nvidia-utils'])
        command.assert_not_called()

    def test_missing_helpers_require_explicit_sudo_for_named_script(self):
        code,calls,_=self.run_setup(['--extras','--yes','--features','smart'],current=False)
        self.assertEqual(code,0);self.assertEqual(calls,[['sudo','--','/usr/bin/bash',str(ROOT/'install-smart.sh')]])

    def test_matching_kernel_headers_are_bound_to_running_kernel(self):
        with patch.object(m.os,'uname',return_value=type('Kernel',(),{'release':'test-kernel'})()),patch.object(Path,'read_text',return_value='linux-omarchy\n'):
            self.assertEqual(m.matching_headers(),'linux-omarchy-headers')
        with patch.object(m.os,'uname',return_value=type('Kernel',(),{'release':'test-kernel'})()),patch.object(Path,'read_text',return_value='--noconfirm'):
            self.assertIsNone(m.matching_headers())

    def test_both_languages_cover_every_wizard_message(self):
        for key,values in m.MESSAGES.items():
            with self.subTest(key=key):self.assertEqual(len(values),2);self.assertTrue(all(isinstance(v,str) and v for v in values))

    def test_smu_is_not_built_or_loaded_with_mismatched_running_headers(self):
        with patch.object(m,'matching_headers',return_value='linux-headers'),patch.object(m,'headers_ready',return_value=False),patch.object(m,'aur_support',return_value=[]), \
             patch.object(m,'command') as command,patch.object(m,'install_packages') as aur,contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(m.install_smu('en'))
        self.assertEqual(command.call_args.args[0],['omarchy','pkg','add','dkms','linux-headers'])
        aur.assert_not_called()

    def test_aur_build_support_is_explicitly_planned_when_missing(self):
        with patch.object(m,'package_installed',return_value=False):
            self.assertEqual(m.aur_support(),['base-devel','yay'])
        with patch.object(m,'package_installed',return_value=True):
            self.assertEqual(m.aur_support(),[])

    def test_intel_selection_needs_factory_proof_and_one_known_interface(self):
        with tempfile.TemporaryDirectory() as name,patch.object(m,'SYS',Path(name)/'sys'),patch.object(m,'PROC',Path(name)/'proc'):
            m.PROC.mkdir();(m.PROC/'cpuinfo').write_text('vendor_id : GenuineIntel\n')
            devices=m.SYS/'bus/pci/devices';device=devices/'test';device.mkdir(parents=True)
            (device/'vendor').write_text('0x8086');(device/'tcc_offset_degree_celsius').write_text('5')
            (device/'driver').symlink_to(m.SYS/'processor_thermal_device_pci')
            self.assertEqual(m.thermal_vendor(),'')
            hw=m.SYS/'class/hwmon/hwmon0';hw.mkdir(parents=True)
            (hw/'name').write_text('coretemp');(hw/'temp1_crit').write_text('105000')
            self.assertEqual(m.thermal_vendor(),'intel')
            (hw/'temp1_crit').write_text('125000');self.assertEqual(m.thermal_vendor(),'')
            (hw/'temp1_crit').write_text('105000')
            (m.PROC/'cpuinfo').write_text('vendor_id : GenuineIntel\nflags : hypervisor sse\n')
            self.assertEqual(m.thermal_vendor(),'')

    def test_unknown_amd_without_verified_ceiling_is_not_offered(self):
        with tempfile.TemporaryDirectory() as name,patch.object(m,'SYS',Path(name)),patch.object(m,'PROC',Path(name)):
            (Path(name)/'cpuinfo').write_text('vendor_id : AuthenticAMD\nmodel name : AMD Ryzen Unknown\n')
            self.assertEqual(m.thermal_vendor(),'')
            (Path(name)/'cpuinfo').write_text('vendor_id : AuthenticAMD\nmodel name : AMD Ryzen 7 7840HS w/ Radeon 780M Graphics\n')
            self.assertEqual(m.thermal_vendor(),'amd')

    def test_power_extra_requires_a_domain_the_reader_understands(self):
        with tempfile.TemporaryDirectory() as name,patch.object(m,'SYS',Path(name)):
            zone=m.SYS/'class/powercap/other';zone.mkdir(parents=True)
            (zone/'energy_uj').write_text('100');(zone/'name').write_text('package-0')
            self.assertFalse(m.power_supported())
            zone=zone.with_name('intel-rapl:0');zone.mkdir()
            (zone/'energy_uj').write_text('100');(zone/'name').write_text('package-0')
            self.assertTrue(m.power_supported())


if __name__=='__main__':unittest.main()
