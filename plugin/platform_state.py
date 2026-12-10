"""Read-only platform policy, reported thermal events and optional helper cache."""

import json
import math
import os
from pathlib import Path
import stat
import subprocess
import time

SYS = Path('/sys')
RUN = Path('/run/omarchy-system-monitor')
PROC = Path('/proc')


def read(path):
    try:
        return path.read_text().strip()
    except (OSError, UnicodeError):
        return ''


def thermal_state():
    try:
        path = RUN / 'thermal.json'
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022 or info.st_size > 8192:
            return {'status': 'unavailable'}
        value = json.loads(read(path))
        persistence = value.get('persistence_supported') is True
        if value.get('status') == 'unsupported':
            return {'status': 'unsupported', 'persistence_supported': persistence}
        if value.get('boot') != read(PROC / 'sys/kernel/random/boot_id'):
            return {'status': 'unavailable', 'persistence_supported': persistence}
        if value.get('status') != 'ready':
            return {'status': 'error', 'persistence_supported': persistence}
        values = [value.get(key) for key in ('current', 'ceiling', 'factory', 'confirmed_at')]
        if not all(type(v) in (float, int) and math.isfinite(v) for v in values):
            return {'status': 'unavailable', 'persistence_supported': persistence}
        current, ceiling, factory, confirmed = values
        if not 50 <= current <= ceiling <= factory <= 125 or not 0 <= time.time() - confirmed < 7 * 86400:
            return {'status': 'unavailable', 'persistence_supported': persistence}
        saved = value.get('saved_target')
        if saved is not None and (type(saved) is not int or not 50 <= saved <= 125 or saved % 5):
            return {'status': 'error', 'persistence_supported': persistence}
        return {'status': 'ready', 'current': current, 'ceiling': ceiling, 'confirmed_at': confirmed,
                'persistence_supported': persistence, 'saved_target': saved,
                'persistence_error': value.get('persistence_error') is True,
                'backend': value.get('backend') if value.get('backend') in ('ryzenadj', 'intel-tcc') else ''}
    except (OSError, ValueError, TypeError, AttributeError):
        return {'status': 'unavailable'}


def helper_installed():
    try:
        info = Path('/usr/local/bin/omarchy-system-monitor-thermal').lstat()
        return stat.S_ISREG(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022 and bool(info.st_mode & 0o111)
    except OSError:
        return False


class PlatformState:
    def __init__(self):
        self.refreshed = -100
        self.profile = ''
        self.previous_events = None
        self.events_until = 0

    def sample(self, now):
        if now - self.refreshed >= 10:
            self.refreshed = now
            try:
                result = subprocess.run(['/usr/bin/powerprofilesctl', 'get'], capture_output=True,
                                        text=True, timeout=1, check=False)
                value = result.stdout.strip()
                self.profile = value if result.returncode == 0 and value in ('performance', 'balanced', 'power-saver') else ''
            except (OSError, subprocess.SubprocessError):
                self.profile = ''
        path = SYS / 'devices/system/cpu/cpu0/cpufreq'
        governor = read(path / 'scaling_governor')[:48]
        epp = read(path / 'energy_performance_preference')[:48]
        counts = []
        # Core counters avoid counting a package event once per sibling thread.
        for directory in (SYS / 'devices/system/cpu').glob('cpu[0-9]*/thermal_throttle'):
            try:
                value = int(read(directory / 'core_throttle_count'))
                if value >= 0:
                    counts.append(value)
            except ValueError:
                pass
        events = sum(counts) if counts else None
        if events is not None and self.previous_events is not None and events > self.previous_events:
            self.events_until = now + 10
        self.previous_events = events
        return {'profile': self.profile, 'driver': read(path / 'scaling_driver')[:48],
                'governor': governor, 'epp': epp, 'thermal_events': events,
                'recent_thermal_events': now < self.events_until if events is not None else None,
                'thermal': thermal_state(), 'thermal_installed': helper_installed()}
