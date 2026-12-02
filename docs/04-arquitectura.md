# 4. Arquitectura

El sistema sigue **arquitectura limpia** (Clean Architecture): las reglas de
negocio están en el centro y no dependen de nada externo. Django, PostgreSQL,
Microsoft Entra ID y el disco donde se guardan los archivos son detalles que
se conectan desde afuera.

El objetivo es la **duración**. Django va a cambiar de versión varias veces en
la vida del sistema, y puede que algún día se cambie el hosting o el método de
inicio de sesión. Cuando eso pase, las reglas de SFH no se tocan.

## 4.1 Capas

```mermaid
flowchart TB
    subgraph I["interfaces (web)"]
        V["Vistas, formularios y plantillas de Django"]
    end
    subgraph F["infrastructure"]
        ORM["Repositorios con el ORM de Django + PostgreSQL"]
        ST["Almacén de archivos en disco privado"]
        AUTH["Inicio de sesión con Microsoft Entra ID"]
        AUD["Auditoría en tabla de solo agregado"]
    end
    subgraph A["application"]
        UC["Casos de uso: RegistrarCaso, CambiarEstadoCaso, ConsultarSituacion..."]
        P["Puertos (interfaces): RepositorioCasos, AlmacenArchivos, Auditoria..."]
    end
    subgraph D["domain"]
        E["Entidades y reglas: Caso, Persona, Medida, Usuario, permisos, estados"]
    end
    I --> A
    F -. implementa .-> P
    I --> F
    A --> D
    F --> D
```

| Capa | Carpeta | Contiene | Puede importar |
|---|---|---|---|
| Dominio | `src/sfh/domain` | Entidades, objetos de valor, reglas, errores | Solo la biblioteca estándar de Python |
| Aplicación | `src/sfh/application` | Casos de uso y puertos (interfaces) | Dominio |
| Infraestructura | `src/sfh/infrastructure` | Django ORM, almacenamiento, Entra ID, auditoría | Aplicación y dominio |
| Interfaces | `src/sfh/interfaces` | Vistas web y comandos de administración | Todo lo anterior |

La regla de dependencias **se verifica automáticamente** con
[import-linter](https://import-linter.readthedocs.io/) (`lint-imports`) en cada
cambio. Si alguien importa Django dentro del dominio, la integración continua
falla. Los contratos están en `pyproject.toml`.

## 4.2 Dominio

- `comun.py`: `Cedula` (normaliza y valida), `UrlSegura` (solo HTTPS), UUIDs.
- `usuarios.py`: `Rol`, `Permiso` y la tabla `PERMISOS_POR_ROL`. Es el único
  lugar donde se define qué puede hacer cada rol.
- `casos.py`: `Caso` con sus estados, transiciones, notas, participantes,
  adjuntos y enlaces. Las entidades verifican los permisos y las reglas al
  ejecutar cada acción, así es imposible saltarse una regla desde otra capa.
- `medidas.py`: `Medida` (suspensiones, expulsiones) y `Resolucion`.
- `situacion.py`: `evaluar_situacion`, la lógica de la consulta por cédula.
- `errores.py`: `PermisoDenegado`, `TransicionInvalida`, `DatoInvalido`...

## 4.3 Aplicación

Cada caso de uso es una clase pequeña que recibe sus dependencias
(`Dependencias`) en el constructor y se ejecuta con `caso_de_uso(usuario, datos)`.
Todos siguen el mismo patrón:

1. Verificar el permiso del usuario.
2. Abrir una transacción.
3. Cargar las entidades por medio de los puertos.
4. Ejecutar la regla en la entidad.
5. Guardar.
6. Registrar el evento en la auditoría.

Para leer un caso se usa `cargar_caso`, que responde "no encontrado" tanto si
el caso no existe como si el usuario no tiene permiso, para no revelar qué
identificadores son válidos.

## 4.4 Infraestructura (paso 2)

- **Repositorios**: modelos de Django en `infrastructure/persistencia`, con
  funciones que convierten entre modelo de Django y entidad de dominio. Las
  entidades nunca son modelos de Django.
- **Almacén de archivos**: disco local en un volumen privado. Detecta el tipo
  real con `python-magic`. Implementa `AlmacenArchivos`, así se puede cambiar
  a un almacenamiento S3 o a SharePoint sin tocar los casos de uso.
- **Inicio de sesión**: OpenID Connect contra Microsoft Entra ID, limitado al
  inquilino de la ASP. Ver [ADR 0003](adr/0003-autenticacion-microsoft-entra-id.md).
- **Auditoría**: tabla de solo agregado.

## 4.5 Interfaces (paso 3)

Páginas generadas en el servidor con plantillas de Django, sin una aplicación
JavaScript aparte. Las vistas son delgadas: leen el formulario, llaman al caso
de uso y muestran el resultado o el error. Ver
[ADR 0002](adr/0002-django-postgresql-paginas-servidor.md).

## 4.6 Flujo de una petición

```mermaid
sequenceDiagram
    actor U as Corte de Honor
    participant V as Vista web
    participant UC as CambiarEstadoCaso
    participant C as Caso (dominio)
    participant R as RepositorioCasos
    participant A as Auditoria
    U->>V: POST /casos/{uuid}/estado
    V->>V: Sesión válida y token CSRF
    V->>UC: (usuario, caso_id, "en_corte_de_honor")
    UC->>R: obtener(caso_id)
    R-->>UC: Caso
    UC->>C: cambiar_estado(nuevo, autor=usuario)
    C->>C: ¿permiso? ¿transición válida? ¿estado permitido a la Corte?
    UC->>R: guardar(caso)
    UC->>A: registrar(evento)
    UC-->>V: Caso actualizado
    V-->>U: Redirección a la ficha del caso
```

## 4.7 Estructura del repositorio

```
registro-sfh/
├── src/sfh/
│   ├── domain/            # reglas de negocio puras
│   ├── application/       # casos de uso y puertos
│   │   ├── casos/
│   │   ├── personas/
│   │   ├── medidas/
│   │   └── usuarios/
│   ├── infrastructure/    # Django, PostgreSQL, Entra ID, archivos (paso 2)
│   └── interfaces/web/    # vistas y plantillas (paso 3)
├── tests/
│   ├── domain/            # pruebas de reglas, sin base de datos
│   ├── application/       # pruebas de casos de uso con repositorios en memoria
│   └── fakes.py           # implementaciones en memoria de los puertos
├── docs/                  # esta documentación
│   └── adr/               # registro de decisiones de arquitectura
└── pyproject.toml         # dependencias, pruebas, lint y contratos de capas
```

## 4.8 Cómo agregar una funcionalidad

1. Si hay una regla nueva, agregarla en `domain/` con su prueba en `tests/domain/`.
2. Crear o ampliar el caso de uso en `application/`, con su prueba usando
   `tests/fakes.py`.
3. Si necesita algo externo nuevo, declarar un puerto en `application/puertos.py`
   e implementarlo en `infrastructure/`.
4. Conectar la vista en `interfaces/web/`.
5. Actualizar `docs/02-especificacion-funcional.md` si cambió una regla.
