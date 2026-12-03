"""UTF-8 documents with atomic saving and external-change detection."""
import hashlib
import os
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path

MAX_FILE_BYTES = 2 * 1024 * 1024


def project_path(root: Path, name: str | Path) -> Path:
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("La ruta sale del proyecto (incluido enlace simbólico).")
    return path


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass
class Document:
    path: Path
    text: str
    fingerprint: str
    newline: str = "\n"

    @classmethod
    def open(cls, path: Path) -> "Document":
        if not path.is_file():
            raise ValueError("Selecciona un archivo regular.")
        if path.stat().st_size > MAX_FILE_BYTES:
            raise ValueError("El editor admite archivos de hasta 2 MiB.")
        data = path.read_bytes()
        if b"\0" in data:
            raise ValueError("El archivo parece binario.")
        text = data.decode("utf-8")
        newline = "\r\n" if b"\r\n" in data else "\n"
        return cls(path, text.replace("\r\n", "\n"), digest(data), newline)

    def save(self, text: str) -> None:
        if digest(self.path.read_bytes()) != self.fingerprint:
            raise ValueError("El archivo cambió fuera del editor. Reábrelo antes de guardar.")
        data = text.replace("\n", self.newline).encode("utf-8")
        mode = stat.S_IMODE(self.path.stat().st_mode)
        fd, temp = tempfile.mkstemp(prefix=".gribo-", dir=self.path.parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(temp, mode)
            os.replace(temp, self.path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
        self.text = text
        self.fingerprint = digest(data)
