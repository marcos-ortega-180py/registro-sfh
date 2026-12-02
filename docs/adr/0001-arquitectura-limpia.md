# 0001. Arquitectura limpia en cuatro capas

- **Estado:** Aceptada
- **Fecha:** 2026-12-02

## Contexto

El sistema lo mantiene una sola persona voluntaria y debe durar muchos años,
pasando por cambios de autoridades, de hosting y de versiones de framework.
Las reglas SFH (estados, permisos, consulta de antecedentes) cambian poco; la
tecnología que las rodea cambia mucho.

## Decisión

Separar el código en cuatro capas con dependencias solo hacia adentro:
`domain` → `application` → `infrastructure` → `interfaces`.

- El dominio es Python puro, sin librerías externas.
- La aplicación define puertos (`typing.Protocol`) que la infraestructura implementa.
- La regla se verifica con `import-linter` en la integración continua.

## Consecuencias

- Las reglas de negocio se prueban en milisegundos sin base de datos.
- Actualizar Django o cambiar el inicio de sesión no toca las reglas.
- Hay más archivos y una traducción entre modelos de Django y entidades. Es un
  costo aceptable para un sistema que debe vivir años.
- Para no sobrediseñar: nada de buses de eventos, CQRS ni microservicios.
