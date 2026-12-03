#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
if [[ -x "$ROOT/.venv/bin/gribo-dev" ]]; then
  exec "$ROOT/.venv/bin/gribo-dev" --doctor
fi
exec gribo-dev --doctor
