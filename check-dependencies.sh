#!/usr/bin/env bash
set -euo pipefail
if ! command -v python3 >/dev/null; then
  language="${LC_ALL:-${LC_MESSAGES:-${LANG:-en}}}"
  language_file="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/language"
  if [[ -r $language_file ]]; then IFS= read -r language < "$language_file" || true; fi
  json=false
  args=("$@")
  for ((i=0;i<${#args[@]};i++)); do
    case "${args[i]}" in
      --json) json=true ;;
      --language) ((i+=1)); language="${args[i]:-en}" ;;
      --language=*) language="${args[i]#*=}" ;;
    esac
  done
  if [[ $json == true ]]; then
    printf '%s\n' '{"ok":false,"checks":[{"name":"python3","required":true,"ok":false,"version":null,"minimum":[3,10,0],"package":"python"}]}'
  elif [[ ${language,,} == hu* ]]; then
    echo 'Hiányzik a Python 3. Indítsd a ./install.sh varázslót, vagy: omarchy pkg add python' >&2
  else
    echo 'Python 3 is missing. Run the ./install.sh wizard, or: omarchy pkg add python' >&2
  fi
  exit 1
fi
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec python3 -B "$source_dir/tools/dependencies.py" "$@"
