"""Best-effort standardized DRM client statistics, used when global counters are absent."""

import os
from pathlib import Path
import re
import time


def parse_fdinfo(raw):
    fields = dict(line.split(':', 1) for line in raw.splitlines() if ':' in line)
    fields = {key: value.strip() for key, value in fields.items()}
    if not fields.get('drm-driver') or not fields.get('drm-client-id', '').isdigit():
        return None
    engines, capacities = {}, {}
    for key, value in fields.items():
        match = re.fullmatch(r'(\d+)\s+ns', value)
        if key.startswith('drm-engine-') and not key.startswith('drm-engine-capacity-') and match:
            engines[key.removeprefix('drm-engine-')] = int(match[1])
        if key.startswith('drm-engine-capacity-') and value.isdigit():
            capacities[key.removeprefix('drm-engine-capacity-')] = max(1, int(value))
    return {'device': fields.get('drm-pdev', '').lower(), 'client': fields['drm-client-id'],
            'driver': fields['drm-driver'][:48], 'engines': engines, 'capacities': capacities}


class ClientStats:
    def __init__(self):
        self.previous = {}

    def update(self, clients, now):
        # A client can be shared by multiple FDs/processes; count it once per device.
        unique = {(row['device'], row['client']): row for row in clients if row['device']}
        engines = {}
        retained = {}
        for (device, client), row in unique.items():
            for engine, counter in row['engines'].items():
                key = (device, client, engine)
                old = self.previous.get(key)
                if old and counter < old[0]:
                    # The kernel ABI requires retaining a high-water mark until it catches up.
                    retained[key] = old
                    continue
                retained[key] = (counter, now)
                if old and now > old[1]:
                    capacity = row['capacities'].get(engine, 1)
                    fraction = (counter - old[0]) / (now - old[1]) / 1e9 / capacity
                    group = engines.setdefault(device, {})
                    group[engine] = group.get(engine, 0) + max(0, fraction)
        self.previous = retained
        return {device: min(100, max(values.values(), default=0) * 100) for device, values in engines.items()}

    def sample(self, devices, proc=Path('/proc')):
        start = time.monotonic()
        wanted = set(devices)
        clients = []
        examined = 0
        try:
            processes = proc.iterdir()
            for process in processes:
                if not process.name.isdigit():
                    continue
                try:
                    if process.stat().st_uid != os.getuid():
                        continue
                    for fd in (process / 'fdinfo').iterdir():
                        examined += 1
                        if examined > 8192 or time.monotonic() - start > 0.2:
                            return self.update(clients, time.monotonic())
                        try:
                            raw = fd.read_text()[:16384]
                        except OSError:
                            continue
                        if 'drm-driver:' not in raw:
                            continue
                        row = parse_fdinfo(raw)
                        if row and row['device'] in wanted:
                            clients.append(row)
                except OSError:
                    continue
        except OSError:
            pass
        return self.update(clients, time.monotonic())
