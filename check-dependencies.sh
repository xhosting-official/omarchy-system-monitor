#!/usr/bin/env bash
set -euo pipefail
if ! command -v python3 >/dev/null; then
  echo 'Hiányzik a Python 3. Telepítés: omarchy pkg add python' >&2
  echo 'Python 3 is missing. Install: omarchy pkg add python' >&2
  exit 1
fi
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec python3 "$source_dir/tools/dependencies.py" "$@"
