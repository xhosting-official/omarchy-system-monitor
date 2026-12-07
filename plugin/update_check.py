#!/usr/bin/env python3
"""Bounded, cached release checks. Never downloads or executes update code."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import tempfile
import time
import urllib.request
from urllib.parse import urlparse

API = 'https://api.github.com/repos/xhosting-official/omarchy-system-monitor/releases/latest'
MAX_BYTES = 131072
INTERVAL = 86400
MANUAL_INTERVAL = 60


def version(value):
    match = re.fullmatch(r'v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)', str(value))
    if not match or any(len(part) > 6 for part in match.groups()):
        raise ValueError('Invalid stable version')
    return tuple(map(int, match.groups()))


class SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.scheme != 'https' or parsed.netloc != 'api.github.com':
            raise ValueError('Unexpected release API redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_latest(installed):
    request = urllib.request.Request(API, headers={
        'Accept': 'application/vnd.github+json',
        'User-Agent': 'Omarchy-System-Monitor/' + installed,
        'X-GitHub-Api-Version': '2022-11-28',
    })
    with urllib.request.build_opener(SameHostRedirect()).open(request, timeout=8) as response:
        if response.status != 200: raise ValueError('Unexpected release response')
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES: raise ValueError('Release response too large')
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get('draft') or data.get('prerelease'):
        raise ValueError('Not a stable release')
    latest = str(data.get('tag_name', ''))
    version(latest)
    return latest.removeprefix('v')


def load_cache(path):
    try:
        with path.open('rb') as stream: raw = stream.read(4097)
        if len(raw) > 4096: return {}
        data = json.loads(raw)
        if not isinstance(data, dict): return {}
        for key in ('attempted_at', 'checked_at'):
            value = data.get(key, 0)
            if not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0: return {}
        if data.get('latest'): version(data['latest'])
        return data
    except (OSError, ValueError, TypeError): return {}


def save_cache(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix='.updates-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream: json.dump(data, stream, allow_nan=False)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)


def check(installed, path, force=False, now=None, fetch=fetch_latest):
    local = version(installed)
    now = time.time() if now is None else now
    cache = load_cache(path)
    interval = MANUAL_INTERVAL if force else INTERVAL
    age = now - cache.get('attempted_at', 0)
    if not cache or not 0 <= age < interval:
        cache['attempted_at'] = now
        cache['failed'] = True
        try: save_cache(path, cache)
        except OSError: pass
        try:
            latest = fetch(installed)
            version(latest)
            cache.update(latest=latest, checked_at=now, failed=False)
        except (OSError, ValueError, TypeError):
            cache['failed'] = True
        try: save_cache(path, cache)
        except OSError: pass
    latest = cache.get('latest', '')
    available = bool(latest) and version(latest) > local
    return {'status': 'available' if available else 'error' if cache.get('failed') else 'current',
            'latest': latest, 'checked_at': cache.get('checked_at', 0),
            'failed': bool(cache.get('failed')), 'available': available,
            'next_after': max(60, INTERVAL - max(0, now-cache.get('attempted_at', now)))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    installed = json.loads(Path(__file__).with_name('manifest.json').read_text())['version']
    cache = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home()/'.cache'))) / 'omarchy-system-monitor/updates.json'
    print(json.dumps(check(installed, cache, args.force), allow_nan=False), flush=True)


if __name__ == '__main__': main()
