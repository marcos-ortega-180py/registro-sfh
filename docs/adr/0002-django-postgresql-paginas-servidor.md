# 0002. Django + PostgreSQL con páginas generadas en el servidor

- **Estado:** Aceptada
- **Fecha:** 2026-12-02

## Contexto

Se necesita un framework estable, con seguridad incluida, que una sola
persona pueda mantener y que corra en el hosting de la ASP con PostgreSQL.

## Decisión

- **Python 3.12+ y Django en versión LTS** (5.2, con soporte hasta abril de
  2028; luego la siguiente LTS).
- **PostgreSQL** como base de datos.
- **Páginas generadas en el servidor** con plantillas de Django, sin una
  aplicación JavaScript separada (React, Angular, etc.).
- Todo empaquetado en **Docker** para instalarlo igual en cualquier servidor.

## Alternativas consideradas

- *API + aplicación React*: dos proyectos que mantener, más superficie de
  ataque (tokens en el navegador, CORS) y dependencias de JavaScript que
  envejecen rápido.
- *.NET*: buena integración con Microsoft, pero más pesado de alojar fuera de Azure.
- *Node.js/Express*: requiere armar a mano protecciones que Django trae.

## Consecuencias

- Protección contra inyección SQL, CSRF, XSS y clickjacking incluida.
- Panel de administración de Django disponible para soporte técnico (limitado
  al rol de administración técnica y sin modelos de casos).
- Interfaz más simple, suficiente para un puñado de usuarios.
