#!/usr/bin/env python3
"""Read-only Linux metrics, streamed as bounded JSON lines. No third-party modules."""

import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
from drm_stats import ClientStats
from platform_state import PlatformState

SYS = Path('/sys')
PROC = Path('/proc')


def read(path, default=''):
    try:
        return Path(path).read_text().strip()
    except (OSError, UnicodeError):
        return default


def number(value, default=None):
    try:
        result = float(value)
        return result if math.isfinite(result) else default
    except (TypeError, ValueError):
        return default


def text(value, limit=96):
    return ''.join(c for c in str(value or '') if c.isprintable())[:limit]


def cpu_counters(raw):
    # guest/guest_nice are already included in user/nice; count only the first 8.
    values = [int(x) for x in raw.splitlines()[0].split()[1:9]]
    return sum(values), values[3] + (values[4] if len(values) > 4 else 0)


def cpu_percent(previous, current):
    total, idle = current[0] - previous[0], current[1] - previous[1]
    return round(max(0, min(100, 100 * (1 - idle / total))), 1) if total > 0 else 0


def logical_counters(raw):
    return {int(line.split()[0][3:]): cpu_counters(line) for line in raw.splitlines()
            if re.match(r'^cpu\d+\s', line)}


def core_usage(previous, current, topology):
    groups = {}
    for logical_id, counters in current.items():
        key = topology.get(logical_id, (0, logical_id))
        groups.setdefault(key, []).append({'id': logical_id,
            'usage': cpu_percent(previous.get(logical_id, counters), counters)})
    return [{'id': i, 'package': key[0], 'core': key[1], 'logical': sorted(rows, key=lambda row: row['id']),
             'usage': round(sum(row['usage'] for row in rows) / len(rows), 1)}
            for i, (key, rows) in enumerate(sorted(groups.items()))]


def cpu_frequencies(raw_info, logical_ids):
    reported = {}
    processor = None
    for line in raw_info.splitlines():
        if line.startswith('processor'):
            processor = number(line.split(':', 1)[1])
        elif line.startswith('cpu MHz') and processor is not None:
            reported[int(processor)] = number(line.split(':', 1)[1])
    clocks = {}
    minimums, maximums = [], []
    for cpu in logical_ids:
        path = SYS / f'devices/system/cpu/cpu{cpu}/cpufreq'
        value = number(read(path / 'cpuinfo_cur_freq'))
        if value is None or value <= 0:
            value = number(read(path / 'scaling_cur_freq'))
        hz = value * 1000 if value is not None and value > 0 else None
        if hz is None and reported.get(cpu) is not None:
            hz = reported[cpu] * 1000000
        if hz is not None and hz > 0:
            clocks[cpu] = hz
        low = number(read(path / 'cpuinfo_min_freq'))
        high = number(read(path / 'cpuinfo_max_freq'))
        if low is not None and low > 0: minimums.append(low * 1000)
        if high is not None and high > 0: maximums.append(high * 1000)
    return clocks, min(minimums) if minimums else None, max(maximums) if maximums else None


def rates(previous, current, elapsed):
    return tuple(max(0, b - a) / max(0.001, elapsed) for a, b in zip(previous, current))


def command(args, timeout=2):
    try:
        return subprocess.check_output(args, timeout=timeout, stderr=subprocess.DEVNULL, text=True)[:262144]
    except (OSError, subprocess.SubprocessError):
        return ''


def temperature(hwmon):
    candidates = sorted(hwmon.glob('temp*_input'))
    for path in candidates:
        label = read(path.with_name(path.name.replace('_input', '_label')))
        if label in ('Tctl', 'Package id 0', 'edge', 'Composite'):
            value = number(read(path))
            return round(value / 1000, 1) if value is not None else None
    value = number(read(candidates[0])) if candidates else None
    return round(value / 1000, 1) if value is not None else None


def mounted_usage(disk):
    """One usage reading per filesystem, not one per btrfs subvolume/bind mount."""
    filesystems = []

    def visit(node):
        mounts = sorted({m for m in (node.get('mountpoints') or []) if m and m.startswith('/')}, key=len)
        if mounts and node.get('fstype') not in ('swap', 'crypto_LUKS'):
            for mount in mounts:
                try:
                    s = os.statvfs(mount)
                except OSError:
                    continue
                filesystems.append((mount, s.f_blocks * s.f_frsize,
                                    (s.f_blocks - s.f_bfree) * s.f_frsize, s.f_bavail * s.f_frsize))
                break
        for child in node.get('children') or []:
            visit(child)

    visit(disk)
    return {
        'mounted': bool(filesystems),
        'mounts': [text(f[0], 128) for f in filesystems[:6]],
        'total': sum(f[1] for f in filesystems),
        'used': sum(f[2] for f in filesystems),
        'free': sum(f[3] for f in filesystems),
    }


