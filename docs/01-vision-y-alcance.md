# 1. Visión y alcance

## Problema

La Asociación de Scouts del Paraguay (ASP) recibe reportes A Salvo del Peligro
(SFH) por correo, formulario, teléfono y en eventos. Hoy esos casos viven en
documentos de Word, correos y carpetas personales. Eso trae tres riesgos:

1. **Se pierde la memoria institucional** cuando cambian las autoridades.
2. **No hay forma rápida de saber** si una persona tiene un caso abierto o fue
   expulsada antes de asignarle una función con niños y jóvenes.
3. **El acceso a información muy sensible** no está controlado ni registrado.

La Política Nacional A Salvo del Peligro (ASP_POL_008, punto 11 "Registro y
aprendizaje") y el Procedimiento de Gestión de Casos (ASP_POL_010, paso 6
"Documentación y cierre") exigen un **registro confidencial y permanente** que
se pueda transferir entre autoridades de forma segura.

## Objetivo

Un sistema web pequeño, seguro y duradero que permita:

- Registrar casos SFH, las personas involucradas y su gravedad.
- Seguir cada caso por los estados del procedimiento hasta su cierre.
- Guardar notas, archivos y enlaces de OneDrive que respaldan cada caso.
- Registrar resoluciones y medidas (suspensiones, expulsiones), incluidas las
  anteriores al sistema.
- Consultar por cédula si una persona tiene un caso abierto como denunciada,
  si está suspendida o vetada de la ASP, y por qué.
- Generar reportes para la memoria anual y el aprendizaje institucional.
- Controlar quién entra (cuentas institucionales de Microsoft 365) y qué puede
  hacer cada rol, y dejar registro de todo lo que se ve o se modifica.

## Usuarios

| Rol | Quién | Qué puede hacer |
|---|---|---|
| Coordinación Nacional SFH | Responsable Nacional de SFH | Todo |
| Comisión Nacional SFH | Integrantes de la comisión | Todo |
| Jefatura Scout Nacional | Jefe/a Scout Nacional | Todo |
| Corte de Honor Nacional | Integrantes de la Corte | Ver casos, agregar notas y pasar casos a "En Corte de Honor" o "Finalizado" |
| Administración técnica | Quien mantiene el sistema | Gestionar cuentas; **no ve casos** |

Las cuentas son las institucionales por cargo (por ejemplo `sfh@scouts.org.py`).
Cuando cambia la autoridad, la cuenta pasa a la nueva persona y el acceso la
sigue sin tocar el sistema.

## Fuera de alcance

- Recibir reportes del público. Los canales oficiales (correo y formulario de
  Microsoft Forms) siguen igual; el equipo carga el caso en el sistema.
- Gestionar los permisos de OneDrive. El sistema guarda el enlace; quién puede
  abrirlo se decide en OneDrive.
- Gestión de casos de grupos y zonas. La primera versión es solo nacional.
- Notificaciones por correo y aplicación móvil.

## Criterios de éxito

- Todos los casos históricos en Word están cargados y se pueden consultar.
- Una consulta por cédula responde en segundos.
- Un cambio de autoridades no requiere tocar el código ni la base de datos.
- El sistema funciona años con actualizaciones de seguridad y poco más.
