"""Casos de uso sobre medidas (suspensiones, expulsiones) y resoluciones."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date

from sfh.domain.errores import NoEncontrado
from sfh.domain.medidas import Medida, OrganoEmisor, Resolucion, TipoMedida
from sfh.domain.usuarios import Permiso, Usuario

from ..comun import auditar
from ..contexto import Dependencias


@dataclass(frozen=True)
class DatosMedida:
    persona_id: uuid.UUID
    tipo: TipoMedida
    motivo: str
    fecha_inicio: date
    fecha_fin: date | None = None
    caso_id: uuid.UUID | None = None
    resolucion_id: uuid.UUID | None = None


class RegistrarMedida:
    """Registra una medida nueva o un antecedente histórico."""

    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, datos: DatosMedida) -> Medida:
        usuario.exigir(Permiso.GESTIONAR_MEDIDAS)
        with self.deps.transaccion:
            if self.deps.personas.obtener(datos.persona_id) is None:
                raise NoEncontrado("Persona no encontrada.")
            if datos.caso_id and self.deps.casos.obtener(datos.caso_id) is None:
                raise NoEncontrado("Caso no encontrado.")
            medida = Medida.registrar(
                persona_id=datos.persona_id,
                tipo=datos.tipo,
                motivo=datos.motivo,
                fecha_inicio=datos.fecha_inicio,
                fecha_fin=datos.fecha_fin,
                caso_id=datos.caso_id,
                resolucion_id=datos.resolucion_id,
                autor=usuario,
                ahora=self.deps.reloj.ahora(),
            )
            self.deps.medidas.guardar(medida)
            auditar(
                self.deps,
                usuario,
                "registrar_medida",
                "persona",
                datos.persona_id,
                medida=str(medida.id),
                tipo=medida.tipo.value,
            )
        return medida


class RevocarMedida:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, medida_id: uuid.UUID, fecha: date, motivo: str) -> Medida:
        usuario.exigir(Permiso.GESTIONAR_MEDIDAS)
        with self.deps.transaccion:
            medida = self.deps.medidas.obtener(medida_id)
            if medida is None:
                raise NoEncontrado("Medida no encontrada.")
            medida.revocar(fecha=fecha, motivo=motivo, autor=usuario)
            self.deps.medidas.guardar(medida)
            auditar(self.deps, usuario, "revocar_medida", "medida", medida.id)
        return medida


@dataclass(frozen=True)
class DatosResolucion:
    numero: str
    organo: OrganoEmisor
    fecha: date
    resumen: str
    caso_id: uuid.UUID | None = None


class RegistrarResolucion:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, datos: DatosResolucion) -> Resolucion:
        usuario.exigir(Permiso.GESTIONAR_RESOLUCIONES)
        with self.deps.transaccion:
            resolucion = Resolucion.registrar(
                numero=datos.numero,
                organo=datos.organo,
                fecha=datos.fecha,
                resumen=datos.resumen,
                caso_id=datos.caso_id,
                autor=usuario,
                ahora=self.deps.reloj.ahora(),
            )
            self.deps.resoluciones.guardar(resolucion)
            auditar(self.deps, usuario, "registrar_resolucion", "resolucion", resolucion.id)
        return resolucion
