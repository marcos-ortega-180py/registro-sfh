import io
from datetime import date

import pytest

from sfh.application.casos.casos_de_uso import (
    AdjuntarArchivo,
    AgregarParticipante,
    CambiarEstadoCaso,
    DatosNuevoCaso,
    DescargarAdjunto,
    RegistrarCaso,
    VerCaso,
)
from sfh.application.medidas.casos_de_uso import DatosMedida, RegistrarMedida
from sfh.application.personas.casos_de_uso import (
    ConsultarSituacion,
    DatosPersona,
    RegistrarPersona,
)
from sfh.application.usuarios.casos_de_uso import (
    CambiarRolOEstado,
    DarDeAltaUsuario,
    IdentificarUsuario,
)
from sfh.domain.casos import CanalRecepcion, EstadoCaso, Gravedad, RolEnCaso
from sfh.domain.comun import nuevo_id
from sfh.domain.errores import DatoInvalido, Duplicado, NoEncontrado, PermisoDenegado
from sfh.domain.medidas import TipoMedida
from sfh.domain.personas import RelacionConAsp
from sfh.domain.situacion import Habilitacion
from sfh.domain.usuarios import Rol

DATOS_CASO = DatosNuevoCaso(
    titulo="Acoso en evento nacional",
    descripcion="Detalle del reporte.",
    gravedad=Gravedad.GRAVE,
    canal=CanalRecepcion.FORMULARIO,
    fecha_recepcion=date(2026, 11, 30),
)


def _persona(deps, usuario, cedula="4567890"):
    return RegistrarPersona(deps)(
        usuario,
        DatosPersona("Ana", "Gómez", cedula, RelacionConAsp.DIRIGENTE),
    )


def test_registrar_caso_asigna_codigo_correlativo_y_audita(deps, coordinacion):
    primero = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    segundo = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    assert (primero.codigo, segundo.codigo) == ("SFH-2026-0001", "SFH-2026-0002")
    assert deps.auditoria.acciones == ["registrar_caso", "registrar_caso"]


def test_ver_caso_queda_auditado(deps, coordinacion):
    caso = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    VerCaso(deps)(coordinacion, caso.id)
    assert deps.auditoria.acciones[-1] == "ver_caso"


def test_un_id_inexistente_y_uno_sin_permiso_responden_igual(deps, coordinacion, admin_sistema):
    caso = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    with pytest.raises(NoEncontrado):
        VerCaso(deps)(coordinacion, nuevo_id())
    with pytest.raises(NoEncontrado):
        VerCaso(deps)(admin_sistema, caso.id)


def test_la_corte_cambia_estado_y_queda_guardado(deps, coordinacion, corte):
    caso = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    CambiarEstadoCaso(deps)(coordinacion, caso.id, EstadoCaso.EN_EVALUACION)
    CambiarEstadoCaso(deps)(corte, caso.id, EstadoCaso.EN_CORTE_DE_HONOR)
    assert deps.casos.obtener(caso.id).estado is EstadoCaso.EN_CORTE_DE_HONOR


def test_un_denunciado_necesita_cedula(deps, coordinacion):
    caso = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    sin_cedula = RegistrarPersona(deps)(
        coordinacion, DatosPersona("Niño", "X", None, RelacionConAsp.BENEFICIARIO)
    )
    AgregarParticipante(deps)(coordinacion, caso.id, sin_cedula.id, RolEnCaso.VICTIMA)
    with pytest.raises(DatoInvalido):
        AgregarParticipante(deps)(coordinacion, caso.id, sin_cedula.id, RolEnCaso.DENUNCIADO)


def test_no_hay_dos_personas_con_la_misma_cedula(deps, coordinacion):
    _persona(deps, coordinacion, "4.567.890")
    with pytest.raises(Duplicado):
        _persona(deps, coordinacion, "4567890")


def test_consulta_de_situacion_completa(deps, coordinacion, corte):
    persona = _persona(deps, coordinacion)
    caso = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    AgregarParticipante(deps)(coordinacion, caso.id, persona.id, RolEnCaso.DENUNCIADO)
    RegistrarMedida(deps)(
        coordinacion,
        DatosMedida(
            persona.id, TipoMedida.SUSPENSION_PREVENTIVA, "Medida cautelar", date(2026, 12, 1)
        ),
    )

    situacion = ConsultarSituacion(deps)(corte, "4.567.890")

    assert situacion.tiene_caso_abierto
    assert situacion.habilitacion is Habilitacion.SUSPENDIDA
    assert deps.auditoria.eventos[-1].accion == "consultar_situacion"


def test_consulta_sin_resultados_tambien_se_audita(deps, coordinacion):
    with pytest.raises(NoEncontrado):
        ConsultarSituacion(deps)(coordinacion, "9999999")
    assert deps.auditoria.eventos[-1].detalle == {"encontrada": "no"}


def test_adjuntar_y_descargar_archivo(deps, coordinacion, corte):
    caso = RegistrarCaso(deps)(coordinacion, DATOS_CASO)
    adjunto = AdjuntarArchivo(deps)(coordinacion, caso.id, io.BytesIO(b"%PDF-1.7"), "acta.pdf")
    _, contenido = DescargarAdjunto(deps)(corte, caso.id, adjunto.id)
    assert contenido.read() == b"%PDF-1.7"
    with pytest.raises(PermisoDenegado):
        AdjuntarArchivo(deps)(corte, caso.id, io.BytesIO(b"x"), "x.pdf")


def test_solo_entran_cuentas_dadas_de_alta(deps, coordinacion):
    deps.usuarios.guardar(coordinacion)
    DarDeAltaUsuario(deps)(coordinacion, "corte@scouts.org.py", "Corte", Rol.CORTE_DE_HONOR)
    assert IdentificarUsuario(deps)("CORTE@scouts.org.py").rol is Rol.CORTE_DE_HONOR
    with pytest.raises(PermisoDenegado):
        IdentificarUsuario(deps)("desconocido@scouts.org.py")


def test_no_se_puede_dejar_el_sistema_sin_quien_gestione_usuarios(deps, coordinacion):
    deps.usuarios.guardar(coordinacion)
    with pytest.raises(DatoInvalido):
        CambiarRolOEstado(deps)(coordinacion, coordinacion.id, activo=False)
    otro = DarDeAltaUsuario(deps)(
        coordinacion, "comision@scouts.org.py", "Comisión", Rol.COMISION_NACIONAL_SFH
    )
    CambiarRolOEstado(deps)(otro, coordinacion.id, activo=False)
    assert not deps.usuarios.obtener(coordinacion.id).activo
