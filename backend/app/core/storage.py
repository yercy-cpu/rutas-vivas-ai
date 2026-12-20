import uuid
from abc import ABC, abstractmethod
from pathlib import Path
from typing import ClassVar


class StorageProvider(ABC):
    """Interfaz abstracta de almacenamiento multimedia (Local / S3)."""

    @abstractmethod
    def save_bytes(self, content: bytes, filename: str, subfolder: str = "services") -> str:
        """Guarda bytes y retorna la URL pública relativa o absoluta."""

    @abstractmethod
    def delete(self, file_url: str) -> None:
        """Elimina un archivo previamente almacenado si existe."""


class LocalStorageProvider(StorageProvider):
    """Implementación local sobre /uploads servida por FastAPI."""

    ALLOWED_EXTENSIONS: ClassVar[set[str]] = {".jpg", ".jpeg", ".png", ".webp"}

    def __init__(self, base_dir: str = "uploads") -> None:
        self.base_path = Path(base_dir)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save_bytes(self, content: bytes, filename: str, subfolder: str = "services") -> str:
        suffix = Path(filename).suffix.lower()
        if suffix not in self.ALLOWED_EXTENSIONS:
            raise ValueError(f"Extensión de imagen no permitida: {suffix}")

        target_dir = self.base_path / subfolder
        target_dir.mkdir(parents=True, exist_ok=True)
        unique_name = f"{uuid.uuid4().hex}{suffix}"
        target_file = target_dir / unique_name
        target_file.write_bytes(content)
        return f"/uploads/{subfolder}/{unique_name}"

    def delete(self, file_url: str) -> None:
        if not file_url.startswith("/uploads/"):
            return
        rel = file_url.removeprefix("/uploads/")
        base_resolved = self.base_path.resolve()
        target = (base_resolved / rel).resolve()
        if target == base_resolved or not target.is_relative_to(base_resolved):
            return
        if target.exists() and target.is_file():
            target.unlink()
