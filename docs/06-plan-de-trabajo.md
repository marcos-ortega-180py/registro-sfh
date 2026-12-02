# 6. Plan de trabajo

| Paso | Contenido | Estado |
|---|---|---|
| 1. Especificación y base de dominio | Visión, especificación, modelo de datos, arquitectura, seguridad, ADR, capa de dominio y casos de uso con pruebas | En revisión |
| 2. Base del sistema | Proyecto Django, PostgreSQL, Docker, inicio de sesión con Microsoft Entra ID, repositorios, auditoría, módulo de usuarios y roles, cabeceras de seguridad | Pendiente |
| 3. Funciones principales | Pantallas de casos, personas, notas, adjuntos, enlaces, medidas, resoluciones, consulta por cédula y reportes | Pendiente |
| 4. Migración y traspaso | Importación de casos desde Word, guía de instalación en el hosting de la ASP, copias de seguridad y manual para las próximas autoridades | Pendiente |

## Migración de casos existentes (paso 4)

Fuentes: documentos de Word, correos, transcripciones y videos en OneDrive.

1. Planilla intermedia con una fila por caso, una por persona y una por medida.
2. Comando `python manage.py importar_historico planilla.xlsx` que crea los
   casos como **históricos**, respetando su código original, y valida cédulas
   duplicadas antes de guardar nada.
3. Los Word, correos (`.eml`/`.msg`) y transcripciones se suben como adjuntos.
4. Los videos se cargan como enlaces de OneDrive.
5. Revisión manual de cada caso migrado por el equipo SFH.

## Traspaso entre autoridades

- Los roles están ligados a las cuentas institucionales por cargo, no a personas.
- El manual de traspaso (paso 4) explicará cómo verificar las cuentas activas
  al asumir el cargo y cómo revisar la auditoría.
