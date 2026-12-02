from datetime import date

import pytest

from sfh.domain.casos import EstadoCaso, RolEnCaso
from sfh.domain.comun import Cedula, nuevo_id
from sfh.domain.errores import DatoInvalido
from sfh.domain.medidas import Medida, TipoMedida
from sfh.domain.personas import Persona, RelacionConAsp
from sfh.domain.situacion import Habilitacion, evaluar_situacion

from ..conftest import AHORA, nuevo_caso

HOY = date(2026, 12, 2)


def _persona() -> Persona:
    return Persona(
        id=nuevo_id(),
        nombres="Juan",
        apellidos="Pérez",
        cedula=Cedula("1234567"),
        relacion=RelacionConAsp.DIRIGENTE,
    )


def _medida(autor, persona, tipo, inicio, fin=None):
    return Medida.registrar(
        persona_id=persona.id,
        tipo=tipo,
        motivo=f"Motivo {tipo}",
        fecha_inicio=inicio,
        fecha_fin=fin,
        autor=autor,
        ahora=AHORA,
    )


def test_persona_sin_antecedentes_esta_habilitada(coordinacion):
    situacion = evaluar_situacion(_persona(), [], [], HOY)
    assert situacion.habilitacion is Habilitacion.HABILITADA
    assert not situacion.tiene_caso_abierto


def test_solo_cuentan_los_casos_como_denunciado(coordinacion):
    persona = _persona()
    como_victima = nuevo_caso(coordinacion)
    como_victima.agregar_participante(persona.id, RolEnCaso.VICTIMA, autor=coordinacion)
    como_denunciado = nuevo_caso(coordinacion, codigo="SFH-2026-0002")
    como_denunciado.agregar_participante(persona.id, RolEnCaso.DENUNCIADO, autor=coordinacion)

    situacion = evaluar_situacion(persona, [como_victima, como_denunciado], [], HOY)

    assert [c.codigo for c in situacion.casos_abiertos] == ["SFH-2026-0002"]


def test_casos_cerrados_se_separan(coordinacion):
    persona = _persona()
    caso = nuevo_caso(coordinacion, es_historico=True, estado_inicial=EstadoCaso.FINALIZADO)
    caso.agregar_participante(persona.id, RolEnCaso.DENUNCIADO, autor=coordinacion)
    situacion = evaluar_situacion(persona, [caso], [], HOY)
    assert not situacion.tiene_caso_abierto
    assert len(situacion.casos_cerrados) == 1


def test_expulsion_veta_aunque_sea_antigua(coordinacion):
    persona = _persona()
    expulsion = _medida(coordinacion, persona, TipoMedida.EXPULSION_ASP, date(2015, 3, 1))
    situacion = evaluar_situacion(persona, [], [expulsion], HOY)
    assert situacion.habilitacion is Habilitacion.VETADA
    assert situacion.motivo == expulsion.motivo


def test_suspension_vencida_no_cuenta(coordinacion):
    persona = _persona()
    vencida = _medida(
        coordinacion, persona, TipoMedida.SUSPENSION_TEMPORAL, date(2025, 1, 1), date(2025, 6, 30)
    )
    assert evaluar_situacion(persona, [], [vencida], HOY).habilitacion is Habilitacion.HABILITADA


def test_suspension_vigente_suspende(coordinacion):
    persona = _persona()
    vigente = _medida(coordinacion, persona, TipoMedida.SUSPENSION_PREVENTIVA, date(2026, 11, 1))
    assert evaluar_situacion(persona, [], [vigente], HOY).habilitacion is Habilitacion.SUSPENDIDA


def test_una_medida_revocada_deja_de_valer(coordinacion):
    persona = _persona()
    expulsion = _medida(coordinacion, persona, TipoMedida.EXPULSION_ASP, date(2020, 1, 1))
    expulsion.revocar(fecha=date(2026, 1, 1), motivo="Revisión de la Corte", autor=coordinacion)
    assert evaluar_situacion(persona, [], [expulsion], HOY).habilitacion is Habilitacion.HABILITADA


def test_la_expulsion_no_tiene_fecha_de_fin(coordinacion):
    persona = _persona()
    with pytest.raises(DatoInvalido):
        _medida(coordinacion, persona, TipoMedida.EXPULSION_ASP, date(2020, 1, 1), date(2021, 1, 1))
