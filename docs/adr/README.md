# Registro de decisiones de arquitectura (ADR)

Cada decisión importante queda en un archivo corto: el contexto, la decisión y
sus consecuencias. Así, quien mantenga el sistema dentro de unos años entiende
**por qué** está hecho así antes de cambiarlo.

Para una decisión nueva, copiá `plantilla.md` con el siguiente número. Una
decisión no se borra: si cambia, se escribe una nueva que la reemplaza.

| N.º | Decisión | Estado |
|---|---|---|
| [0001](0001-arquitectura-limpia.md) | Arquitectura limpia en cuatro capas | Aceptada |
| [0002](0002-django-postgresql-paginas-servidor.md) | Django + PostgreSQL con páginas generadas en el servidor | Aceptada |
| [0003](0003-autenticacion-microsoft-entra-id.md) | Inicio de sesión con Microsoft Entra ID y roles en la base de datos | Aceptada |
| [0004](0004-almacenamiento-de-archivos.md) | Archivos en un volumen privado; videos como enlaces de OneDrive | Aceptada |
| [0005](0005-registro-permanente-sin-borrado.md) | Registro permanente: sin borrado y con auditoría | Aceptada |
| [0006](0006-identificacion-por-cedula.md) | La cédula identifica a las personas | Aceptada |
