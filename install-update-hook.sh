#!/usr/bin/env bash
set -euo pipefail
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
omarchy hook install post-update "$source_dir/hooks/80-omarchy-system-monitor-update"
