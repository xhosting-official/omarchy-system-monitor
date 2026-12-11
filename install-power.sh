#!/usr/bin/env bash
set -euo pipefail
if (( EUID != 0 )); then
  echo 'Run as root (sudo ./install-power.sh).' >&2
  exit 1
fi
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
/usr/bin/bash "$source_dir/check-dependencies.sh" --component power
install -d -o root -g root -m 0755 /usr/local/lib/omarchy-system-monitor
install -o root -g root -m 0644 "$source_dir/energy-reader.py" /usr/local/lib/omarchy-system-monitor/energy-reader.py
install -o root -g root -m 0644 "$source_dir/systemd/omarchy-system-monitor-power.service" /etc/systemd/system/omarchy-system-monitor-power.service
systemctl daemon-reload
systemctl enable omarchy-system-monitor-power.service
systemctl restart omarchy-system-monitor-power.service
printf 'CPU power reader enabled.\n'
