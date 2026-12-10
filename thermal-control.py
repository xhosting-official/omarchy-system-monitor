#!/usr/bin/env python3
"""Optional root-owned temperature target setter. No clock/voltage/power writes."""

import fcntl
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

SYS = Path('/sys')
PROC = Path('/proc')
RUN = Path('/run/omarchy-system-monitor')
RYZENADJ = Path('/usr/bin/ryzenadj')
# Model-specific fallback, independently published by AMD (see docs/THERMAL.md).
AMD_LIMITS = {'AMD Ryzen 7 7840HS w/ Radeon 780M Graphics': 100}


def read(path):
    try:
        return path.read_text().strip()
    except (OSError, UnicodeError):
        return ''


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def cpu_identity():
    fields = {}
    for line in read(PROC / 'cpuinfo').splitlines():
        if ':' in line:
            key, value = line.split(':', 1)
            fields.setdefault(key.strip(), value.strip())
    return fields.get('vendor_id', ''), fields.get('model name', '')


def trusted_file(path, executable=False):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
        raise ValueError('Untrusted helper file')
    if executable and not info.st_mode & 0o111:
        raise ValueError('Helper is not executable')


def parse_ryzen_limit(source):
    values = re.findall(r'^\s*\|\s*THM LIMIT CORE\s*\|\s*(\d+(?:\.\d+)?)\s*\|\s*tctl-temp\s*\|', source, re.M)
    if len(values) != 1 or not 50 <= float(values[0]) <= 125:
        raise ValueError('No unambiguous supported Ryzen temperature limit')
    return float(values[0])


def run_ryzen(*args):
    trusted_file(RYZENADJ, executable=True)
    result = subprocess.run([str(RYZENADJ), *args], capture_output=True, text=True, timeout=6,
                            env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'HOME': '/root'}, check=True)
    if len(result.stdout) > 262144:
        raise ValueError('Oversized hardware response')
    return result.stdout


class Backend:
    def __init__(self):
        if re.search(r'^flags\s*:.*\bhypervisor\b', read(PROC / 'cpuinfo'), re.M):
            raise ValueError('Temperature writes are disabled in virtual machines')
        vendor, model = cpu_identity()
        self.identity = vendor + ':' + model
        self.path = None
        readings = []
        chip = 'coretemp' if vendor == 'GenuineIntel' else 'k10temp'
        for hw in (SYS / 'class/hwmon').glob('hwmon*'):
            if read(hw / 'name') != chip:
                continue
            for path in hw.glob('temp*_crit'):
                try:
                    value = int(read(path)) / 1000
                    if 50 <= value <= 125:
                        readings.append(value)
                except ValueError:
                    pass
        if vendor == 'AuthenticAMD' and 'Ryzen' in model:
            self.name = 'ryzenadj'
            published = AMD_LIMITS.get(model)
            if published is not None:
                readings.append(published)
            if not readings:
                raise ValueError('No verified factory temperature ceiling')
            self.factory = min(readings)
            trusted_file(RYZENADJ, executable=True)
        elif vendor == 'GenuineIntel' and readings:
            self.name = 'intel-tcc'
            candidates = []
            for path in (SYS / 'bus/pci/devices').glob('*/tcc_offset_degree_celsius'):
                if read(path.parent / 'vendor') == '0x8086' and (path.parent / 'driver').resolve().name in (
                        'proc_thermal', 'processor_thermal_device', 'processor_thermal_device_pci',
                        'processor_thermal_device_pci_legacy'):
                    candidates.append(path)
            if len(candidates) != 1:
                raise ValueError('No unambiguous supported Intel TCC interface')
            self.path = candidates[0]
            self.factory = min(readings)
            if self.factory - 50 > 63:
                raise ValueError('This Intel interface cannot reach the requested 50 C minimum')
        else:
            raise ValueError('Temperature control is unsupported')

    def current(self):
        if self.name == 'ryzenadj':
            return parse_ryzen_limit(run_ryzen('--info'))
        offset = int(read(self.path))
        if not 0 <= offset <= 63:
            raise ValueError('Invalid Intel TCC offset')
        return self.factory - offset

    def write(self, target):
        if self.name == 'ryzenadj':
            run_ryzen('--tctl-temp=' + str(target))
        else:
            offset = self.factory - target
            if offset != int(offset) or not 0 <= offset <= 63:
                raise ValueError('Target exceeds Intel TCC offset range')
            self.path.write_text(str(int(offset)) + '\n')


