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


def command(*args):
    result = subprocess.run([HELPER, *args], capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise RuntimeError('The hardware operation was not confirmed')
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exercise', action='store_true', help='temporarily select a lower target, then restore the previous active target')
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit('Run explicitly as administrator; no hardware changes occur without --exercise.')
    report = {'timestamp': time.time(), 'supported': False, 'exercise': args.exercise}
    try:
        initial = command('status')
        report.update(supported=True, initial=initial)
        if args.exercise:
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
            finally:
                report['restored'] = command('reset') if original == initial['ceiling'] else command('set', str(int(original)))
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
