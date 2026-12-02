# 2. Especificación funcional

Las reglas de este documento están programadas en `src/sfh/domain` y cubiertas
por las pruebas de `tests/`. Si cambian aquí, deben cambiar allá.

## 2.1 Gravedad (ASP_POL_010, capítulo 2)

| Gravedad | Descripción resumida | Gestión según el procedimiento |
|---|---|---|
| Leve | Malestar, conflictos o conductas inapropiadas sin daño grave | Grupo, con registro y seguimiento breve |
| Moderado | Riesgo potencial o conductas reiteradas | Grupo con aviso a la Zona; puede haber suspensión temporal |
| Grave | Daño significativo o violación seria de la política | Equipo de gestión de casos; se deriva a la Corte de Honor |
| Delito | Atenta contra las leyes nacionales | Denuncia inmediata a las autoridades; la ASP colabora |

Los casos de gravedad "Delito" tienen además la marca **denunciado a las
autoridades**.

## 2.2 Estados del caso

Corresponden a los seis pasos del flujo del procedimiento (capítulo 5).

| Estado | Paso del procedimiento |
|---|---|
| Recibido | 1. Recepción del reporte y acuse de recibo |
| En evaluación | 2. Revisión de la información y evaluación inicial |
| En gestión | 3 a 5. Actores relevantes, decisión e implementación |
| En Corte de Honor | Derivado a la Corte de Honor (paso 3) |
| Finalizado | 6. Documentación y cierre |
| Desestimado | Cerrado sin mérito tras la evaluación |

Los cuatro primeros cuentan como **caso abierto**.

```mermaid
stateDiagram-v2
    [*] --> Recibido
    Recibido --> EnEvaluacion
    Recibido --> Desestimado: motivo obligatorio
    EnEvaluacion --> EnGestion
    EnEvaluacion --> EnCorteDeHonor
    EnEvaluacion --> Finalizado
    EnEvaluacion --> Desestimado: motivo obligatorio
    EnGestion --> EnCorteDeHonor
    EnGestion --> Finalizado
    EnCorteDeHonor --> EnGestion
    EnCorteDeHonor --> Finalizado
    Finalizado --> EnGestion: reapertura, motivo obligatorio
    Desestimado --> EnEvaluacion: reapertura, motivo obligatorio
```

Reglas:

- Cada cambio de estado queda en el historial del caso con autor, fecha y motivo.
- La Corte de Honor solo puede mover un caso **hacia** "En Corte de Honor" o
  "Finalizado", y siempre respetando las transiciones del diagrama.
- Los casos **históricos** (migrados desde Word) pueden cargarse directamente
  en cualquier estado y conservar su código original.

## 2.3 Personas

- La identidad única es la **cédula**, guardada solo con dígitos
  (`1.234.567` y `1234567` son la misma persona).
- No puede haber dos personas con la misma cédula.
- La cédula puede faltar en víctimas, testigos o denunciantes (por ejemplo,
  un menor sin el dato a mano), pero **es obligatoria para registrar a alguien
  como denunciado**, porque es por donde se le consulta.
- Una persona participa en un caso con uno o más roles: víctima, denunciado,
  denunciante, testigo u otro.

## 2.4 Notas, archivos y enlaces

- **Notas**: texto libre con autor y fecha. No se editan ni se borran: una
  corrección es otra nota.
- **Archivos adjuntos**: PDF, Word, Excel, correos (`.eml`, `.msg`), texto,
  imágenes y audio, hasta 50 MB. El tipo se detecta por el contenido real del
  archivo, no por su nombre. Se guardan fuera de la carpeta pública con un
  nombre aleatorio y solo se descargan con sesión y permiso.
- **Enlaces**: direcciones `https://`, normalmente videos o carpetas de
  OneDrive. El sistema solo guarda el enlace; el acceso se controla en OneDrive
  con la cuenta institucional.

## 2.5 Medidas y resoluciones

**Medidas** sobre una persona:

| Tipo | Efecto en la consulta |
|---|---|
| Llamado de atención | Ninguno (queda como antecedente) |
| Exclusión temporal de actividades | Ninguno |
| Suspensión preventiva (medida cautelar) | **Suspendida** mientras esté vigente |
| Suspensión temporal | **Suspendida** mientras esté vigente |
| Expulsión del grupo | Ninguno a nivel nacional |
| Expulsión de la ASP | **Vetada**, sin fecha de fin |
| Otra | Ninguno |

- Una medida tiene fecha de inicio y, opcionalmente, de fin.
- Puede estar ligada a un caso, a una resolución, o a ninguno (antecedente
  histórico cargado a mano).
- No se borra: se **revoca** con fecha y motivo.

**Resoluciones**: número, órgano emisor (Corte de Honor Nacional o de Grupo,
Consejo Nacional, Comité Ejecutivo, Comisión SFH u otro), fecha, resumen y los
documentos que la respaldan. Pueden ligarse a un caso o ser históricas.

## 2.6 Consulta de situación por cédula

Responde a la pregunta: *¿puedo confiarle a esta persona una función en la ASP?*

Muestra:

- **Habilitación**: Habilitada, Suspendida o Vetada, con el motivo de la medida
  que la determina. Si hay varias, gana la más grave (veto sobre suspensión).
- **Casos abiertos** donde figura como **denunciada**: código, estado y gravedad.
- **Casos cerrados** donde figuró como denunciada.
- **Medidas vigentes**.

Por protección de las víctimas, la consulta **nunca** muestra los casos donde
la persona fue víctima, testigo o denunciante.

Cada consulta queda en la auditoría, también las que no encuentran a nadie,
para detectar búsquedas masivas.

## 2.7 Usuarios y roles

- Solo entran cuentas de Microsoft 365 de la ASP **dadas de alta** en el sistema.
  Una cuenta institucional válida pero no registrada no ve nada.
- Las cuentas con permiso de gestión de usuarios dan de alta, cambian de rol o
  desactivan cuentas.
- El sistema **no permite quedarse sin ninguna cuenta activa** que pueda
  gestionar usuarios.

## 2.8 Auditoría

Se registra quién, cuándo, qué acción y sobre qué objeto para: inicio de
sesión, ver un caso, descargar un archivo, consultar una cédula y toda
modificación. La auditoría es de solo agregado: nadie puede editarla ni
borrarla desde el sistema.

## 2.9 Reportes (paso 3)

- Casos por año, gravedad, estado y canal de recepción.
- Tiempos frente a los plazos de referencia del procedimiento: acuse en 48 h,
  evaluación en 5 días, resolución o derivación en 10 días y cierre hasta 5
  días después.
- Exportación para la memoria anual sin datos personales.

## 2.10 Preguntas abiertas

1. ¿La Corte de Honor debe poder cargar sus propias resoluciones, o lo hace
   siempre el equipo SFH? Hoy no puede.
2. ¿Qué pasa con personas extranjeras sin cédula paraguaya? Propuesta: un campo
   de "documento" con tipo (CI, pasaporte, DNI).
3. ¿Hace falta registrar la Zona y el Grupo del caso para los reportes?
4. ¿Se debe ocultar el nombre de víctimas menores en la vista de la Corte de
   Honor?
5. ¿Cuánto tiempo se conservan los registros? La política dice "permanente",
   pero la Ley 7593/2025 de Protección de Datos Personales puede exigir plazos.
