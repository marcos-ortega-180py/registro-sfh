"""El caso A Salvo del Peligro y todo lo que cuelga de él.

Reglas tomadas del Procedimiento de Gestión de Casos (ASP_POL_010):
- Gravedad: leve, moderado, grave y delito contra las leyes nacionales.
- Flujo: recepción, evaluación, gestión (actores, decisión, implementación),
  derivación a la Corte de Honor y cierre con documentación.
- El registro es confidencial y permanente: nada se borra; se anula con motivo.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from .comun import UrlSegura, nuevo_id, texto_requerido
from .errores import DatoInvalido, Duplicado, PermisoDenegado, TransicionInvalida
from .usuarios import Permiso, Rol, Usuario


class Gravedad(StrEnum):
    LEVE = "leve"
    MODERADO = "moderado"
    GRAVE = "grave"
    DELITO = "delito"  # atenta contra las leyes nacionales: se denuncia a las autoridades


class CanalRecepcion(StrEnum):
    CORREO = "correo"
    FORMULARIO = "formulario"
    TELEFONO = "telefono"
    PRESENCIAL = "presencial"
    EVENTO = "evento"
    OTRO = "otro"


class EstadoCaso(StrEnum):
    RECIBIDO = "recibido"
    EN_EVALUACION = "en_evaluacion"
    EN_GESTION = "en_gestion"
    EN_CORTE_DE_HONOR = "en_corte_de_honor"
    FINALIZADO = "finalizado"
    DESESTIMADO = "desestimado"


ESTADOS_ABIERTOS = frozenset(
    {
        EstadoCaso.RECIBIDO,
        EstadoCaso.EN_EVALUACION,
        EstadoCaso.EN_GESTION,
        EstadoCaso.EN_CORTE_DE_HONOR,
    }
)

TRANSICIONES: dict[EstadoCaso, frozenset[EstadoCaso]] = {
    EstadoCaso.RECIBIDO: frozenset({EstadoCaso.EN_EVALUACION, EstadoCaso.DESESTIMADO}),
    EstadoCaso.EN_EVALUACION: frozenset(
        {
            EstadoCaso.EN_GESTION,
            EstadoCaso.EN_CORTE_DE_HONOR,
            EstadoCaso.FINALIZADO,
            EstadoCaso.DESESTIMADO,
        }
    ),
    EstadoCaso.EN_GESTION: frozenset({EstadoCaso.EN_CORTE_DE_HONOR, EstadoCaso.FINALIZADO}),
    EstadoCaso.EN_CORTE_DE_HONOR: frozenset({EstadoCaso.EN_GESTION, EstadoCaso.FINALIZADO}),
    # Reaperturas: exigen motivo.
    EstadoCaso.FINALIZADO: frozenset({EstadoCaso.EN_GESTION}),
    EstadoCaso.DESESTIMADO: frozenset({EstadoCaso.EN_EVALUACION}),
}

ESTADOS_PERMITIDOS_CORTE = frozenset({EstadoCaso.EN_CORTE_DE_HONOR, EstadoCaso.FINALIZADO})
_ESTADOS_CERRADOS = frozenset(EstadoCaso) - ESTADOS_ABIERTOS


class RolEnCaso(StrEnum):
    VICTIMA = "victima"
    DENUNCIADO = "denunciado"
    DENUNCIANTE = "denunciante"
    TESTIGO = "testigo"
    OTRO = "otro"


@dataclass(frozen=True)
class Participacion:
    persona_id: uuid.UUID
    rol: RolEnCaso
    detalle: str = ""


@dataclass(frozen=True)
class Nota:
    id: uuid.UUID
    autor_id: uuid.UUID
    texto: str
    creada_en: datetime


@dataclass(frozen=True)
class CambioEstado:
    desde: EstadoCaso | None
    hacia: EstadoCaso
    autor_id: uuid.UUID
    momento: datetime
    motivo: str = ""


@dataclass(frozen=True)
class Enlace:
    """Enlace a un documento o video externo, normalmente en OneDrive.

    El sistema solo guarda la dirección. Quién puede abrirla se controla en
    OneDrive con las cuentas institucionales.
    """

    id: uuid.UUID
    url: UrlSegura
    descripcion: str
    agregado_por: uuid.UUID
    agregado_en: datetime


TAMANO_MAXIMO_ADJUNTO = 50 * 1024 * 1024  # 50 MB; los videos van como enlace
TIPOS_ADJUNTO_PERMITIDOS = frozenset(
    {
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "message/rfc822",
        "application/vnd.ms-outlook",
        "text/plain",
        "image/jpeg",
        "image/png",
        "audio/mpeg",
        "audio/mp4",
    }
)


@dataclass(frozen=True)
class Adjunto:
    """Archivo guardado por el sistema. ``clave_almacen`` es un nombre aleatorio."""

    id: uuid.UUID
    nombre_original: str
    tipo_contenido: str
    tamano_bytes: int
    sha256: str
    clave_almacen: str
    descripcion: str
    subido_por: uuid.UUID
    subido_en: datetime

    def __post_init__(self) -> None:
        if self.tipo_contenido not in TIPOS_ADJUNTO_PERMITIDOS:
            raise DatoInvalido(f"Tipo de archivo no permitido: {self.tipo_contenido}.")
        if not 0 < self.tamano_bytes <= TAMANO_MAXIMO_ADJUNTO:
            raise DatoInvalido("El archivo está vacío o supera los 50 MB.")


@dataclass
class Caso:
    id: uuid.UUID
    codigo: str
    titulo: str
    descripcion: str
    gravedad: Gravedad
    canal: CanalRecepcion
    fecha_recepcion: date
    estado: EstadoCaso
    registrado_por: uuid.UUID
    registrado_en: datetime
    fecha_hechos: date | None = None
    lugar: str = ""
    es_historico: bool = False
    denunciado_a_autoridades: bool = False
    participaciones: list[Participacion] = field(default_factory=list)
    notas: list[Nota] = field(default_factory=list)
    historial: list[CambioEstado] = field(default_factory=list)
    adjuntos: list[Adjunto] = field(default_factory=list)
    enlaces: list[Enlace] = field(default_factory=list)

    # ---- Creación -------------------------------------------------------

    @classmethod
    def registrar(
        cls,
        *,
        codigo: str,
        titulo: str,
        descripcion: str,
        gravedad: Gravedad,
        canal: CanalRecepcion,
        fecha_recepcion: date,
        autor: Usuario,
        ahora: datetime,
        fecha_hechos: date | None = None,
        lugar: str = "",
        es_historico: bool = False,
        estado_inicial: EstadoCaso | None = None,
    ) -> Caso:
        """Registra un caso nuevo.

        Un caso nuevo empieza en "Recibido". Un caso histórico (cargado desde
        archivos anteriores al sistema) puede empezar en cualquier estado.
        """
        autor.exigir(Permiso.REGISTRAR_CASO)
        if fecha_hechos and fecha_hechos > fecha_recepcion:
            raise DatoInvalido("La fecha de los hechos no puede ser posterior a la de recepción.")
        if estado_inicial and estado_inicial is not EstadoCaso.RECIBIDO and not es_historico:
            raise DatoInvalido("Solo un caso histórico puede registrarse en otro estado.")
        estado = estado_inicial or EstadoCaso.RECIBIDO
        caso = cls(
            id=nuevo_id(),
            codigo=texto_requerido(codigo, "código", 30),
            titulo=texto_requerido(titulo, "título", 200),
            descripcion=texto_requerido(descripcion, "descripción", 50_000),
            gravedad=gravedad,
            canal=canal,
            fecha_recepcion=fecha_recepcion,
            estado=estado,
            registrado_por=autor.id,
            registrado_en=ahora,
            fecha_hechos=fecha_hechos,
            lugar=(lugar or "").strip(),
            es_historico=es_historico,
            denunciado_a_autoridades=False,
        )
        motivo = "Carga de caso histórico" if es_historico else "Registro del caso"
        caso.historial.append(CambioEstado(None, estado, autor.id, ahora, motivo))
        return caso

    # ---- Consultas ------------------------------------------------------

    @property
    def abierto(self) -> bool:
        return self.estado in ESTADOS_ABIERTOS

    def rol_de(self, persona_id: uuid.UUID) -> set[RolEnCaso]:
        return {p.rol for p in self.participaciones if p.persona_id == persona_id}

    # ---- Comportamiento -------------------------------------------------

    def cambiar_estado(
        self, nuevo: EstadoCaso, *, autor: Usuario, ahora: datetime, motivo: str = ""
    ) -> None:
        autor.exigir(Permiso.CAMBIAR_ESTADO_CASO)
        if autor.rol is Rol.CORTE_DE_HONOR and nuevo not in ESTADOS_PERMITIDOS_CORTE:
            raise PermisoDenegado(
                "La Corte de Honor solo puede pasar casos a 'En Corte de Honor' o 'Finalizado'."
            )
        if nuevo is self.estado:
            raise TransicionInvalida("El caso ya está en ese estado.")
        if nuevo not in TRANSICIONES[self.estado]:
            raise TransicionInvalida(f"No se puede pasar de '{self.estado}' a '{nuevo}'.")
        motivo = (motivo or "").strip()
        requiere_motivo = self.estado in _ESTADOS_CERRADOS or nuevo is EstadoCaso.DESESTIMADO
        if requiere_motivo and not motivo:
            raise DatoInvalido("Reabrir o desestimar un caso exige indicar el motivo.")
        self.historial.append(CambioEstado(self.estado, nuevo, autor.id, ahora, motivo))
        self.estado = nuevo

    def agregar_nota(self, texto: str, *, autor: Usuario, ahora: datetime) -> Nota:
        autor.exigir(Permiso.AGREGAR_NOTA)
        nota = Nota(nuevo_id(), autor.id, texto_requerido(texto, "nota", 20_000), ahora)
        self.notas.append(nota)
        return nota

    def agregar_participante(
        self, persona_id: uuid.UUID, rol: RolEnCaso, *, autor: Usuario, detalle: str = ""
    ) -> None:
        autor.exigir(Permiso.EDITAR_CASO)
        if rol in self.rol_de(persona_id):
            raise Duplicado("La persona ya figura en el caso con ese rol.")
        self.participaciones.append(Participacion(persona_id, rol, (detalle or "").strip()))

    def marcar_denunciado_a_autoridades(self, *, autor: Usuario) -> None:
        autor.exigir(Permiso.EDITAR_CASO)
        self.denunciado_a_autoridades = True

    def agregar_enlace(
        self, url: str, descripcion: str, *, autor: Usuario, ahora: datetime
    ) -> Enlace:
        autor.exigir(Permiso.GESTIONAR_ADJUNTOS)
        enlace = Enlace(
            nuevo_id(),
            UrlSegura(url),
            texto_requerido(descripcion, "descripción", 500),
            autor.id,
            ahora,
        )
        self.enlaces.append(enlace)
        return enlace

    def agregar_adjunto(self, adjunto: Adjunto, *, autor: Usuario) -> None:
        autor.exigir(Permiso.GESTIONAR_ADJUNTOS)
        if any(a.sha256 == adjunto.sha256 for a in self.adjuntos):
            raise Duplicado("Ese archivo ya está adjunto al caso.")
        self.adjuntos.append(adjunto)
