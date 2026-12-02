# 0006. La cédula identifica a las personas

- **Estado:** Aceptada
- **Fecha:** 2026-12-02

## Contexto

La consulta de antecedentes necesita encontrar a una persona sin ambigüedad.
Los nombres se repiten y se escriben de formas distintas.

## Decisión

- La cédula de identidad es la clave única de una persona, guardada solo con
  dígitos.
- Es **obligatoria para las personas denunciadas** y opcional para víctimas,
  testigos y denunciantes.

## Consecuencias

- Consultas exactas y sin duplicados.
- Las personas extranjeras sin cédula paraguaya quedan pendientes de definir
  (propuesta: tipo de documento + número).
