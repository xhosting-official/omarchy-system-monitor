#!/usr/bin/env python3
"""Explicit, local administrator test; temporarily lowers and restores the target."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

HELPER = '/usr/local/bin/omarchy-system-monitor-thermal'
POLICY = Path('/etc/omarchy-system-monitor/thermal.json')
RUNTIME = Path('/run/omarchy-system-monitor/thermal.json')


def restore_policy(content):
    if content is None:
        POLICY.unlink(missing_ok=True)
    else:
        fd, temporary = tempfile.mkstemp(prefix='.thermal-test-', dir=POLICY.parent)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(content);stream.flush();os.fsync(stream.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, POLICY)


def command(*args):
    result = subprocess.run([HELPER, *args], capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise RuntimeError('The hardware operation was not confirmed')
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exercise', action='store_true', help='temporarily select a lower target, then restore the previous active target')
    parser.add_argument('--startup', action='store_true', help='also reconstruct runtime state and exercise the real startup unit; requires --exercise')
    args = parser.parse_args()
    if args.startup and not args.exercise:
        parser.error('--startup requires --exercise')
    if os.geteuid() != 0:
        raise SystemExit('Run explicitly as administrator; no hardware changes occur without --exercise.')
    report = {'timestamp': time.time(), 'supported': False, 'exercise': args.exercise}
    try:
        initial = command('status')
        report.update(supported=True, initial=initial)
        if args.exercise:
            if initial.get('persistence_supported') is not True or initial.get('persistence_error'):
                raise RuntimeError('Update the controller and correct any saved-policy errors first')
            saved_original = POLICY.read_bytes() if POLICY.exists() else None
            original = initial['current']
            if original != initial['ceiling'] and original % 5:
                raise RuntimeError('The current target cannot be restored through the five-degree interface')
            target = int((min(original, initial['ceiling']) - 5) // 5) * 5
            if target < 50:
                raise RuntimeError('No lower test target is available')
            try:
                result = command('set', str(target))
                if result['current'] != target:
                    raise RuntimeError('Target readback mismatch')
                report['lowered'] = result
                policy = json.loads(POLICY.read_text())
                if policy.get('target') != target or POLICY.stat().st_mode & 0o777 != 0o600:
                    raise RuntimeError('Saved target or permissions mismatch')
                report['saved_target'] = target
                if args.startup:
                    # Mimic firmware reset and loss of /run on a new boot without
                    # rebooting the machine or changing a hardware ceiling.
                    saved_test = POLICY.read_bytes()
                    command('reset')
                    restore_policy(saved_test)
                    RUNTIME.unlink()
                    subprocess.run(['/usr/bin/systemctl','restart','omarchy-system-monitor-thermal.service'],check=True,timeout=70)
                    resumed = command('status')
                    if resumed['current'] != target or resumed['saved_target'] != target:
                        raise RuntimeError('Startup did not reapply the saved target')
                    report['startup_reapplied'] = resumed
            finally:
                command('reset')
                if original != initial['ceiling']:
                    command('set', str(int(original)))
                restore_policy(saved_original)
                report['restored'] = command('status')
                if report['restored']['current'] != original:
                    raise RuntimeError('Firmware target was not restored')
        report['success'] = True
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        report.update(success=False, error=str(error))
    path = Path('/tmp/omarchy-system-monitor-thermal-test.json')
    # This is an explicit test report, never a privileged configuration input.
    fd, temporary = tempfile.mkstemp(prefix='.osm-thermal-test-', dir='/tmp')
    with os.fdopen(fd, 'w') as stream:
        json.dump(report, stream, indent=2)
    os.chmod(temporary, 0o644)
    os.replace(temporary, path)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report['success'] else 1)


if __name__ == '__main__':
    main()
