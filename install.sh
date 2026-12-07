#!/usr/bin/env bash
set -euo pipefail

source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy"
plugin_dir="$config_dir/plugins/xhosting.system-monitor"
repository='https://github.com/xhosting-official/omarchy-system-monitor.git'
mode="${1:-managed}"
[[ $mode == managed || $mode == --local ]] || { echo 'Usage: ./install.sh [--local]' >&2; exit 2; }
command -v omarchy >/dev/null
command -v python3 >/dev/null
omarchy plugin validate "$source_dir"

backup_dir="${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-system-monitor/backups/$(date +%Y%m%d-%H%M%S)-$$"
mkdir -p "$backup_dir" "$(dirname -- "$plugin_dir")"
if [[ -f $config_dir/shell.json ]]; then cp -a -- "$config_dir/shell.json" "$backup_dir/shell.json"; fi

if [[ $mode == --local ]]; then
  if [[ -d $plugin_dir/.git ]]; then
    echo 'Use a separate checkout for development; the installed plugin is Git-managed.' >&2
    exit 1
  fi
  if [[ -d $plugin_dir ]]; then cp -a -- "$plugin_dir" "$backup_dir/plugin"; fi
  mkdir -p "$plugin_dir/plugin/i18n"
  install -m 0644 -- "$source_dir/manifest.json" "$plugin_dir/manifest.json"
  for file in "$source_dir"/plugin/*.qml "$source_dir"/plugin/*.js "$source_dir"/plugin/*.py "$source_dir"/plugin/*.json; do
    install -m 0644 -- "$file" "$plugin_dir/plugin/"
  done
  install -m 0644 -- "$source_dir"/plugin/i18n/*.json "$plugin_dir/plugin/i18n/"
  omarchy plugin validate "$plugin_dir"
  omarchy-shell shell reloadPlugins
else
  if [[ $config_dir != "$HOME/.config/omarchy" ]]; then
    echo "Omarchy's Git-plugin installer currently requires the default ~/.config location." >&2
    exit 1
  fi
  if [[ -d $plugin_dir/.git ]]; then
    remote=$(git -C "$plugin_dir" remote get-url origin)
    [[ $remote == "$repository" || $remote == "${repository%.git}" || $remote == git@github.com:xhosting-official/omarchy-system-monitor.git ]] || {
      echo 'The installed plugin has a different origin; refusing to replace it.' >&2; exit 1;
    }
    omarchy plugin update xhosting.system-monitor --yes
  else
    moved=false
    if [[ -d $plugin_dir ]]; then mv -- "$plugin_dir" "$backup_dir/plugin"; moved=true; fi
    rollback() {
      if [[ $moved == true ]]; then
        if [[ -d $plugin_dir ]]; then mv -- "$plugin_dir" "$backup_dir/failed-install"; fi
        mv -- "$backup_dir/plugin" "$plugin_dir"
        omarchy-shell shell reloadPlugins >/dev/null || true
      fi
    }
    trap rollback ERR
    omarchy plugin add "$repository" --enable --yes
    trap - ERR
  fi
  omarchy hook install post-update "$plugin_dir/hooks/80-omarchy-system-monitor-update"
fi

omarchy bar put xhosting.system-monitor --section right --index 0
omarchy restart shell
printf 'Installed xhosting.system-monitor\nBackup: %s\n' "$backup_dir"
