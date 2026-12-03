#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd -- "$ROOT"
[[ -f .venv/.gribo-managed ]] || { echo "Ejecuta install.sh primero." >&2; exit 1; }
[[ -z "$(git status --porcelain)" ]] || { echo "Guarda o confirma tus cambios antes de actualizar." >&2; exit 1; }
git pull --ff-only
bash "$ROOT/install.sh"
