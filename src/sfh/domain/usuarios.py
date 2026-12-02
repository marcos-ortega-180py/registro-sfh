"""Usuarios, roles y permisos.

Los roles representan cargos institucionales, no personas. Cuando cambia la
autoridad, la cuenta institucional de Microsoft 365 pasa a la nueva persona y
el rol queda asignado a esa cuenta, sin tocar el sistema.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from enum import StrEnum

from .comun import texto_requerido
from .errores import DatoInvalido, PermisoDenegado


class Rol(StrEnum):
    COORDINACION_NACIONAL_SFH = "coordinacion_nacional_sfh"
    COMISION_NACIONAL_SFH = "comision_nacional_sfh"
    JEFATURA_SCOUT_NACIONAL = "jefatura_scout_nacional"
    CORTE_DE_HONOR = "corte_de_honor"
    ADMINISTRACION_SISTEMA = "administracion_sistema"

    @property
    def etiqueta(self) -> str:
        return _ETIQUETAS_ROL[self]


_ETIQUETAS_ROL = {
    Rol.COORDINACION_NACIONAL_SFH: "Coordinación Nacional SFH",
    Rol.COMISION_NACIONAL_SFH: "Comisión Nacional SFH",
    Rol.JEFATURA_SCOUT_NACIONAL: "Jefatura Scout Nacional",
    Rol.CORTE_DE_HONOR: "Corte de Honor Nacional",
    Rol.ADMINISTRACION_SISTEMA: "Administración técnica del sistema",
}


class Permiso(StrEnum):
    VER_CASOS = "ver_casos"
    REGISTRAR_CASO = "registrar_caso"
    EDITAR_CASO = "editar_caso"
    CAMBIAR_ESTADO_CASO = "cambiar_estado_caso"
    AGREGAR_NOTA = "agregar_nota"
    GESTIONAR_ADJUNTOS = "gestionar_adjuntos"
    GESTIONAR_PERSONAS = "gestionar_personas"
    CONSULTAR_SITUACION_PERSONA = "consultar_situacion_persona"
    GESTIONAR_MEDIDAS = "gestionar_medidas"
    GESTIONAR_RESOLUCIONES = "gestionar_resoluciones"
    VER_REPORTES = "ver_reportes"
    GESTIONAR_USUARIOS = "gestionar_usuarios"
    VER_AUDITORIA = "ver_auditoria"


_COMPLETOS = frozenset(Permiso)

PERMISOS_POR_ROL: dict[Rol, frozenset[Permiso]] = {
    Rol.COORDINACION_NACIONAL_SFH: _COMPLETOS,
    Rol.COMISION_NACIONAL_SFH: _COMPLETOS,
    Rol.JEFATURA_SCOUT_NACIONAL: _COMPLETOS,
    # La Corte de Honor ve los casos y solo puede agregar notas y mover el
    # estado a "En Corte de Honor" o "Finalizado" (ver casos.ESTADOS_PERMITIDOS_CORTE).
    Rol.CORTE_DE_HONOR: frozenset(
        {
            Permiso.VER_CASOS,
            Permiso.AGREGAR_NOTA,
            Permiso.CAMBIAR_ESTADO_CASO,
            Permiso.CONSULTAR_SITUACION_PERSONA,
        }
    ),
    # Quien mantiene el sistema gestiona cuentas pero no ve datos de casos.
    Rol.ADMINISTRACION_SISTEMA: frozenset({Permiso.GESTIONAR_USUARIOS, Permiso.VER_AUDITORIA}),
}


@dataclass
class Usuario:
    id: uuid.UUID
    correo: str
    nombre: str
    rol: Rol
    activo: bool = True

    def __post_init__(self) -> None:
        correo = texto_requerido(self.correo, "correo", 254).lower()
        if "@" not in correo:
            raise DatoInvalido("El correo institucional no es válido.")
        self.correo = correo
        self.nombre = texto_requerido(self.nombre, "nombre", 200)

    def tiene(self, permiso: Permiso) -> bool:
        return self.activo and permiso in PERMISOS_POR_ROL[self.rol]

    def exigir(self, permiso: Permiso) -> None:
        if not self.tiene(permiso):
            raise PermisoDenegado(f"Tu rol no permite: {permiso.value}.")
