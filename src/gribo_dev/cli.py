import argparse
import importlib.util
import json
import platform
import shutil
import sys
from pathlib import Path

from . import __version__


def diagnostics() -> dict:
    return {
        "version": __version__, "python": platform.python_version(),
        "platform": sys.platform, "architecture": platform.machine(),
        "tools": {tool: shutil.which(tool) is not None for tool in ("git", "gh", "tmux", "ssh", "bash")},
        "sqlite": importlib.util.find_spec("sqlite3") is not None,
        "tree_sitter_optional": importlib.util.find_spec("tree_sitter") is not None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="GRIBO DEV — desarrollo desde Termux")
    parser.add_argument("project", nargs="?", help="Carpeta local; por defecto último proyecto o carpeta actual")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--doctor", action="store_true", help="Diagnóstico JSON sin datos privados")
    args = parser.parse_args()
    if args.doctor:
        print(json.dumps(diagnostics(), indent=2))
        return
    from .app import GriboApp
    from .config import Settings
    settings = Settings()
    root = Path(args.project).expanduser() if args.project else Path(settings.get("last_project", str(Path.cwd())))
    if not root.is_dir():
        if args.project:
            settings.close()
            parser.error("La carpeta del proyecto no existe")
        root = Path.cwd()
    GriboApp(root, settings).run()


if __name__ == "__main__":
    main()
