"""Project operations use argv, never interpolated shell strings."""
import re
from pathlib import Path


def clone_args(source: str, destination: Path) -> list[str]:
    if re.fullmatch(r"[\w.-]+/[\w.-]+", source):
        source = f"https://github.com/{source}.git"
    if not (source.startswith("https://") or source.startswith("git@github.com:")):
        raise ValueError("Usa owner/repo, URL HTTPS o git@github.com:owner/repo.git.")
    if destination.exists():
        raise ValueError("El destino ya existe; no se sobrescribirá.")
    if not destination.parent.is_dir():
        raise ValueError("El directorio padre del destino no existe.")
    return ["git", "clone", "--", source, str(destination)]
