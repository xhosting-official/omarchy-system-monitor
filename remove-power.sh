#!/usr/bin/env bash
set -euo pipefail
if (( EUID != 0 )); then
  echo 'Run as root (sudo ./remove-power.sh).' >&2
  exit 1
fi
systemctl disable --now omarchy-system-monitor-power.service
rm -f -- /etc/systemd/system/omarchy-system-monitor-power.service /usr/local/lib/omarchy-system-monitor/energy-reader.py /run/omarchy-system-monitor/power.json
rmdir -- /usr/local/lib/omarchy-system-monitor /run/omarchy-system-monitor 2>/dev/null || true
systemctl daemon-reload
