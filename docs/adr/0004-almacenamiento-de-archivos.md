# 0004. Archivos en un volumen privado; videos como enlaces de OneDrive

- **Estado:** Aceptada
- **Fecha:** 2026-12-02

## Contexto

Cada caso tiene documentos (Word, PDF, correos, transcripciones) y a veces
videos pesados. Los videos ya están en OneDrive con permisos por cuenta
institucional.

## Decisión

- Los documentos se guardan en un **volumen privado del servidor**, fuera de
  la carpeta pública, con nombre aleatorio. Límite de 50 MB.
- Los **videos y carpetas de OneDrive se guardan como enlaces**. El permiso de
  acceso se controla en OneDrive.
- El almacenamiento está detrás del puerto `AlmacenArchivos`, así puede
  cambiarse a S3 o a SharePoint sin tocar los casos de uso.

## Consecuencias

- La base de datos queda liviana y sus copias de seguridad son rápidas.
- Hay que respaldar la base **y** el volumen de archivos juntos.
- Un enlace de OneDrive puede dejar de funcionar si alguien mueve el archivo;
  el sistema no lo puede impedir.
