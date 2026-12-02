"""Casos de uso sobre personas y la consulta de antecedentes."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from sfh.domain.comun import Cedula, nuevo_id
from sfh.domain.errores import Duplicado, NoEncontrado
from sfh.domain.personas import Persona, RelacionConAsp
from sfh.domain.situacion import SituacionPersona, evaluar_situacion
from sfh.domain.usuarios import Permiso, Usuario

from ..comun import auditar
from ..contexto import Dependencias


@dataclass(frozen=True)
class DatosPersona:
    nombres: str
    apellidos: str
    cedula: str | None
    relacion: RelacionConAsp
    grupo_scout: str = ""
    fecha_nacimiento: date | None = None
    observaciones: str = ""


class RegistrarPersona:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, datos: DatosPersona) -> Persona:
        usuario.exigir(Permiso.GESTIONAR_PERSONAS)
        cedula = Cedula(datos.cedula) if datos.cedula else None
        with self.deps.transaccion:
            if cedula and self.deps.personas.por_cedula(cedula):
                raise Duplicado(f"Ya existe una persona con la cédula {cedula.formateada()}.")
            persona = Persona(
                id=nuevo_id(),
                nombres=datos.nombres,
                apellidos=datos.apellidos,
                cedula=cedula,
                relacion=datos.relacion,
                grupo_scout=(datos.grupo_scout or "").strip(),
                fecha_nacimiento=datos.fecha_nacimiento,
                observaciones=(datos.observaciones or "").strip(),
                registrada_en=self.deps.reloj.ahora(),
            )
            self.deps.personas.guardar(persona)
            auditar(self.deps, usuario, "registrar_persona", "persona", persona.id)
        return persona


class ConsultarSituacion:
    """Responde: ¿esta cédula tiene casos abiertos como denunciada o está vetada?

    Cada consulta queda en la auditoría, incluso las que no encuentran a nadie,
    para detectar búsquedas masivas.
    """

    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, usuario: Usuario, cedula: str) -> SituacionPersona:
        usuario.exigir(Permiso.CONSULTAR_SITUACION_PERSONA)
        buscada = Cedula(cedula)
        persona = self.deps.personas.por_cedula(buscada)
        auditar(
            self.deps,
            usuario,
            "consultar_situacion",
            "cedula",
            buscada.numero,
            encontrada="si" if persona else "no",
        )
        if persona is None:
            raise NoEncontrado("No hay registros para esa cédula.")
        return evaluar_situacion(
            persona,
            self.deps.casos.de_persona(persona.id),
            self.deps.medidas.de_persona(persona.id),
            self.deps.reloj.hoy(),
        )
