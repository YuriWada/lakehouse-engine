import asyncio
from pathlib import Path

from engine.storage.base import (
    FileAlreadyExistsError,
    FileNotFoundError,
)


class LocalStorage:
    """Implementação do StorageBackend usando o sistema de arquivos local."""

    def __init__(self, root_dir: str | Path = "local_storage") -> None:
        self.root_dir = Path(root_dir).resolve()
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def _resolve_path(self, path: str) -> Path:
        """Converte um caminho relativo lógico em um Path seguro dentro de root_dir."""
        clean_path = path.lstrip("/")
        full_path = (self.root_dir / clean_path).resolve()

        # Proteção contra Path Traversal (ex: '../../windows/system32')
        if not full_path.is_relative_to(self.root_dir):
            raise ValueError(f"Caminho inválido fora do diretório raiz: {path}")

        return full_path

    async def read_bytes(self, path: str) -> bytes:
        target = self._resolve_path(path)
        if not target.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        return await asyncio.to_thread(target.read_bytes)

    async def write_bytes(self, path: str, data: bytes) -> None:
        target = self._resolve_path(path)

        def _write() -> None:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

        await asyncio.to_thread(_write)

    async def write_if_not_exists(self, path: str, data: bytes) -> None:
        target = self._resolve_path(path)

        def _atomic_write() -> None:
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                # Modo 'xb' falha atomicamente no SO se o arquivo já existir
                with open(target, "xb") as f:
                    f.write(data)
            except FileExistsError as exc:
                raise FileAlreadyExistsError(
                    f"Conflito de escrita: o arquivo '{path}' já existe."
                ) from exc

        await asyncio.to_thread(_atomic_write)

    async def list_files(self, prefix: str) -> list[str]:
        def _list() -> list[str]:
            if not self.root_dir.exists():
                return []

            results: list[str] = []
            for item in self.root_dir.rglob("*"):
                if item.is_file():
                    rel_path = item.relative_to(self.root_dir).as_posix()
                    if rel_path.startswith(prefix.lstrip("/")):
                        results.append(rel_path)

            return sorted(results)

        return await asyncio.to_thread(_list)

    async def delete(self, path: str) -> None:
        target = self._resolve_path(path)
        if not target.exists():
            raise FileNotFoundError(f"Arquivo não encontrado para remoção: {path}")

        await asyncio.to_thread(target.unlink)

    async def get_size(self, path: str) -> int:
        target = self._resolve_path(path)
        if not target.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        return await asyncio.to_thread(lambda: target.stat().st_size)