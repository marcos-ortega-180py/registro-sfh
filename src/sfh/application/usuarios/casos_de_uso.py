"""Alta de usuarios, asignación de roles e inicio de sesión."""

from __future__ import annotations

import uuid

from sfh.domain.comun import nuevo_id
from sfh.domain.errores import DatoInvalido, Duplicado, NoEncontrado, PermisoDenegado
from sfh.domain.usuarios import Permiso, Rol, Usuario

from ..comun import auditar
from ..contexto import Dependencias


class IdentificarUsuario:
    """Se llama después de que Microsoft Entra ID confirma la identidad.

    Solo entran cuentas dadas de alta y activas. Una cuenta institucional
    válida que no está en el sistema no recibe ningún acceso.
    """

    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, correo_verificado: str) -> Usuario:
        usuario = self.deps.usuarios.por_correo(correo_verificado.strip().lower())
        if usuario is None or not usuario.activo:
            raise PermisoDenegado("Tu cuenta no tiene acceso a este sistema.")
        auditar(self.deps, usuario, "inicio_sesion", "usuario", usuario.id)
        return usuario


class DarDeAltaUsuario:
    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(self, admin: Usuario, correo: str, nombre: str, rol: Rol) -> Usuario:
        admin.exigir(Permiso.GESTIONAR_USUARIOS)
        with self.deps.transaccion:
            if self.deps.usuarios.por_correo(correo.strip().lower()):
                raise Duplicado("Ya existe un usuario con ese correo.")
            usuario = Usuario(id=nuevo_id(), correo=correo, nombre=nombre, rol=rol)
            self.deps.usuarios.guardar(usuario)
            auditar(self.deps, admin, "alta_usuario", "usuario", usuario.id, rol=rol.value)
        return usuario


class CambiarRolOEstado:
    """Cambia el rol o activa/desactiva una cuenta.

    Nunca deja al sistema sin al menos una cuenta activa capaz de gestionar
    usuarios, para que no quede inaccesible después de un cambio de autoridades.
    """

    def __init__(self, deps: Dependencias) -> None:
        self.deps = deps

    def __call__(
        self,
        admin: Usuario,
        usuario_id: uuid.UUID,
        *,
        rol: Rol | None = None,
        activo: bool | None = None,
    ) -> Usuario:
        admin.exigir(Permiso.GESTIONAR_USUARIOS)
        with self.deps.transaccion:
            usuario = self.deps.usuarios.obtener(usuario_id)
            if usuario is None:
                raise NoEncontrado("Usuario no encontrado.")
            gestionaba = usuario.tiene(Permiso.GESTIONAR_USUARIOS)
            if rol is not None:
                usuario.rol = rol
            if activo is not None:
                usuario.activo = activo
            pierde_gestion = gestionaba and not usuario.tiene(Permiso.GESTIONAR_USUARIOS)
            if pierde_gestion and self.deps.usuarios.contar_activos_con_gestion_de_usuarios() <= 1:
                raise DatoInvalido("Debe quedar al menos una cuenta activa que gestione usuarios.")
            self.deps.usuarios.guardar(usuario)
            auditar(
                self.deps,
                admin,
                "modificar_usuario",
                "usuario",
                usuario.id,
                rol=usuario.rol.value,
                activo=str(usuario.activo),
            )
        return usuario
