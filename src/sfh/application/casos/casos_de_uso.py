"""Casos de uso sobre casos SFH."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date
from typing import BinaryIO

from sfh.domain.casos import (
    Adjunto,
    CanalRecepcion,
    Caso,
    EstadoCaso,
    Gravedad,
    RolEnCaso,
)
from sfh.domain.comun import nuevo_id
from sfh.domain.errores import DatoInvalido, NoEncontrado
from sfh.domain.usuarios import Permiso, Usuario

from ..comun import auditar, cargar_caso
from ..contexto import Dependencias


@dataclass(frozen=True)
class DatosNuevoCaso:
    titulo: str
    descripcion: str
    gravedad: Gravedad
    canal: CanalRecepcion
    fecha_recepcion: date
    fecha_hechos: date | None = None
    lugar: str = ""
    es_historico: bool = False
    estado_inicial: EstadoCaso | None = None
    codigo_historico: str = ""  # para respetar la numeración de casos migrados


class RegistrarCaso:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, datos: DatosNuevoCaso) -> Caso:
        usuario.exigir(Permiso.REGISTRAR_CASO)
        with self.deps.transaccion:
            codigo = (
                datos.codigo_historico.strip()
                if datos.es_historico and datos.codigo_historico.strip()
                else self.deps.casos.siguiente_codigo(datos.fecha_recepcion.year)
            )
            caso = Caso.registrar(
                codigo=codigo,
                titulo=datos.titulo,
                descripcion=datos.descripcion,
                gravedad=datos.gravedad,
                canal=datos.canal,
                fecha_recepcion=datos.fecha_recepcion,
                fecha_hechos=datos.fecha_hechos,
                lugar=datos.lugar,
                es_historico=datos.es_historico,
                estado_inicial=datos.estado_inicial,
                autor=usuario,
                ahora=self.deps.reloj.ahora(),
            )
            self.deps.casos.guardar(caso)
            auditar(self.deps, usuario, "registrar_caso", "caso", caso.id, codigo=caso.codigo)
        return caso


class VerCaso:
    """Abre la ficha de un caso. Cada lectura queda en la auditoría."""

    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, caso_id: uuid.UUID) -> Caso:
        caso = cargar_caso(self.deps, caso_id, usuario)
        auditar(self.deps, usuario, "ver_caso", "caso", caso.id)
        return caso


class CambiarEstadoCaso:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(
        self, usuario: Usuario, caso_id: uuid.UUID, nuevo: EstadoCaso, motivo: str = ""
    ) -> Caso:
        with self.deps.transaccion:
            caso = cargar_caso(self.deps, caso_id, usuario)
            anterior = caso.estado
            caso.cambiar_estado(nuevo, autor=usuario, ahora=self.deps.reloj.ahora(), motivo=motivo)
            self.deps.casos.guardar(caso)
            auditar(
                self.deps,
                usuario,
                "cambiar_estado",
                "caso",
                caso.id,
                desde=anterior.value,
                hacia=nuevo.value,
            )
        return caso


class AgregarNota:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, caso_id: uuid.UUID, texto: str) -> Caso:
        with self.deps.transaccion:
            caso = cargar_caso(self.deps, caso_id, usuario)
            nota = caso.agregar_nota(texto, autor=usuario, ahora=self.deps.reloj.ahora())
            self.deps.casos.guardar(caso)
            auditar(self.deps, usuario, "agregar_nota", "caso", caso.id, nota=str(nota.id))
        return caso


class AgregarParticipante:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(
        self,
        usuario: Usuario,
        caso_id: uuid.UUID,
        persona_id: uuid.UUID,
        rol: RolEnCaso,
        detalle: str = "",
    ) -> Caso:
        with self.deps.transaccion:
            caso = cargar_caso(self.deps, caso_id, usuario)
            persona = self.deps.personas.obtener(persona_id)
            if persona is None:
                raise NoEncontrado("Persona no encontrada.")
            if rol is RolEnCaso.DENUNCIADO and persona.cedula is None:
                raise DatoInvalido("Para registrar a una persona denunciada se necesita su cédula.")
            caso.agregar_participante(persona.id, rol, autor=usuario, detalle=detalle)
            self.deps.casos.guardar(caso)
            auditar(
                self.deps,
                usuario,
                "agregar_participante",
                "caso",
                caso.id,
                persona=str(persona.id),
                rol=rol.value,
            )
        return caso


class AgregarEnlace:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, caso_id: uuid.UUID, url: str, descripcion: str) -> Caso:
        with self.deps.transaccion:
            caso = cargar_caso(self.deps, caso_id, usuario)
            enlace = caso.agregar_enlace(
                url, descripcion, autor=usuario, ahora=self.deps.reloj.ahora()
            )
            self.deps.casos.guardar(caso)
            auditar(self.deps, usuario, "agregar_enlace", "caso", caso.id, enlace=str(enlace.id))
        return caso


class AdjuntarArchivo:
    """Guarda un archivo y lo asocia al caso.

    El tipo de archivo se toma del contenido real (lo detecta el almacén), no
    del nombre ni de lo que declara el navegador.
    """

    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(
        self,
        usuario: Usuario,
        caso_id: uuid.UUID,
        contenido: BinaryIO,
        nombre_original: str,
        descripcion: str = "",
    ) -> Adjunto:
        usuario.exigir(Permiso.GESTIONAR_ADJUNTOS)
        with self.deps.transaccion:
            caso = cargar_caso(self.deps, caso_id, usuario)
            guardado = self.deps.archivos.guardar(contenido)
            adjunto = Adjunto(
                id=nuevo_id(),
                nombre_original=(nombre_original or "archivo").strip()[:255],
                tipo_contenido=guardado.tipo_detectado,
                tamano_bytes=guardado.tamano_bytes,
                sha256=guardado.sha256,
                clave_almacen=guardado.clave,
                descripcion=(descripcion or "").strip(),
                subido_por=usuario.id,
                subido_en=self.deps.reloj.ahora(),
            )
            caso.agregar_adjunto(adjunto, autor=usuario)
            self.deps.casos.guardar(caso)
            auditar(
                self.deps, usuario, "adjuntar_archivo", "caso", caso.id, adjunto=str(adjunto.id)
            )
        return adjunto


class DescargarAdjunto:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(
        self, usuario: Usuario, caso_id: uuid.UUID, adjunto_id: uuid.UUID
    ) -> tuple[Adjunto, BinaryIO]:
        caso = cargar_caso(self.deps, caso_id, usuario)
        adjunto = next((a for a in caso.adjuntos if a.id == adjunto_id), None)
        if adjunto is None:
            raise NoEncontrado("Archivo no encontrado.")
        auditar(self.deps, usuario, "descargar_adjunto", "caso", caso.id, adjunto=str(adjunto.id))
        return adjunto, self.deps.archivos.abrir(adjunto.clave_almacen)
