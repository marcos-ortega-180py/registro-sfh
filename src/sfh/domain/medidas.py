"""Medidas disciplinarias, cautelares y resoluciones.

Una medida puede venir de un caso del sistema o ser un antecedente histórico
cargado a mano (por ejemplo, una expulsión de hace diez años).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from .comun import nuevo_id, texto_requerido
from .errores import DatoInvalido
from .usuarios import Permiso, Usuario


class TipoMedida(StrEnum):
    LLAMADO_DE_ATENCION = "llamado_de_atencion"
    EXCLUSION_TEMPORAL_ACTIVIDADES = "exclusion_temporal_actividades"
    SUSPENSION_PREVENTIVA = "suspension_preventiva"  # medida cautelar mientras dura el caso
    SUSPENSION_TEMPORAL = "suspension_temporal"
    EXPULSION_GRUPO = "expulsion_grupo"
    EXPULSION_ASP = "expulsion_asp"  # la persona queda vetada de la ASP
    OTRA = "otra"


SUSPENDEN = frozenset({TipoMedida.SUSPENSION_PREVENTIVA, TipoMedida.SUSPENSION_TEMPORAL})
VETAN = frozenset({TipoMedida.EXPULSION_ASP})


class OrganoEmisor(StrEnum):
    CORTE_DE_HONOR_NACIONAL = "corte_de_honor_nacional"
    CORTE_DE_HONOR_GRUPO = "corte_de_honor_grupo"
    CONSEJO_NACIONAL = "consejo_nacional"
    COMITE_EJECUTIVO = "comite_ejecutivo"
    COMISION_NACIONAL_SFH = "comision_nacional_sfh"
    OTRO = "otro"


@dataclass(frozen=True)
class Revocacion:
    fecha: date
    motivo: str
    autor_id: uuid.UUID


@dataclass
class Medida:
    id: uuid.UUID
    persona_id: uuid.UUID
    tipo: TipoMedida
    motivo: str
    fecha_inicio: date
    registrada_por: uuid.UUID
    registrada_en: datetime
    fecha_fin: date | None = None
    caso_id: uuid.UUID | None = None
    resolucion_id: uuid.UUID | None = None
    revocacion: Revocacion | None = field(default=None)

    @classmethod
    def registrar(
        cls,
        *,
        persona_id: uuid.UUID,
        tipo: TipoMedida,
        motivo: str,
        fecha_inicio: date,
        autor: Usuario,
        ahora: datetime,
        fecha_fin: date | None = None,
        caso_id: uuid.UUID | None = None,
        resolucion_id: uuid.UUID | None = None,
    ) -> Medida:
        autor.exigir(Permiso.GESTIONAR_MEDIDAS)
        if fecha_fin and fecha_fin < fecha_inicio:
            raise DatoInvalido("La fecha de fin no puede ser anterior a la de inicio.")
        if tipo in VETAN and fecha_fin:
            raise DatoInvalido("Una expulsión de la ASP no tiene fecha de fin.")
        return cls(
            id=nuevo_id(),
            persona_id=persona_id,
            tipo=tipo,
            motivo=texto_requerido(motivo, "motivo", 5_000),
            fecha_inicio=fecha_inicio,
            registrada_por=autor.id,
            registrada_en=ahora,
            fecha_fin=fecha_fin,
            caso_id=caso_id,
            resolucion_id=resolucion_id,
        )

    def vigente_en(self, dia: date) -> bool:
        if self.revocacion and self.revocacion.fecha <= dia:
            return False
        if dia < self.fecha_inicio:
            return False
        return self.fecha_fin is None or dia <= self.fecha_fin

    def revocar(self, *, fecha: date, motivo: str, autor: Usuario) -> None:
        autor.exigir(Permiso.GESTIONAR_MEDIDAS)
        if self.revocacion:
            raise DatoInvalido("La medida ya fue revocada.")
        self.revocacion = Revocacion(fecha, texto_requerido(motivo, "motivo", 5_000), autor.id)


@dataclass
class Resolucion:
    """Resolución formal de un órgano de la ASP, con su documento respaldatorio."""

    id: uuid.UUID
    numero: str
    organo: OrganoEmisor
    fecha: date
    resumen: str
    registrada_por: uuid.UUID
    registrada_en: datetime
    caso_id: uuid.UUID | None = None
    adjunto_ids: list[uuid.UUID] = field(default_factory=list)

    @classmethod
    def registrar(
        cls,
        *,
        numero: str,
        organo: OrganoEmisor,
        fecha: date,
        resumen: str,
        autor: Usuario,
        ahora: datetime,
        caso_id: uuid.UUID | None = None,
    ) -> Resolucion:
        autor.exigir(Permiso.GESTIONAR_RESOLUCIONES)
        return cls(
            id=nuevo_id(),
            numero=texto_requerido(numero, "número", 60),
            organo=organo,
            fecha=fecha,
            resumen=texto_requerido(resumen, "resumen", 10_000),
            registrada_por=autor.id,
            registrada_en=ahora,
            caso_id=caso_id,
        )
