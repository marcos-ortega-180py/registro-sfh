"""Errores del dominio.

Todas las reglas de negocio que fallan lanzan una subclase de ``ErrorDominio``.
Las capas externas los traducen a respuestas HTTP o mensajes para el usuario.
"""


class ErrorDominio(Exception):
    """Base de todos los errores de negocio."""


class DatoInvalido(ErrorDominio):
    """Un valor no cumple las reglas de formato o de contenido."""


class PermisoDenegado(ErrorDominio):
    """El usuario no tiene permiso para realizar la acción."""


class TransicionInvalida(ErrorDominio):
    """El cambio de estado del caso no está permitido."""


class NoEncontrado(ErrorDominio):
    """El recurso pedido no existe o el usuario no puede verlo."""


class Duplicado(ErrorDominio):
    """Ya existe un registro con esa identidad."""
