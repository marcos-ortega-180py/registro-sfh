"""Consulta de antecedentes: ¿la persona tiene casos abiertos o está vetada?

Solo cuentan los casos donde la persona figura como denunciada. Que alguien
haya sido víctima o testigo nunca debe aparecer en una consulta de antecedentes.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from .casos import Caso, EstadoCaso, Gravedad, RolEnCaso
from .medidas import SUSPENDEN, VETAN, Medida
from .personas import Persona


class Habilitacion(StrEnum):
    HABILITADA = "habilitada"
    SUSPENDIDA = "suspendida"
    VETADA = "vetada"


@dataclass(frozen=True)
class CasoResumido:
    codigo: str
    estado: EstadoCaso
    gravedad: Gravedad


@dataclass(frozen=True)
class SituacionPersona:
    persona: Persona
    habilitacion: Habilitacion
    motivo: str
    casos_abiertos: tuple[CasoResumido, ...]
    casos_cerrados: tuple[CasoResumido, ...]
    medidas_vigentes: tuple[Medida, ...]

    @property
    def tiene_caso_abierto(self) -> bool:
        return bool(self.casos_abiertos)


def evaluar_situacion(
    persona: Persona, casos: Iterable[Caso], medidas: Iterable[Medida], hoy: date
) -> SituacionPersona:
    como_denunciado = [c for c in casos if RolEnCaso.DENUNCIADO in c.rol_de(persona.id)]
    abiertos = tuple(_resumir(c) for c in como_denunciado if c.abierto)
    cerrados = tuple(_resumir(c) for c in como_denunciado if not c.abierto)

    vigentes = tuple(
        sorted(
            (m for m in medidas if m.persona_id == persona.id and m.vigente_en(hoy)),
            key=lambda m: m.fecha_inicio,
            reverse=True,
        )
    )
    vetos = [m for m in vigentes if m.tipo in VETAN]
    suspensiones = [m for m in vigentes if m.tipo in SUSPENDEN]
    if vetos:
        habilitacion, motivo = Habilitacion.VETADA, vetos[0].motivo
    elif suspensiones:
        habilitacion, motivo = Habilitacion.SUSPENDIDA, suspensiones[0].motivo
    else:
        habilitacion, motivo = Habilitacion.HABILITADA, ""

    return SituacionPersona(persona, habilitacion, motivo, abiertos, cerrados, vigentes)


def _resumir(caso: Caso) -> CasoResumido:
    return CasoResumido(caso.codigo, caso.estado, caso.gravedad)
