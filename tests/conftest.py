from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from sfh.application.contexto import Dependencias
from sfh.domain.casos import CanalRecepcion, Caso, Gravedad
from sfh.domain.comun import nuevo_id
from sfh.domain.usuarios import Rol, Usuario

from .fakes import dependencias_en_memoria

AHORA = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)


def crear_usuario(rol: Rol, correo: str | None = None) -> Usuario:
    return Usuario(
        id=nuevo_id(),
        correo=correo or f"{rol.value}@scouts.org.py",
        nombre=rol.etiqueta,
        rol=rol,
    )


@pytest.fixture
def coordinacion() -> Usuario:
    return crear_usuario(Rol.COORDINACION_NACIONAL_SFH)


@pytest.fixture
def corte() -> Usuario:
    return crear_usuario(Rol.CORTE_DE_HONOR)


@pytest.fixture
def admin_sistema() -> Usuario:
    return crear_usuario(Rol.ADMINISTRACION_SISTEMA)


@pytest.fixture
def deps() -> Dependencias:
    return dependencias_en_memoria()


def nuevo_caso(autor: Usuario, **cambios: object) -> Caso:
    datos: dict[str, object] = dict(
        codigo="SFH-2026-0001",
        titulo="Conducta inapropiada en campamento",
        descripcion="Relato del hecho.",
        gravedad=Gravedad.GRAVE,
        canal=CanalRecepcion.CORREO,
        fecha_recepcion=date(2026, 11, 20),
        autor=autor,
        ahora=AHORA,
    )
    datos.update(cambios)
    return Caso.registrar(**datos)  # type: ignore[arg-type]
