#!/usr/bin/env bash
set -euo pipefail

reload=false
update_args=()
for arg in "$@"; do
  case "$arg" in
    --yes|-y) update_args+=(--yes) ;;
    --reload) reload=true ;;
    -h|--help) echo 'Usage: ./update.sh [--yes] [--reload]'; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
/usr/bin/bash "$source_dir/check-dependencies.sh" --component update
plugin_dir="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/plugins/xhosting.system-monitor"
[[ -d $plugin_dir/.git ]] || { echo 'System Monitor is not Git-managed.' >&2; exit 1; }
remote=$(git -C "$plugin_dir" remote get-url origin)
case "$remote" in
  https://github.com/xhosting-official/omarchy-system-monitor|https://github.com/xhosting-official/omarchy-system-monitor.git|git@github.com:xhosting-official/omarchy-system-monitor.git) ;;
  *) echo 'System Monitor: unexpected update source; skipped.' >&2; exit 1 ;;
esac

before=$(git -C "$plugin_dir" rev-parse HEAD)
omarchy plugin update xhosting.system-monitor "${update_args[@]}"
after=$(git -C "$plugin_dir" rev-parse HEAD)
if [[ $before != "$after" || $reload == true ]]; then
  # A plugin reload can retain already-compiled nested QML components. A
  # complete shell restart guarantees that the installed code is displayed.
  # Omarchy itself refuses an unsafe restart while its lock screen is active.
  omarchy restart shell
fi
