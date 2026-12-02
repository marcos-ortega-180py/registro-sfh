"""Dependencias que reciben los casos de uso.

Se arma una sola vez (en la capa de infraestructura) y se inyecta en cada caso
de uso. Así ningún caso de uso importa Django ni ninguna librería externa.
"""

from __future__ import annotations

from dataclasses import dataclass

from .puertos import (
    AlmacenArchivos,
    Auditoria,
    Reloj,
    RepositorioCasos,
    RepositorioMedidas,
    RepositorioPersonas,
    RepositorioResoluciones,
    RepositorioUsuarios,
    UnidadDeTrabajo,
)


@dataclass(frozen=True)
class Dependencias:
    casos: RepositorioCasos
    personas: RepositorioPersonas
    medidas: RepositorioMedidas
    resoluciones: RepositorioResoluciones
    usuarios: RepositorioUsuarios
    archivos: AlmacenArchivos
    auditoria: Auditoria
    reloj: Reloj
    transaccion: UnidadDeTrabajo
