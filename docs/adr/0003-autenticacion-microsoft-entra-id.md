# 0003. Inicio de sesión con Microsoft Entra ID y roles en la base de datos

- **Estado:** Aceptada
- **Fecha:** 2026-12-02

## Contexto

La ASP usa Microsoft 365 con cuentas institucionales por cargo que se
reasignan cuando cambian las autoridades. No se quiere manejar contraseñas
propias.

## Decisión

- **OpenID Connect** contra Microsoft Entra ID (flujo de código con PKCE),
  limitado al inquilino de la ASP. Se usará `msal` o `mozilla-django-oidc`.
- El sistema **no guarda contraseñas**.
- Los **roles se asignan en el sistema**, ligados al correo institucional
  (por ejemplo `sfh@scouts.org.py` → Coordinación Nacional SFH). Una cuenta
  válida de la ASP que no está dada de alta no entra.

## Alternativas consideradas

- *Roles de aplicación o grupos de Entra ID*: más elegante, pero cada cambio
  requeriría al administrador de Microsoft 365 de la ASP. Queda como mejora
  futura: el puerto de identificación permite sincronizar grupos más adelante.

## Consecuencias

- El cambio de autoridades no toca el sistema: la cuenta del cargo pasa a la
  nueva persona.
- MFA y políticas de acceso se configuran en Entra ID, no aquí.
- Se necesita registrar una aplicación en Entra ID (lo hace el administrador
  de M365 de la ASP una vez).
- El sistema siempre conserva al menos una cuenta activa que gestione usuarios.
