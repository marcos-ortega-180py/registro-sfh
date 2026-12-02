# 5. Seguridad y privacidad

El sistema guarda denuncias, datos de menores y antecedentes disciplinarios.
Una filtración dañaría a víctimas y a personas aún no juzgadas, y expondría a
la ASP frente a la Ley 7593/2025 de Protección de Datos Personales y la Ley
1680/01 (Código de la Niñez y la Adolescencia). La seguridad es un requisito
de diseño, no un agregado.

## 5.1 Principios

1. **Mínimo privilegio**: cada rol ve y hace solo lo que necesita. La
   administración técnica no ve casos.
2. **Defensa en profundidad**: los permisos se verifican en la entidad de
   dominio, en el caso de uso y en la vista. La interfaz oculta lo que no se
   puede hacer, pero nunca es la única barrera.
3. **Todo queda registrado**: lecturas sensibles y cambios van a la auditoría.
4. **Nada se borra**: se cierra, revoca o anula con motivo.

## 5.2 Amenazas y controles

| Amenaza | Control |
|---|---|
| **Inyección SQL** | Solo consultas del ORM de Django, que usa parámetros. Prohibido `raw()` y `cursor.execute` con texto armado (regla de revisión y `ruff` con reglas `S`). La cédula se valida como dígitos antes de llegar a la base. |
| **Hombre en el medio (MITM)** | HTTPS obligatorio con TLS 1.2 o superior. Cabecera HSTS de un año con `includeSubDomains`. Cookies con `Secure`. Redirección de HTTP a HTTPS. La conexión a PostgreSQL también usa TLS si no está en el mismo servidor. |
| **Prueba de enlaces / IDOR** (cambiar el número en la dirección para ver otro caso) | UUID aleatorios en todas las direcciones. Cada caso de uso verifica el permiso **sobre el objeto**. Un caso sin permiso responde igual que uno inexistente (404). Los archivos se descargan solo por una vista que verifica sesión y permiso; nunca hay un enlace directo al disco. |
| **Robo de sesión** | Cookies `HttpOnly`, `Secure` y `SameSite=Lax`. Sesión cerrada tras 30 minutos sin actividad y máximo 8 horas. Rotación del identificador de sesión al iniciar sesión. |
| **Falsificación de peticiones (CSRF)** | Protección CSRF de Django en todos los formularios. Ningún cambio de datos por `GET`. |
| **XSS** | Plantillas de Django con escape automático. Política de seguridad de contenido (CSP) estricta: sin JavaScript en línea ni de terceros. Los enlaces se validan como `https://` para impedir `javascript:`. |
| **Archivos maliciosos** | Lista de tipos permitidos detectados por contenido, tamaño máximo de 50 MB, nombre aleatorio en disco, descarga con `Content-Disposition: attachment` y `X-Content-Type-Options: nosniff`. Opcional: análisis con ClamAV. |
| **Acceso con cuentas ajenas** | Inicio de sesión solo con Microsoft Entra ID del inquilino de la ASP. Solo entran cuentas dadas de alta. Se recomienda que la ASP exija MFA a estas cuentas con Acceso Condicional. |
| **Búsquedas masivas de cédulas** | Límite de consultas por usuario y por minuto. Toda consulta queda auditada, incluso las que no encuentran nada. |
| **Abuso interno** | Auditoría de lecturas y cambios, consultable por los roles nacionales. La auditoría no se puede editar desde la aplicación y el usuario de base de datos no tiene permiso de `UPDATE`/`DELETE` sobre esa tabla. |
| **Pérdida de datos** | Copias de seguridad diarias cifradas de la base y de los archivos, guardadas fuera del servidor. Prueba de restauración cada seis meses. |
| **Robo del servidor o del disco** | Cifrado del disco o del volumen. Secretos en variables de entorno, nunca en el repositorio. |
| **Dependencias vulnerables** | Versiones fijadas, Dependabot y `pip-audit` en la integración continua. Django en versión LTS. |

## 5.3 Cabeceras HTTP

```
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; form-action 'self'
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
```

## 5.4 Privacidad

- La consulta por cédula **nunca** muestra que alguien fue víctima o testigo.
- Los reportes para la memoria anual no incluyen nombres ni cédulas.
- Pendiente de decisión: si la Corte de Honor debe ver el nombre de víctimas
  menores (ver preguntas abiertas en la especificación).

## 5.5 Lista de verificación antes de salir a producción

- [ ] HTTPS con certificado válido y HSTS activo.
- [ ] `DEBUG = False` y `SECRET_KEY` única y fuera del repositorio.
- [ ] Aplicación registrada en Entra ID limitada al inquilino de la ASP.
- [ ] MFA exigido a las cuentas con acceso.
- [ ] Usuario de base de datos sin permisos de superusuario.
- [ ] Copias de seguridad configuradas y una restauración probada.
- [ ] Revisión de [OWASP ASVS nivel 2](https://owasp.org/www-project-application-security-verification-standard/).
