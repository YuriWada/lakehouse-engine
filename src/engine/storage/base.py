from typing import Protocol, runtime_checkable


class StorageError(Exception):
    """Exceção base para erros na camada de armazenamento."""


class FileAlreadyExistsError(StorageError):
    """Lançada quando uma escrita atômica falha porque o arquivo já existe."""


class FileNotFoundError(StorageError):
    """Lançada quando o caminho solicitado não existe no armazenamento."""


@runtime_checkable
class StorageBackend(Protocol):
    """Contrato abstrato para qualquer backend de armazenamento (Local ou S3/MinIO)."""

    async def read_bytes(self, path: str) -> bytes:
        """Lê o conteúdo completo de um arquivo em bytes."""
        ...

    async def write_bytes(self, path: str, data: bytes) -> None:
        """Grava bytes em um caminho, sobrescrevendo se já existir."""
        ...

    async def write_if_not_exists(self, path: str, data: bytes) -> None:
        """Grava bytes de forma atômica apenas se o arquivo ainda não existir.

        Deve lançar FileAlreadyExistsError caso o arquivo já exista.
        """
        ...

    async def list_files(self, prefix: str) -> list[str]:
        """Lista todos os caminhos relativos que começam com o prefixo informado."""
        ...

    async def delete(self, path: str) -> None:
        """Remove um arquivo do armazenamento."""
        ...

    async def get_size(self, path: str) -> int:
        """Retorna o tamanho do arquivo em bytes."""
        ...