def target_value(argument, ceiling):
    if not re.fullmatch(r'[1-9][0-9]{1,2}', argument):
        raise ValueError('Expected an integer temperature')
    value = int(argument)
    if value % 5 or not 50 <= value <= ceiling:
        raise ValueError('Target must be 50 C to the captured ceiling in 5 C steps')
    return value


def read_state():
    path = RUN / 'thermal.json'
    trusted_file(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd) as stream:
        value = json.loads(stream.read(8193))
    if not isinstance(value, dict):
        raise ValueError('Invalid thermal state')
    return value


def publish(value):
    fd, name = tempfile.mkstemp(prefix='.thermal-', dir=RUN)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(value, stream, allow_nan=False)
            stream.write('\n')
        os.chmod(name, 0o644)
        os.replace(name, RUN / 'thermal.json')
    finally:
        if os.path.exists(name):
            os.unlink(name)


def operate(action, argument=None):
    backend = Backend()
    boot = read(PROC / 'sys/kernel/random/boot_id')
    if not boot:
        raise ValueError('Boot identity unavailable')
    current = backend.current()
    if not finite(current) or current != int(current) or not 50 <= current <= backend.factory:
        raise ValueError('Initial target exceeds the verified factory ceiling')
    try:
        state = read_state()
    except FileNotFoundError:
        state = {}
    if state.get('boot') != boot or state.get('identity') != backend.identity or state.get('backend') != backend.name:
        state = {'boot': boot, 'identity': backend.identity, 'backend': backend.name,
                 'baseline': current, 'ceiling': min(current, backend.factory), 'factory': backend.factory}
    baseline, ceiling = state.get('baseline'), state.get('ceiling')
    if not all(finite(v) for v in (baseline, ceiling)) or not 50 <= baseline <= ceiling <= backend.factory:
        raise ValueError('Invalid captured thermal ceiling')
    target = None
    if action == 'set':
        target = target_value(argument, ceiling)
    elif action == 'reset':
        target = baseline
    elif action not in ('init', 'status'):
        raise ValueError('Unknown operation')
    if target is not None:
        # A previous failed operation must never leave a successful cache behind.
        publish(dict(state, status='applying', confirmed_at=0))
        backend.write(int(target) if target == int(target) else target)
        current = backend.current()
        if not finite(current) or abs(current - target) > 0.1:
            publish(dict(state, status='error', confirmed_at=0))
            raise ValueError('Hardware did not confirm the requested target')
    state.update(status='ready', current=current, confirmed_at=time.time())
    publish(state)
    return state


def main(argv):
    if os.geteuid() != 0:
        raise ValueError('Administrator authorization is required')
    if not argv or argv[0] not in ('init', 'status', 'set', 'reset') or len(argv) != (2 if argv[0] == 'set' else 1):
        raise ValueError('Usage: init | status | set TEMPERATURE | reset')
    RUN.mkdir(mode=0o755, exist_ok=True)
    info = RUN.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
        raise ValueError('Untrusted runtime directory')
    fd = os.open(RUN / '.thermal.lock', os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            value = operate(argv[0], argv[1] if len(argv) == 2 else None)
        except (OSError, ValueError, subprocess.SubprocessError):
            if argv[0] == 'init':
                publish({'status': 'unsupported', 'confirmed_at': 0})
                return 0
            raise
    print(json.dumps({key: value[key] for key in ('status', 'current', 'ceiling', 'confirmed_at')}))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (OSError, ValueError, subprocess.SubprocessError):
        print('Temperature operation failed; the target was not confirmed.', file=sys.stderr)
        raise SystemExit(1)
