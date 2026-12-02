"""Objetos de valor compartidos por todo el dominio."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from urllib.parse import urlparse

from .errores import DatoInvalido

_SEPARADORES_CEDULA = re.compile(r"[.\s-]")
_CEDULA_VALIDA = re.compile(r"\d{4,10}")


def nuevo_id() -> uuid.UUID:
    """Identificadores aleatorios (UUID v4): no se pueden adivinar ni recorrer."""
    return uuid.uuid4()


def texto_requerido(valor: str | None, campo: str, maximo: int = 10_000) -> str:
    limpio = (valor or "").strip()
    if not limpio:
        raise DatoInvalido(f"El campo '{campo}' es obligatorio.")
    if len(limpio) > maximo:
        raise DatoInvalido(f"El campo '{campo}' supera los {maximo} caracteres.")
    return limpio


@dataclass(frozen=True)
class Cedula:
    """Número de cédula de identidad paraguaya.

    Se guarda solo con dígitos, así "1.234.567", "1234567" y "1 234 567"
    representan a la misma persona.
    """

    numero: str

    def __post_init__(self) -> None:
        limpio = _SEPARADORES_CEDULA.sub("", self.numero or "")
        if not _CEDULA_VALIDA.fullmatch(limpio):
            raise DatoInvalido("La cédula debe tener entre 4 y 10 dígitos.")
        object.__setattr__(self, "numero", limpio)

    def formateada(self) -> str:
        """Devuelve la cédula con puntos de miles, por ejemplo 1.234.567."""
        return f"{int(self.numero):,}".replace(",", ".")

    def __str__(self) -> str:
        return self.numero


_HOSTS_ONEDRIVE = ("sharepoint.com", "1drv.ms", "onedrive.live.com")


@dataclass(frozen=True)
class UrlSegura:
    """Dirección web de un documento o video externo. Solo se acepta HTTPS."""

    valor: str

    def __post_init__(self) -> None:
        valor = (self.valor or "").strip()
        partes = urlparse(valor)
        if partes.scheme != "https" or not partes.hostname:
            raise DatoInvalido("El enlace debe empezar con https:// y tener un dominio válido.")
        if len(valor) > 2_000:
            raise DatoInvalido("El enlace es demasiado largo.")
        object.__setattr__(self, "valor", valor)

    @property
    def es_onedrive(self) -> bool:
        host = urlparse(self.valor).hostname or ""
        return any(host == h or host.endswith("." + h) for h in _HOSTS_ONEDRIVE)

    def __str__(self) -> str:
        return self.valor
