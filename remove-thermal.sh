#!/usr/bin/env bash
set -euo pipefail
if (( EUID != 0 )); then
  echo 'Run as root (sudo ./remove-thermal.sh).' >&2
  exit 1
fi
if [[ -f /etc/omarchy-system-monitor/thermal.json ]]; then
  echo 'A saved target remains; restore it successfully before removing the helper.' >&2
  exit 1
fi
if [[ -f /run/omarchy-system-monitor/thermal.json ]]; then
  state_kind=$(/usr/bin/python3 -I -c 'import json;v=json.load(open("/run/omarchy-system-monitor/thermal.json"));print("captured" if "baseline" in v else "unsupported" if v.get("status")=="unsupported" else "unknown")')
  case "$state_kind" in
    captured) /usr/local/bin/omarchy-system-monitor-thermal reset ;;
    unsupported) ;;
    *) echo 'Cannot verify the original target; keeping the helper installed.' >&2; exit 1 ;;
  esac
fi
systemctl disable --now omarchy-system-monitor-thermal.service
rm -f /etc/systemd/system/omarchy-system-monitor-thermal.service
rm -f /usr/share/polkit-1/actions/org.xhosting.system-monitor.thermal.policy
rm -f /usr/local/bin/omarchy-system-monitor-thermal /usr/local/lib/omarchy-system-monitor/thermal-control.py
rm -f /run/omarchy-system-monitor/thermal.json
rmdir /etc/omarchy-system-monitor 2>/dev/null || true
systemctl daemon-reload