class Sampler:
    def __init__(self):
        raw_cpu = read(PROC / 'stat')
        self.previous_cpu = cpu_counters(raw_cpu)
        self.previous_logical = logical_counters(raw_cpu)
        self.cpu_topology = {}
        for logical_id in self.previous_logical:
            topology = SYS / f'devices/system/cpu/cpu{logical_id}/topology'
            self.cpu_topology[logical_id] = (int(number(read(topology / 'physical_package_id'), 0)),
                                            int(number(read(topology / 'core_id'), logical_id)))
        self.previous_time = time.monotonic()
        self.previous_net = self.net_counters()
        self.previous_io = self.io_counters()
        self.disks = []
        self.disk_refresh = -100
        self.gpu_refresh = -100
        self.nvidia = []
        self.hwmon = []
        self.amd = []
        self.nvidia_devices = []
        self.other_gpus = []
        self.client_stats = ClientStats()
        self.client_refresh = -100
        self.client_usage = {}
        self.discovery = -100
        self.drive_temperatures = {}
        self.smart_refresh = -100
        self.cpu_name = text(next((line.split(':', 1)[1].strip() for line in read(PROC / 'cpuinfo').splitlines()
                                   if line.startswith('model name')), 'CPU'))
        self.platform = PlatformState()
        self.drive_health = {}

    def discover(self, now):
        if now - self.discovery < 30:
            return
        self.discovery = now
        self.hwmon = list((SYS / 'class/hwmon').glob('hwmon*'))
        cards = [p for p in (SYS / 'class/drm').glob('card*') if re.fullmatch(r'card\d+', p.name)]
        self.amd = [p / 'device' for p in cards if read(p / 'device/vendor') == '0x1002'][:16]
        self.nvidia_devices = [p / 'device' for p in cards if read(p / 'device/vendor') == '0x10de'
                               and (p / 'device/driver').resolve().name.startswith('nvidia')][:16]
        handled = set(self.amd + self.nvidia_devices)
        self.other_gpus = [p / 'device' for p in cards if (p / 'device').exists() and p / 'device' not in handled][:16]

    @staticmethod
    def net_counters():
        result = {}
        for line in read(PROC / 'net/dev').splitlines()[2:]:
            if ':' not in line:
                continue
            name, values = line.split(':', 1)
            fields = values.split()
            if len(fields) >= 9 and name.strip() != 'lo':
                result[name.strip()] = (int(fields[0]), int(fields[8]))
        return result

    @staticmethod
    def io_counters():
        result = {}
        for line in read(PROC / 'diskstats').splitlines():
            f = line.split()
            if len(f) >= 10:
                result[f[2]] = (int(f[5]) * 512, int(f[9]) * 512)
        return result

    def network(self, elapsed):
        current = self.net_counters()
        default = set()
        for line in read(PROC / 'net/route').splitlines()[1:]:
            fields = line.split()
            if len(fields) > 3 and fields[1] == '00000000' and int(fields[3], 16) & 1:
                default.add(fields[0])
        # IPv6-only routes and direct LAN connections still get a useful interface.
        physical = {name for name in current if (SYS / 'class/net' / name / 'device').exists()
                    and read(SYS / 'class/net' / name / 'operstate') == 'up'}
        chosen = default or physical
        if not chosen:
            chosen = {name for name in current if read(SYS / 'class/net' / name / 'operstate') == 'up'}
        rows = []
        for name in sorted(current)[:32]:
            if name in current:
                down, up = rates(self.previous_net.get(name, current[name]), current[name], elapsed)
                rows.append({'name': text(name, 32), 'down': down, 'up': up,
                             'selected': name in chosen,
                             'active': read(SYS / 'class/net' / name / 'operstate') == 'up',
                             'received': current[name][0], 'sent': current[name][1]})
        self.previous_net = current
        return {'interfaces': [r for r in rows if r['selected']], 'all_interfaces': rows,
                'down': sum(r['down'] for r in rows if r['selected']),
                'up': sum(r['up'] for r in rows if r['selected'])}

    def gpus(self, now):
        if now - self.gpu_refresh >= 4:
            self.gpu_refresh = now
            sleeping = {str(device.resolve().name) for device in self.nvidia_devices
                        if read(device / 'power/runtime_status') == 'suspended'}
            active = [str(device.resolve().name) for device in self.nvidia_devices
                      if str(device.resolve().name) not in sleeping]
            rows = {}
            if active:
                raw = command(['/usr/bin/nvidia-smi', '--id=' + ','.join(active),
                               '--query-gpu=name,temperature.gpu,utilization.gpu,memory.used,memory.total,power.draw,clocks.current.graphics,clocks.current.memory,pci.bus_id',
                               '--format=csv,noheader,nounits'])
                for fields in list(csv.reader(raw.splitlines()))[:16]:
                    if len(fields) != 9:
                        continue
                    gpu_id = text(fields[8].strip().lower(), 32)
                    if gpu_id.startswith('00000000:'): gpu_id = gpu_id[4:]
                    rows[gpu_id] = {'id':gpu_id, 'name':text(fields[0]), 'kind':'nvidia', 'vendor':'NVIDIA', 'sleeping':False,
                                    'temp':number(fields[1]), 'usage':number(fields[2]),
                                    'memory_used':number(fields[3], 0) * 1048576,
                                    'memory_total':number(fields[4], 0) * 1048576, 'power':number(fields[5]),
                                    'clock_mhz':number(fields[6]), 'memory_clock_mhz':number(fields[7])}
            self.nvidia = []
            for device in self.nvidia_devices:
                gpu_id = str(device.resolve().name)
                placeholder = {'id':gpu_id, 'name':'NVIDIA GPU', 'kind':'nvidia', 'vendor':'NVIDIA',
                               'sleeping':gpu_id in sleeping, 'usage':0 if gpu_id in sleeping else None,
                               'temp':None, 'memory_used':None, 'memory_total':None, 'power':None,
                               'clock_mhz':None, 'memory_clock_mhz':None}
                self.nvidia.append(rows.get(gpu_id, placeholder))
        result = list(self.nvidia)
        for device in self.amd:
            hw = next(iter((device / 'hwmon').glob('hwmon*')), None)
            power = number(read(hw / 'power1_average')) if hw else None
            if power is None and hw:
                power = number(read(hw / 'power1_input'))
            clock = number(read(hw / 'freq1_input')) if hw else None
            memory_clock = number(read(hw / 'freq2_input')) if hw else None
            result.append({'id': str(device.resolve().name), 'name': 'AMD Radeon GPU', 'kind': 'amd', 'vendor': 'AMD', 'sleeping': False,
                           'usage': number(read(device / 'gpu_busy_percent')),
                           'temp': temperature(hw) if hw else None,
                           'memory_used': number(read(device / 'mem_info_vram_used')),
                           'memory_total': number(read(device / 'mem_info_vram_total')),
                           'power': power / 1000000 if power is not None else None,
                           'clock_mhz': clock / 1000000 if clock is not None else None,
                           'memory_clock_mhz': memory_clock / 1000000 if memory_clock is not None else None})
        if self.other_gpus and now - self.client_refresh >= 4:
            self.client_refresh = now
            self.client_usage = self.client_stats.sample([p.resolve().name for p in self.other_gpus])
        for device in self.other_gpus:
            gpu_id = str(device.resolve().name)
            vendor = {'0x8086':'Intel','0x10de':'NVIDIA','0x106b':'Apple','0x5143':'Qualcomm','0x13b5':'Arm'}.get(read(device / 'vendor'), 'DRM')
            driver = (device / 'driver').resolve().name
            hw = next(iter((device / 'hwmon').glob('hwmon*')), None)
            frequency_paths = [device / 'gt_cur_freq_mhz']
            frequency_paths += list(device.glob('gt/gt*/rps_cur_freq_mhz'))[:8]
            frequency_paths += list(device.glob('tile*/gt*/freq*/cur_freq'))[:8]
            clock = next((value for path in frequency_paths if (value := number(read(path))) is not None), None)
            usage = number(read(device / 'gpu_busy_percent'))
            usage_source = ''
            if usage is None:
                usage = self.client_usage.get(gpu_id)
                usage_source = 'DRM clients' if usage is not None else ''
            raw_power = number(read(hw / 'power1_average')) if hw else None
            if raw_power is None and hw: raw_power = number(read(hw / 'power1_input'))
            result.append({'id': gpu_id, 'name': vendor + ' GPU · ' + text(driver), 'kind': 'intel' if vendor == 'Intel' else 'drm',
                           'vendor': vendor, 'sleeping': read(device / 'power/runtime_status') == 'suspended',
                           'usage': usage, 'usage_source': usage_source, 'temp': temperature(hw) if hw else None,
                           'clock_mhz': clock, 'memory_clock_mhz': None,
                           'memory_used': number(read(device / 'mem_info_vram_used')),
                           'memory_total': number(read(device / 'mem_info_vram_total')),
                           'power': raw_power / 1e6 if raw_power is not None else None})
        return result[:16]

    def storage(self, now, elapsed):
        if now - self.disk_refresh >= 30:
            self.disk_refresh = now
            try:
                tree = json.loads(command(['/usr/bin/lsblk', '-J', '-b', '-o', 'NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS,MODEL,LABEL']))
                self.disks = [d for d in tree.get('blockdevices', []) if d.get('type') == 'disk'
                              and not re.match(r'^(zram|ram|loop)', d.get('name', ''))][:8]
            except (ValueError, TypeError):
                self.disks = []
        if now - self.smart_refresh >= 30:
            self.smart_refresh = now
            self.drive_temperatures = self.smart_temperatures()
        counters = self.io_counters()
        rows = []
        for disk in self.disks:
            name = text(disk.get('name'), 32)
            current = counters.get(name, (0, 0))
            rbps, wbps = rates(self.previous_io.get(name, current), current, elapsed)
            controller = re.sub(r'n\d+$', '', name)
            hw = next((p for p in self.hwmon if read(p / 'name') == 'nvme'
                       and (p / 'device').resolve().name == controller), None)
            rows.append({'name': name, 'model': text(disk.get('model') or name),
                         'smart_warning': getattr(self, 'drive_health', {}).get(name),
                         'capacity': number(disk.get('size'), 0), 'temp': temperature(hw) if hw else self.drive_temperatures.get(name),
                         'read': rbps, 'write': wbps, **mounted_usage(disk)})
        self.previous_io = counters
        return sorted(rows, key=lambda row: (not row['mounted'], '/' not in row['mounts'], row['name']))

    def smart_temperatures(self):
        result = {}
        self.drive_health = {}
        # Optional root-owned helper publishes temperatures and health flags, never identities.
        try:
            cached = json.loads(read('/run/omarchy-system-monitor/smart.json', '{}'))
            if 0 <= time.time() - number(cached.get('timestamp'), 0) < 180:
                for name, value in cached.get('health', {}).items():
                    if re.fullmatch(r'(?:sd[a-z]+|nvme\d+n\d+)', name) and type(value) is bool:
                        self.drive_health[name] = value
                for name, value in cached.get('temperatures', {}).items():
                    if re.fullmatch(r'(?:sd[a-z]+|nvme\d+n\d+)', name) and number(value) is not None:
                        result[name] = number(value)
        except (ValueError, AttributeError, TypeError):
            pass
        # UDisks' cached ATA data is readable without root on supported drives.
        for disk in self.disks:
            name = disk.get('name', '')
            if name in result or not re.fullmatch(r'sd[a-z]+', name):
                continue
            def prop(path, interface, key):
                try:
                    return json.loads(command(['/usr/bin/busctl', '--system', '--json=short', 'get-property',
                                               'org.freedesktop.UDisks2', path, interface, key], timeout=1)).get('data')
                except (ValueError, AttributeError):
                    return None
            path = prop('/org/freedesktop/UDisks2/block_devices/' + name, 'org.freedesktop.UDisks2.Block', 'Drive')
            if isinstance(path, str) and path.startswith('/org/freedesktop/UDisks2/drives/'):
                kelvin = number(prop(path, 'org.freedesktop.UDisks2.Drive.Ata', 'SmartTemperature'))
                if kelvin is not None and 200 < kelvin < 450:
                    result[name] = round(kelvin - 273.15, 1)
        return result

    def sensors(self):
        rows = []
        for hw in self.hwmon:
            chip = read(hw / 'name')
            if chip in ('k10temp', 'coretemp', 'zenpower', 'amdgpu', 'nouveau', 'nvidia', 'nvme'):
                continue
            for path in sorted(hw.glob('temp*_input')):
                value = number(read(path))
                if value is not None and -40000 <= value <= 150000:
                    label = read(path.with_name(path.name.replace('_input', '_label'))) or path.name.replace('_input', '')
                    rows.append({'chip': text(chip, 48), 'label': text(label, 48), 'temp': round(value / 1000, 1)})
        return rows[:16]

    def cpu_power(self, gpus):
        try:
            cached = json.loads(read('/run/omarchy-system-monitor/power.json', '{}'))
            if 0 <= time.time() - number(cached.get('timestamp'), 0) < 10:
                core_value = number(cached.get('core_watts'))
                value = number(cached.get('package_watts'))
                if value is not None:
                    return value, 'RAPL · Package', core_value
                if core_value is not None:
                    return core_value, 'RAPL · CPU', None
        except (ValueError, AttributeError, TypeError):
            pass
        # A Ryzen APU can expose only the combined CPU/iGPU package PPT.
        apu_name = re.search(r'(w/|with) Radeon', self.cpu_name, re.IGNORECASE)
        if apu_name and len(self.amd) == 1:
            gpu = next((g for g in gpus if g['kind'] == 'amd'), None)
            if gpu and gpu.get('power') is not None:
                return gpu['power'], 'PPT · APU', None
        return None, '', None

    def sample(self):
        now = time.monotonic()
        elapsed = max(0.001, now - self.previous_time)
        self.previous_time = now
        self.discover(now)
        raw_cpu = read(PROC / 'stat')
        current = cpu_counters(raw_cpu)
        usage = cpu_percent(self.previous_cpu, current)
        self.previous_cpu = current
        logical = logical_counters(raw_cpu)
        cores = core_usage(self.previous_logical, logical, self.cpu_topology)
        self.previous_logical = logical
        raw_info = read(PROC / 'cpuinfo')
        clocks, min_clock, max_clock = cpu_frequencies(raw_info, logical)
        for core in cores:
            values = [clocks[row['id']] for row in core['logical'] if row['id'] in clocks]
            core['frequency_hz'] = max(values) if values else None
        physical_clocks = [core['frequency_hz'] for core in cores if core['frequency_hz'] is not None]
        average_clock = sum(physical_clocks) / len(physical_clocks) if physical_clocks else None
        mem = {}
        for line in read(PROC / 'meminfo').splitlines():
            key, value = line.split(':', 1)
            mem[key] = int(value.strip().split()[0]) * 1024
        total = mem.get('MemTotal', 0)
        available = mem.get('MemAvailable', mem.get('MemFree', 0))
        hw = next((p for p in self.hwmon if read(p / 'name') in ('k10temp', 'coretemp', 'zenpower')), None)
        gpus = self.gpus(now)
        cpu_power, power_source, core_power = self.cpu_power(gpus)
        return {
            'version': 1, 'timestamp': time.time(),
            'cpu': {'name': self.cpu_name, 'usage': usage, 'temp': temperature(hw) if hw else None,
                    'ghz': average_clock / 1e9 if average_clock is not None else None,
                    'frequency_hz': average_clock, 'min_frequency_hz': min_clock, 'max_frequency_hz': max_clock,
                    'physical_cores': len(cores), 'threads': len(logical), 'cores': cores,
                    'power': cpu_power, 'power_source': power_source, 'core_power': core_power},
            'memory': {'total': total, 'used': max(0, total - available), 'available': available,
                       'usage': (total - available) * 100 / total if total else 0,
                       'swap_total': mem.get('SwapTotal', 0),
                       'swap_used': mem.get('SwapTotal', 0) - mem.get('SwapFree', 0)},
            'gpus': gpus, 'disks': self.storage(now, elapsed), 'network': self.network(elapsed),
            'sensors': self.sensors(),
            'platform': self.platform.sample(now),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true')
    parser.add_argument('--interval', type=float, default=2)
    args = parser.parse_args()
    sampler = Sampler()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    time.sleep(0.2)
    while True:
        start = time.monotonic()
        print(json.dumps(sampler.sample(), separators=(',', ':'), allow_nan=False), flush=True)
        if args.once:
            return
        time.sleep(max(0.1, max(1, args.interval) - (time.monotonic() - start)))


if __name__ == '__main__':
    try:
        main()
    except (BrokenPipeError, KeyboardInterrupt):
        pass
