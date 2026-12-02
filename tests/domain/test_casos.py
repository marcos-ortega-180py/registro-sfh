from datetime import date

import pytest

from sfh.domain.casos import EstadoCaso, RolEnCaso
from sfh.domain.comun import nuevo_id
from sfh.domain.errores import DatoInvalido, Duplicado, PermisoDenegado, TransicionInvalida

from ..conftest import AHORA, nuevo_caso


def test_un_caso_nuevo_empieza_recibido_y_abierto(coordinacion):
    caso = nuevo_caso(coordinacion)
    assert caso.estado is EstadoCaso.RECIBIDO
    assert caso.abierto
    assert caso.historial[0].hacia is EstadoCaso.RECIBIDO


def test_un_caso_no_historico_no_puede_empezar_finalizado(coordinacion):
    with pytest.raises(DatoInvalido):
        nuevo_caso(coordinacion, estado_inicial=EstadoCaso.FINALIZADO)


def test_un_caso_historico_puede_cargarse_finalizado(coordinacion):
    caso = nuevo_caso(coordinacion, es_historico=True, estado_inicial=EstadoCaso.FINALIZADO)
    assert caso.estado is EstadoCaso.FINALIZADO
    assert not caso.abierto


def test_la_fecha_de_los_hechos_no_puede_ser_posterior_a_la_recepcion(coordinacion):
    with pytest.raises(DatoInvalido):
        nuevo_caso(coordinacion, fecha_hechos=date(2026, 12, 1))


def test_la_corte_no_puede_registrar_casos(corte):
    with pytest.raises(PermisoDenegado):
        nuevo_caso(corte)


def test_flujo_completo_de_estados(coordinacion, corte):
    caso = nuevo_caso(coordinacion)
    caso.cambiar_estado(EstadoCaso.EN_EVALUACION, autor=coordinacion, ahora=AHORA)
    caso.cambiar_estado(EstadoCaso.EN_GESTION, autor=coordinacion, ahora=AHORA)
    caso.cambiar_estado(EstadoCaso.EN_CORTE_DE_HONOR, autor=corte, ahora=AHORA)
    caso.cambiar_estado(EstadoCaso.FINALIZADO, autor=corte, ahora=AHORA)
    assert [c.hacia for c in caso.historial] == [
        EstadoCaso.RECIBIDO,
        EstadoCaso.EN_EVALUACION,
        EstadoCaso.EN_GESTION,
        EstadoCaso.EN_CORTE_DE_HONOR,
        EstadoCaso.FINALIZADO,
    ]
    assert not caso.abierto


def test_no_se_puede_saltar_de_recibido_a_finalizado(coordinacion):
    caso = nuevo_caso(coordinacion)
    with pytest.raises(TransicionInvalida):
        caso.cambiar_estado(EstadoCaso.FINALIZADO, autor=coordinacion, ahora=AHORA)


def test_la_corte_solo_mueve_a_sus_dos_estados(coordinacion, corte):
    caso = nuevo_caso(coordinacion)
    with pytest.raises(PermisoDenegado):
        caso.cambiar_estado(EstadoCaso.EN_EVALUACION, autor=corte, ahora=AHORA)


def test_reabrir_exige_motivo(coordinacion):
    caso = nuevo_caso(coordinacion, es_historico=True, estado_inicial=EstadoCaso.FINALIZADO)
    with pytest.raises(DatoInvalido):
        caso.cambiar_estado(EstadoCaso.EN_GESTION, autor=coordinacion, ahora=AHORA)
    caso.cambiar_estado(
        EstadoCaso.EN_GESTION, autor=coordinacion, ahora=AHORA, motivo="Nueva denuncia"
    )
    assert caso.abierto


def test_desestimar_exige_motivo(coordinacion):
    caso = nuevo_caso(coordinacion)
    with pytest.raises(DatoInvalido):
        caso.cambiar_estado(EstadoCaso.DESESTIMADO, autor=coordinacion, ahora=AHORA)


def test_la_corte_puede_agregar_notas_pero_no_participantes(coordinacion, corte):
    caso = nuevo_caso(coordinacion)
    caso.agregar_nota("Se citó a las partes.", autor=corte, ahora=AHORA)
    assert len(caso.notas) == 1
    with pytest.raises(PermisoDenegado):
        caso.agregar_participante(nuevo_id(), RolEnCaso.TESTIGO, autor=corte)


def test_no_se_duplica_una_participacion(coordinacion):
    caso = nuevo_caso(coordinacion)
    persona = nuevo_id()
    caso.agregar_participante(persona, RolEnCaso.DENUNCIADO, autor=coordinacion)
    with pytest.raises(Duplicado):
        caso.agregar_participante(persona, RolEnCaso.DENUNCIADO, autor=coordinacion)


def test_los_enlaces_deben_ser_https(coordinacion):
    caso = nuevo_caso(coordinacion)
    with pytest.raises(DatoInvalido):
        caso.agregar_enlace("http://ejemplo.com/v", "Video", autor=coordinacion, ahora=AHORA)
    enlace = caso.agregar_enlace(
        "https://scoutspy.sharepoint.com/:v:/r/video.mp4",
        "Video de la entrevista",
        autor=coordinacion,
        ahora=AHORA,
    )
    assert enlace.url.es_onedrive
