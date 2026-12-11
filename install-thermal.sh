#!/usr/bin/env bash
set -euo pipefail
if (( EUID != 0 )); then
  echo 'Run as root (sudo ./install-thermal.sh).' >&2
  exit 1
fi
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
/usr/bin/bash "$source_dir/check-dependencies.sh" --component thermal
install -d -o root -g root -m 0755 /usr/local/lib/omarchy-system-monitor
install -d -o root -g root -m 0755 /etc/omarchy-system-monitor
install -o root -g root -m 0644 "$source_dir/thermal-control.py" /usr/local/lib/omarchy-system-monitor/thermal-control.py
install -o root -g root -m 0755 "$source_dir/thermal-launcher" /usr/local/bin/omarchy-system-monitor-thermal
install -o root -g root -m 0644 "$source_dir/systemd/omarchy-system-monitor-thermal.service" /etc/systemd/system/omarchy-system-monitor-thermal.service
install -o root -g root -m 0644 "$source_dir/systemd/org.xhosting.system-monitor.thermal.policy" /usr/share/polkit-1/actions/org.xhosting.system-monitor.thermal.policy
systemctl daemon-reload
systemctl enable omarchy-system-monitor-thermal.service
systemctl restart omarchy-system-monitor-thermal.service
printf 'Temperature-control helper installed. A valid saved target is applied automatically.\n'
