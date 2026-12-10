#!/usr/bin/env python3
"""Root-owned, read-only SMART temperature/health publisher. No command-line input."""

import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time


def query(device, sat=False):
    args = ['/usr/bin/smartctl', '-j', '-A', '-H', '-n', 'standby,0']
    if sat:
        args += ['-d', 'sat']
    try:
        result = subprocess.run(args + [device], capture_output=True, text=True, timeout=4, check=False)
        if len(result.stdout) > 262144:
            return {}
        return json.loads(result.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return {}


def read_metrics(device):
    result = query(device)
    messages = ' '.join(str(m.get('string', '')) for m in result.get('smartctl', {}).get('messages', []))
    if 'Unknown USB bridge' in messages or 'Please specify device type' in messages:
        result = query(device, sat=True)
    value = result.get('temperature', {}).get('current')
    temp = value if type(value) in (int, float) and math.isfinite(value) and -20 <= value <= 150 else None
    passed = result.get('smart_status', {}).get('passed')
    warning = not passed if type(passed) is bool else None
    critical = result.get('nvme_smart_health_information_log', {}).get('critical_warning')
    if type(critical) is int and critical > 0:
        warning = True
    return temp, warning


def read_temperature(device):
    return read_metrics(device)[0]


def main():
    temperatures = {}
    health = {}
    count = 0
    for path in sorted(Path('/sys/class/block').iterdir()):
        if re.fullmatch(r'(?:sd[a-z]+|nvme\d+n\d+)', path.name) and not (path / 'partition').exists():
            value, warning = read_metrics('/dev/' + path.name)
            if value is not None:
                temperatures[path.name] = value
            if warning is not None:
                health[path.name] = warning
            count += 1
            if count >= 8:
                break
    directory = Path('/run/omarchy-system-monitor')
    directory.mkdir(mode=0o755, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.smart-', dir=directory)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump({'timestamp': time.time(), 'temperatures': temperatures, 'health': health}, stream, allow_nan=False)
            stream.write('\n')
        os.chmod(temporary, 0o644)
        os.replace(temporary, directory / 'smart.json')
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


if __name__ == '__main__':
    main()
