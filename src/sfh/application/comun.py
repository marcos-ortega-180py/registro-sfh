"""Utilidades compartidas por los casos de uso."""

from __future__ import annotations

import uuid

from sfh.domain.casos import Caso
from sfh.domain.errores import NoEncontrado
from sfh.domain.usuarios import Permiso, Usuario

from .contexto import Dependencias
from .puertos import EventoAuditoria


def cargar_caso(deps: Dependencias, caso_id: uuid.UUID, usuario: Usuario) -> Caso:
    """Trae un caso verificando que el usuario pueda verlo.

    Si no puede verlo, responde igual que si no existiera, para no revelar
    qué identificadores son válidos.
    """
    caso = deps.casos.obtener(caso_id) if usuario.tiene(Permiso.VER_CASOS) else None
    if caso is None:
        raise NoEncontrado("Caso no encontrado.")
    return caso


def auditar(
    deps: Dependencias,
    usuario: Usuario,
    accion: str,
    objeto_tipo: str,
    objeto_id: object,
    **detalle: str,
) -> None:
    deps.auditoria.registrar(
        EventoAuditoria(
            actor_id=usuario.id,
            accion=accion,
            objeto_tipo=objeto_tipo,
            objeto_id=str(objeto_id),
            momento=deps.reloj.ahora(),
            detalle=detalle,
        )
    )
