"""Puertos: interfaces que la capa de aplicación necesita del mundo exterior.

La infraestructura (Django ORM, almacenamiento de archivos, Microsoft Entra ID)
implementa estas interfaces. Los casos de uso solo conocen los ``Protocol``,
así se pueden probar con implementaciones en memoria y cambiar la tecnología
sin tocar las reglas de negocio.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import BinaryIO, Protocol

from sfh.domain.casos import Caso
from sfh.domain.comun import Cedula
from sfh.domain.medidas import Medida, Resolucion
from sfh.domain.personas import Persona
from sfh.domain.usuarios import Usuario


class RepositorioCasos(Protocol):
    def obtener(self, caso_id: uuid.UUID) -> Caso | None: ...
    def guardar(self, caso: Caso) -> None: ...
    def de_persona(self, persona_id: uuid.UUID) -> Sequence[Caso]: ...
    def siguiente_codigo(self, anio: int) -> str: ...


class RepositorioPersonas(Protocol):
    def obtener(self, persona_id: uuid.UUID) -> Persona | None: ...
    def por_cedula(self, cedula: Cedula) -> Persona | None: ...
    def guardar(self, persona: Persona) -> None: ...


class RepositorioMedidas(Protocol):
    def obtener(self, medida_id: uuid.UUID) -> Medida | None: ...
    def de_persona(self, persona_id: uuid.UUID) -> Sequence[Medida]: ...
    def guardar(self, medida: Medida) -> None: ...


class RepositorioResoluciones(Protocol):
    def guardar(self, resolucion: Resolucion) -> None: ...


class RepositorioUsuarios(Protocol):
    def obtener(self, usuario_id: uuid.UUID) -> Usuario | None: ...
    def por_correo(self, correo: str) -> Usuario | None: ...
    def guardar(self, usuario: Usuario) -> None: ...
    def contar_activos_con_gestion_de_usuarios(self) -> int: ...


@dataclass(frozen=True)
class ArchivoGuardado:
    clave: str
    sha256: str
    tamano_bytes: int
    tipo_detectado: str


class AlmacenArchivos(Protocol):
    """Guarda archivos fuera de la carpeta pública, con nombres aleatorios."""

    def guardar(self, contenido: BinaryIO) -> ArchivoGuardado: ...
    def abrir(self, clave: str) -> BinaryIO: ...


@dataclass(frozen=True)
class EventoAuditoria:
    actor_id: uuid.UUID
    accion: str
    objeto_tipo: str
    objeto_id: str
    momento: datetime
    detalle: dict[str, str] = field(default_factory=dict)


class Auditoria(Protocol):
    """Registro de auditoría de solo agregado: nunca se edita ni se borra."""

    def registrar(self, evento: EventoAuditoria) -> None: ...


class Reloj(Protocol):
    def ahora(self) -> datetime: ...
    def hoy(self) -> date: ...


class UnidadDeTrabajo(Protocol):
    """Agrupa los cambios de un caso de uso en una sola transacción."""

    def __enter__(self) -> UnidadDeTrabajo: ...
    def __exit__(self, *exc: object) -> None: ...
