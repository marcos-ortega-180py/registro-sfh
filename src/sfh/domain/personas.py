"""Personas registradas en el sistema (víctimas, denunciados, testigos, etc.)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from .comun import Cedula, texto_requerido


class RelacionConAsp(StrEnum):
    BENEFICIARIO = "beneficiario"
    DIRIGENTE = "dirigente"
    MIEMBRO_EQUIPO_NACIONAL = "miembro_equipo_nacional"
    PADRE_MADRE_TUTOR = "padre_madre_tutor"
    EXTERNO = "externo"


@dataclass
class Persona:
    """Una persona física.

    La cédula es la identidad única. Puede faltar en personas que no son
    denunciadas (por ejemplo, una víctima menor de edad sin el dato a mano),
    pero nunca en quien figura como persona denunciada.
    """

    id: uuid.UUID
    nombres: str
    apellidos: str
    cedula: Cedula | None
    relacion: RelacionConAsp
    grupo_scout: str = ""
    fecha_nacimiento: date | None = None
    observaciones: str = ""
    registrada_en: datetime | None = field(default=None, compare=False)

    def __post_init__(self) -> None:
        self.nombres = texto_requerido(self.nombres, "nombres", 200)
        self.apellidos = texto_requerido(self.apellidos, "apellidos", 200)

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}"
