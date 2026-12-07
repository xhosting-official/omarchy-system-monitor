#!/usr/bin/env bash
set -euo pipefail

config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy"
plugin_dir="$config_dir/plugins/xhosting.system-monitor"
omarchy plugin disable xhosting.system-monitor
hook="$config_dir/hooks/post-update.d/80-omarchy-system-monitor-update"
if [[ -f $hook ]]; then
  archive="${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-system-monitor/removed-hook-$(date +%Y%m%d-%H%M%S)-$$"
  mkdir -p "$(dirname -- "$archive")"
  mv -- "$hook" "$archive"
fi
if [[ -d $plugin_dir ]]; then
  archive="${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-system-monitor/removed-$(date +%Y%m%d-%H%M%S)-$$"
  mkdir -p "$(dirname -- "$archive")"
  mv -- "$plugin_dir" "$archive"
  printf 'Plugin archived: %s\n' "$archive"
fi
omarchy-shell shell reloadPlugins
