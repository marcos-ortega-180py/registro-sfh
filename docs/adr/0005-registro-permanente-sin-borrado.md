# 0005. Registro permanente: sin borrado y con auditoría

- **Estado:** Aceptada
- **Fecha:** 2026-12-02

## Contexto

La política SFH exige un "registro confidencial permanente" y el
procedimiento pide transferir los registros de forma segura entre
autoridades. Un borrado, accidental o intencional, destruiría evidencia.

## Decisión

- No existe la acción "borrar" en la aplicación.
- Los casos se cierran o se desestiman con motivo. Las medidas se revocan. Las
  notas se corrigen con otra nota.
- El historial de estados y la auditoría son de solo agregado, también a nivel
  de permisos de PostgreSQL.
- Se auditan las lecturas sensibles (ver un caso, descargar un archivo,
  consultar una cédula), no solo los cambios.

## Consecuencias

- Trazabilidad completa ante la Corte de Honor o la justicia.
- Un error de carga queda visible (corregido, no borrado).
- Pendiente: definir con asesoría legal si la Ley 7593/2025 obliga a plazos de
  conservación o a anonimizar datos pasado cierto tiempo.
