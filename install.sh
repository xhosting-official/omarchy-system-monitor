#!/usr/bin/env bash
# Interactive entry point. Keep the Python bootstrap usable before Python exists.
set -euo pipefail
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
language="${LC_ALL:-${LC_MESSAGES:-${LANG:-en}}}"
language_file="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/language"
if [[ -r $language_file ]]; then IFS= read -r language < "$language_file" || true; fi
approved=false
dry_run=false
help=false
keep_open=false
args=("$@")
for ((i=0;i<${#args[@]};i++)); do
  case "${args[i]}" in
    --language) ((i+=1)); language="${args[i]:-en}" ;;
    --language=*) language="${args[i]#*=}" ;;
    --yes|-y) approved=true ;;
    --dry-run) dry_run=true ;;
    --help|-h) help=true ;;
    --keep-open) keep_open=true ;;
  esac
done
case "${language,,}" in hu|hu_*|hu-*) language=hu ;; *) language=en ;; esac
say() { if [[ $language == hu ]]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi; }
finish() {
  local result=$?
  if [[ $keep_open == true && -t 0 && -t 1 ]]; then
    say 'A bezáráshoz nyomj Entert.' 'Press Enter to close.'
    IFS= read -r answer || true
  fi
  return "$result"
}
if [[ $keep_open == true ]]; then trap finish EXIT; fi
if (( EUID == 0 )) && [[ $dry_run != true && $help != true ]]; then
  say 'A telepítőt a szokásos asztali felhasználódként futtasd, sudo nélkül.' 'Run setup as your normal desktop user, without sudo.' >&2
  exit 1
fi
if ! command -v python3 >/dev/null; then
  if [[ $help == true ]]; then
    say 'Telepítés: ./install.sh [--extras] [--features smart,power,thermal,btop,notifications] [--with-smu] [--yes] [--dry-run] [--language hu|en]' 'Usage: ./install.sh [--extras] [--features smart,power,thermal,btop,notifications] [--with-smu] [--yes] [--dry-run] [--language hu|en]'
    exit 0
  fi
  say 'Az induláshoz hiányzik a Python. Szükséges csomag: python.' 'Python is required to start setup. Missing package: python.'
  if [[ $dry_run == true ]]; then
    say 'Tervezett parancs: omarchy pkg add python. Próbaüzem: nem történt telepítés.' 'Planned command: omarchy pkg add python. Dry run: nothing was installed.'
    exit 0
  fi
  command -v omarchy >/dev/null || { say 'Támogatott Omarchy rendszer szükséges.' 'A supported Omarchy installation is required.' >&2; exit 1; }
  if [[ $approved != true ]]; then
    [[ -t 0 && -t 1 ]] || { say 'Interaktív terminál szükséges, vagy kifejezett jóváhagyás a --yes kapcsolóval.' 'Use an interactive terminal or explicitly approve with --yes.' >&2; exit 2; }
    say 'Telepítsem a Python csomagot az Omarchy csomagkezelőjével? [i/N]' 'Install Python through the Omarchy package manager? [y/N]'
    IFS= read -r answer || exit 130
    case "${answer,,}" in i|igen|y|yes) ;; *) say 'Telepítés megszakítva.' 'Installation cancelled.'; exit 130 ;; esac
  fi
  omarchy pkg add python
fi
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3,10))'; then
  say 'Legalább Python 3.10 szükséges. Frissítsd az Omarchy rendszert: omarchy update' 'Python 3.10 or newer is required. Update Omarchy first: omarchy update' >&2
  exit 1
fi
if [[ $keep_open == true ]]; then
  python3 -B "$source_dir/tools/setup.py" "$@"
else
  exec python3 -B "$source_dir/tools/setup.py" "$@"
fi
