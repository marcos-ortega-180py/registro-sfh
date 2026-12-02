import pytest

from sfh.domain.comun import Cedula, UrlSegura
from sfh.domain.errores import DatoInvalido, PermisoDenegado
from sfh.domain.usuarios import Permiso, Rol

from ..conftest import crear_usuario


@pytest.mark.parametrize("entrada", ["1.234.567", "1234567", " 1 234 567 ", "1-234-567"])
def test_la_cedula_se_normaliza(entrada):
    assert Cedula(entrada) == Cedula("1234567")
    assert Cedula(entrada).formateada() == "1.234.567"


@pytest.mark.parametrize("entrada", ["", "12", "abc1234", "12345678901", "1234567'; DROP"])
def test_cedulas_invalidas(entrada):
    with pytest.raises(DatoInvalido):
        Cedula(entrada)


@pytest.mark.parametrize("url", ["javascript:alert(1)", "ftp://x.com/a", "https://", "data:text"])
def test_urls_peligrosas_se_rechazan(url):
    with pytest.raises(DatoInvalido):
        UrlSegura(url)


@pytest.mark.parametrize(
    "rol",
    [Rol.COORDINACION_NACIONAL_SFH, Rol.COMISION_NACIONAL_SFH, Rol.JEFATURA_SCOUT_NACIONAL],
)
def test_los_roles_nacionales_tienen_todos_los_permisos(rol):
    usuario = crear_usuario(rol)
    assert all(usuario.tiene(p) for p in Permiso)


def test_la_corte_tiene_permisos_limitados():
    corte = crear_usuario(Rol.CORTE_DE_HONOR)
    assert corte.tiene(Permiso.AGREGAR_NOTA)
    assert corte.tiene(Permiso.CAMBIAR_ESTADO_CASO)
    assert not corte.tiene(Permiso.EDITAR_CASO)
    assert not corte.tiene(Permiso.GESTIONAR_MEDIDAS)
    assert not corte.tiene(Permiso.GESTIONAR_USUARIOS)


def test_la_administracion_tecnica_no_ve_casos():
    admin = crear_usuario(Rol.ADMINISTRACION_SISTEMA)
    assert admin.tiene(Permiso.GESTIONAR_USUARIOS)
    assert not admin.tiene(Permiso.VER_CASOS)
    assert not admin.tiene(Permiso.CONSULTAR_SITUACION_PERSONA)


def test_una_cuenta_inactiva_no_tiene_permisos():
    usuario = crear_usuario(Rol.COORDINACION_NACIONAL_SFH)
    usuario.activo = False
    with pytest.raises(PermisoDenegado):
        usuario.exigir(Permiso.VER_CASOS)


def test_el_correo_se_guarda_en_minusculas():
    usuario = crear_usuario(Rol.CORTE_DE_HONOR, correo="Corte@Scouts.org.py")
    assert usuario.correo == "corte@scouts.org.py"
