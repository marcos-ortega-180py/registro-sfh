"""Implementaciones en memoria de los puertos, para las pruebas.

Guardan y devuelven copias, igual que una base de datos real: modificar un
objeto sin llamar a ``guardar`` no cambia lo almacenado.
"""

from __future__ import annotations

import copy
import hashlib
import io
import uuid
from datetime import UTC, date, datetime

from sfh.application.contexto import Dependencias
from sfh.application.puertos import ArchivoGuardado, EventoAuditoria
from sfh.domain.casos import Caso
from sfh.domain.comun import Cedula
from sfh.domain.medidas import Medida, Resolucion
from sfh.domain.personas import Persona
from sfh.domain.usuarios import Permiso, Usuario


class _Memoria[T]:
    def __init__(self) -> None:
        self.datos: dict[uuid.UUID, T] = {}

    def obtener(self, id_: uuid.UUID) -> T | None:
        return copy.deepcopy(self.datos.get(id_))

    def guardar(self, obj: T) -> None:
        self.datos[obj.id] = copy.deepcopy(obj)  # type: ignore[attr-defined]


class CasosEnMemoria(_Memoria[Caso]):
    def de_persona(self, persona_id: uuid.UUID) -> list[Caso]:
        return [copy.deepcopy(c) for c in self.datos.values() if c.rol_de(persona_id)]

    def siguiente_codigo(self, anio: int) -> str:
        n = sum(1 for c in self.datos.values() if c.codigo.startswith(f"SFH-{anio}-")) + 1
        return f"SFH-{anio}-{n:04d}"


class PersonasEnMemoria(_Memoria[Persona]):
    def por_cedula(self, cedula: Cedula) -> Persona | None:
        return next((copy.deepcopy(p) for p in self.datos.values() if p.cedula == cedula), None)


class MedidasEnMemoria(_Memoria[Medida]):
    def de_persona(self, persona_id: uuid.UUID) -> list[Medida]:
        return [copy.deepcopy(m) for m in self.datos.values() if m.persona_id == persona_id]


class ResolucionesEnMemoria(_Memoria[Resolucion]):
    pass


class UsuariosEnMemoria(_Memoria[Usuario]):
    def por_correo(self, correo: str) -> Usuario | None:
        return next((copy.deepcopy(u) for u in self.datos.values() if u.correo == correo), None)

    def contar_activos_con_gestion_de_usuarios(self) -> int:
        return sum(1 for u in self.datos.values() if u.tiene(Permiso.GESTIONAR_USUARIOS))


class AlmacenEnMemoria:
    def __init__(self, tipo_detectado: str = "application/pdf") -> None:
        self.tipo_detectado = tipo_detectado
        self.archivos: dict[str, bytes] = {}

    def guardar(self, contenido: io.BufferedIOBase) -> ArchivoGuardado:
        datos = contenido.read()
        clave = uuid.uuid4().hex
        self.archivos[clave] = datos
        return ArchivoGuardado(
            clave, hashlib.sha256(datos).hexdigest(), len(datos), self.tipo_detectado
        )

    def abrir(self, clave: str) -> io.BytesIO:
        return io.BytesIO(self.archivos[clave])


class AuditoriaEnMemoria:
    def __init__(self) -> None:
        self.eventos: list[EventoAuditoria] = []

    def registrar(self, evento: EventoAuditoria) -> None:
        self.eventos.append(evento)

    @property
    def acciones(self) -> list[str]:
        return [e.accion for e in self.eventos]


class RelojFijo:
    def __init__(self, momento: datetime | None = None) -> None:
        self.momento = momento or datetime(2026, 12, 2, 12, 0, tzinfo=UTC)

    def ahora(self) -> datetime:
        return self.momento

    def hoy(self) -> date:
        return self.momento.date()


class TransaccionNula:
    def __enter__(self) -> TransaccionNula:
        return self

    def __exit__(self, *exc: object) -> None:
        return None


def dependencias_en_memoria() -> Dependencias:
    return Dependencias(
        casos=CasosEnMemoria(),
        personas=PersonasEnMemoria(),
        medidas=MedidasEnMemoria(),
        resoluciones=ResolucionesEnMemoria(),
        usuarios=UsuariosEnMemoria(),
        archivos=AlmacenEnMemoria(),
        auditoria=AuditoriaEnMemoria(),
        reloj=RelojFijo(),
        transaccion=TransaccionNula(),
    )
