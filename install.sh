#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if command -v pkg >/dev/null 2>&1; then
  pkg install -y python python-pip git gh tmux openssh
fi
PYTHON="${GRIBO_PYTHON:-python3}"
command -v "$PYTHON" >/dev/null || { echo "Instala Python >=3.10 (en Termux: pkg install python python-pip)." >&2; exit 1; }
"$PYTHON" -c 'import sys, sqlite3; assert sys.version_info >= (3,10), "Python >=3.10 requerido"'
VENV="$ROOT/.venv"
[[ ! -L "$VENV" ]] || { echo "Se rechaza .venv como enlace simbólico." >&2; exit 1; }
if [[ -e "$VENV" && ! -f "$VENV/.gribo-managed" ]]; then
  echo "Ya existe .venv sin marcador de GRIBO; no se modificará." >&2; exit 1
fi
BIN="${GRIBO_BIN_DIR:-${PREFIX:+$PREFIX/bin}}"
BIN="${BIN:-$HOME/.local/bin}"
mkdir -p -- "$BIN"
LAUNCHER="$BIN/gribo-dev"
if [[ -e "$LAUNCHER" || -L "$LAUNCHER" ]]; then
  if [[ ! -L "$LAUNCHER" || "$(readlink -- "$LAUNCHER")" != "$VENV/bin/gribo-dev" ]]; then
    echo "Ya existe otro comando gribo-dev; no se sobrescribirá." >&2; exit 1
  fi
fi
if [[ ! -f "$VENV/.gribo-managed" ]]; then
  "$PYTHON" -m venv "$VENV"
  touch "$VENV/.gribo-managed"
fi
# Do not upgrade Termux's managed pip. Require pure Python wheels for dependencies.
"$VENV/bin/python" -m pip install --only-binary=:all: -r "$ROOT/requirements.txt"
"$VENV/bin/python" -m pip install --no-deps "$ROOT"
ln -sfn -- "$VENV/bin/gribo-dev" "$LAUNCHER"
"$LAUNCHER" --version
echo "Instalado. Ejecuta: gribo-dev [carpeta]"
case ":$PATH:" in *":$BIN:"*) ;; *) echo "Añade a tu shell: export PATH=\"$BIN:\$PATH\"" ;; esac
