# 3. Modelo de datos

Este es el modelo de dominio. En el paso 2 se traduce a tablas de PostgreSQL
con el ORM de Django, en la capa de infraestructura.

```mermaid
erDiagram
    USUARIO {
        uuid id PK
        string correo UK "cuenta institucional M365"
        string nombre
        enum rol
        bool activo
    }
    PERSONA {
        uuid id PK
        string cedula UK "solo dígitos, opcional salvo denunciados"
        string nombres
        string apellidos
        enum relacion "beneficiario, dirigente, padre, externo..."
        string grupo_scout
        date fecha_nacimiento
        text observaciones
    }
    CASO {
        uuid id PK
        string codigo UK "SFH-2026-0001"
        string titulo
        text descripcion
        enum gravedad "leve, moderado, grave, delito"
        enum canal
        enum estado
        date fecha_recepcion
        date fecha_hechos
        string lugar
        bool es_historico
        bool denunciado_a_autoridades
        uuid registrado_por FK
        datetime registrado_en
    }
    PARTICIPACION {
        uuid caso_id FK
        uuid persona_id FK
        enum rol "victima, denunciado, denunciante, testigo, otro"
        string detalle
    }
    NOTA {
        uuid id PK
        uuid caso_id FK
        uuid autor_id FK
        text texto
        datetime creada_en
    }
    CAMBIO_ESTADO {
        uuid caso_id FK
        enum desde
        enum hacia
        uuid autor_id FK
        datetime momento
        text motivo
    }
    ADJUNTO {
        uuid id PK
        uuid caso_id FK
        string nombre_original
        string tipo_contenido
        int tamano_bytes
        string sha256
        string clave_almacen "nombre aleatorio en disco"
        uuid subido_por FK
    }
    ENLACE {
        uuid id PK
        uuid caso_id FK
        string url "solo https"
        string descripcion
    }
    MEDIDA {
        uuid id PK
        uuid persona_id FK
        enum tipo
        text motivo
        date fecha_inicio
        date fecha_fin
        uuid caso_id FK "opcional"
        uuid resolucion_id FK "opcional"
        date revocada_en
        text motivo_revocacion
    }
    RESOLUCION {
        uuid id PK
        string numero
        enum organo
        date fecha
        text resumen
        uuid caso_id FK "opcional"
    }
    EVENTO_AUDITORIA {
        bigint id PK
        uuid actor_id FK
        string accion
        string objeto_tipo
        string objeto_id
        datetime momento
        json detalle
    }

    CASO ||--o{ PARTICIPACION : tiene
    PERSONA ||--o{ PARTICIPACION : participa
    CASO ||--o{ NOTA : tiene
    CASO ||--o{ CAMBIO_ESTADO : historial
    CASO ||--o{ ADJUNTO : tiene
    CASO ||--o{ ENLACE : tiene
    PERSONA ||--o{ MEDIDA : recibe
    CASO |o--o{ MEDIDA : origina
    RESOLUCION |o--o{ MEDIDA : respalda
    CASO |o--o{ RESOLUCION : tiene
    RESOLUCION ||--o{ ADJUNTO : documentos
    USUARIO ||--o{ EVENTO_AUDITORIA : genera
```

## Decisiones de diseño

- **Identificadores UUID** en todo lo que aparece en una dirección web, para
  que no se puedan adivinar ni recorrer (`/casos/1`, `/casos/2`...).
- **Nada se borra físicamente.** Los casos se cierran o desestiman, las medidas
  se revocan y las notas se corrigen con otra nota. Así se cumple el "registro
  confidencial permanente" de la política.
- **El historial de estados y la auditoría son tablas de solo agregado.** En
  PostgreSQL el usuario de la aplicación no tendrá permiso de `UPDATE` ni
  `DELETE` sobre ellas.
- **La cédula tiene índice único parcial** (solo cuando no es nula).
- **El código del caso** (`SFH-AAAA-NNNN`) es el número legible para humanos y
  documentos; el UUID es el identificador técnico.
- **Los archivos no van en la base de datos.** Se guardan en un volumen privado
  y la tabla solo tiene su clave aleatoria y su huella SHA-256 para detectar
  duplicados y alteraciones.
