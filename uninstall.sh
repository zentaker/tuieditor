#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
VENV="$ROOT/.venv"
BIN="${GRIBO_BIN_DIR:-${PREFIX:+$PREFIX/bin}}"
BIN="${BIN:-$HOME/.local/bin}"
LAUNCHER="$BIN/gribo-dev"
if [[ -L "$LAUNCHER" && "$(readlink -- "$LAUNCHER")" == "$VENV/bin/gribo-dev" ]]; then
  rm -- "$LAUNCHER"
fi
if [[ -f "$VENV/.gribo-managed" && ! -L "$VENV" ]]; then
  # Resolve and verify before recursively removing only this clone's managed venv.
  "${GRIBO_PYTHON:-python3}" - "$ROOT" "$VENV" <<'PY'
import pathlib, shutil, sys
root, target = map(pathlib.Path, sys.argv[1:])
assert target.resolve() == root.resolve() / '.venv'
assert (target / '.gribo-managed').is_file()
shutil.rmtree(target)
PY
fi
echo "Desinstalado. Se conservan el código, los proyectos y la configuración SQLite."
