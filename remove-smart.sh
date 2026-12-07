#!/usr/bin/env bash
set -euo pipefail
if (( EUID != 0 )); then
  echo 'Run as root (sudo ./remove-smart.sh).' >&2
  exit 1
fi
systemctl disable --now omarchy-system-monitor-smart.timer
systemctl stop omarchy-system-monitor-smart.service
rm -f -- /etc/systemd/system/omarchy-system-monitor-smart.service /etc/systemd/system/omarchy-system-monitor-smart.timer
rm -f -- /usr/local/lib/omarchy-system-monitor/smart-reader.py /run/omarchy-system-monitor/smart.json
rmdir -- /usr/local/lib/omarchy-system-monitor /run/omarchy-system-monitor 2>/dev/null || true
systemctl daemon-reload
