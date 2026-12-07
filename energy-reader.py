#!/usr/bin/env python3
"""Publish measured CPU-domain power from root-readable RAPL energy counters."""

import json
import math
import os
from pathlib import Path
import signal
import sys
import tempfile
import time


def watts(previous, current, elapsed, maximum):
    if elapsed <= 0 or maximum <= 0:
        return None
    delta = current - previous
    if delta < 0:
        delta += maximum
    value = delta / elapsed / 1000000
    return value if math.isfinite(value) and 0 <= value <= 10000 else None


def counters():
    found = {}
    for path in sorted(Path('/sys/class/powercap').glob('*rapl*')):
        try:
            key = str(path.resolve())
            name = (path / 'name').read_text().strip()
            if name != 'core' and not name.startswith('package-'):
                continue
            energy = int((path / 'energy_uj').read_text())
            maximum = int((path / 'max_energy_range_uj').read_text())
            found[key] = (name, energy, maximum)
        except (OSError, ValueError):
            continue
    return found


def publish(data):
    directory = Path('/run/omarchy-system-monitor')
    directory.mkdir(mode=0o755, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.power-', dir=directory)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(data, stream, allow_nan=False)
            stream.write('\n')
        os.chmod(temporary, 0o644)
        os.replace(temporary, directory / 'power.json')
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    previous, previous_time = counters(), time.monotonic()
    while True:
        time.sleep(2)
        now = time.monotonic()
        current = counters()
        packages, cores = [], []
        for key, (name, energy, maximum) in current.items():
            if key not in previous:
                continue
            power = watts(previous[key][1], energy, now - previous_time, maximum)
            if power is not None:
                (cores if name == 'core' else packages).append(power)
        publish({'timestamp': time.time(), 'package_watts': sum(packages) if packages else None,
                 'core_watts': sum(cores) if cores else None})
        previous, previous_time = current, now


if __name__ == '__main__':
    main()
