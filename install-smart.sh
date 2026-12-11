#!/usr/bin/env bash
set -euo pipefail

if (( EUID != 0 )); then
  echo 'Run this optional installer as root (sudo ./install-smart.sh).' >&2
  exit 1
fi
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
/usr/bin/bash "$source_dir/check-dependencies.sh" --component smart
omarchy pkg add smartmontools
/usr/bin/bash "$source_dir/check-dependencies.sh" --component smart --require-smartctl
install -d -o root -g root -m 0755 /usr/local/lib/omarchy-system-monitor
install -o root -g root -m 0644 "$source_dir/smart-reader.py" /usr/local/lib/omarchy-system-monitor/smart-reader.py
install -o root -g root -m 0644 "$source_dir/systemd/omarchy-system-monitor-smart.service" /etc/systemd/system/omarchy-system-monitor-smart.service
install -o root -g root -m 0644 "$source_dir/systemd/omarchy-system-monitor-smart.timer" /etc/systemd/system/omarchy-system-monitor-smart.timer
systemctl daemon-reload
systemctl enable --now omarchy-system-monitor-smart.timer
systemctl start omarchy-system-monitor-smart.service
printf 'SMART temperature reader enabled.\n'
