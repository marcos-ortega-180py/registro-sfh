# Registro SFH

Sistema de registro de casos **A Salvo del Peligro** (*Safe From Harm*) para la
Asociación de Scouts del Paraguay.

Permite registrar casos y las personas involucradas, seguirlos hasta su cierre,
guardar la documentación que los respalda y consultar por cédula si una persona
tiene un caso abierto o está suspendida o vetada de la ASP.

> **Estado:** paso 1 de 4. Están listas la especificación, la arquitectura y la
> capa de reglas de negocio con sus pruebas. Todavía no hay interfaz web ni base
> de datos. Ver el [plan de trabajo](docs/06-plan-de-trabajo.md).

## Qué hace

- **Casos**: registro con gravedad (leve, moderado, grave, delito), estados del
  Procedimiento de Gestión de Casos (ASP_POL_010), historial, notas, archivos
  adjuntos y enlaces a OneDrive.
- **Personas**: identificadas por cédula, con su rol en cada caso.
- **Medidas y resoluciones**: suspensiones, expulsiones y resoluciones,
  incluidas las anteriores al sistema.
- **Consulta de situación**: por cédula, responde si la persona está
  habilitada, suspendida o vetada, y si tiene casos abiertos como denunciada.
- **Usuarios y roles**: inicio de sesión con las cuentas institucionales de
  Microsoft 365 de la ASP.
- **Auditoría**: queda registrado quién vio o cambió qué y cuándo.

## Roles

| Rol | Permisos |
|---|---|
| Coordinación Nacional SFH | Todos |
| Comisión Nacional SFH | Todos |
| Jefatura Scout Nacional | Todos |
| Corte de Honor Nacional | Ver casos, agregar notas, pasar a "En Corte de Honor" o "Finalizado" |
| Administración técnica | Gestionar cuentas, sin acceso a casos |

## Documentación

| Documento | Contenido |
|---|---|
| [Visión y alcance](docs/01-vision-y-alcance.md) | Problema, objetivos, usuarios y límites |
| [Especificación funcional](docs/02-especificacion-funcional.md) | Gravedad, estados, reglas, consulta y preguntas abiertas |
| [Modelo de datos](docs/03-modelo-de-datos.md) | Entidades y relaciones |
| [Arquitectura](docs/04-arquitectura.md) | Arquitectura limpia, capas y cómo agregar funciones |
| [Seguridad y privacidad](docs/05-seguridad.md) | Amenazas, controles y lista previa a producción |
| [Plan de trabajo](docs/06-plan-de-trabajo.md) | Pasos, migración y traspaso |
| [Decisiones de arquitectura](docs/adr/README.md) | Por qué se eligió cada cosa |

## Arquitectura en una línea

Arquitectura limpia: las reglas de SFH viven en `src/sfh/domain` en Python
puro; los casos de uso en `src/sfh/application`; Django, PostgreSQL y Microsoft
Entra ID se conectan desde `infrastructure` e `interfaces`. La regla de
dependencias se verifica automáticamente.

```
src/sfh/
├── domain/          # entidades y reglas (sin dependencias externas)
├── application/     # casos de uso y puertos
├── infrastructure/  # Django ORM, archivos, Entra ID (paso 2)
└── interfaces/web/  # vistas y plantillas (paso 3)
```

## Desarrollo

Requisitos: Python 3.12 o superior y [uv](https://docs.astral.sh/uv/) (o pip).

```bash
git clone https://github.com/marcos-ortega-180py/registro-sfh.git
cd registro-sfh
uv sync                        # o: pip install -e . pytest ruff import-linter

uv run pytest                  # pruebas
uv run ruff check .            # estilo y reglas de seguridad
uv run ruff format --check .   # formato
uv run lint-imports            # contratos de arquitectura limpia
```

La integración continua de GitHub Actions ejecuta lo mismo en cada cambio.

## Fuentes normativas

- Política Nacional A Salvo del Peligro, ASP_POL_008 (2025).
- Procedimientos de Gestión de Casos, ASP_POL_010 (borrador 2026).
- Código de conducta y vestimenta de la ASP.
- Ley N.º 1680/01, Código de la Niñez y la Adolescencia.
- Ley N.º 7593/2025, Protección de Datos Personales.

## Confidencialidad

Este repositorio contiene solo código y documentación. **Nunca** se suben
datos reales de casos, personas, cédulas ni archivos de prueba con datos
reales. Los secretos (claves de Entra ID, contraseña de la base) van en
variables de entorno, nunca en el código.
