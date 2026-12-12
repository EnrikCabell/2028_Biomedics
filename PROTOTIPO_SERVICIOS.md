# Prototipo de Gestión de Servicios

Prototipo visual independiente para revisar los perfiles y el flujo operativo acordado.

## Ejecutar localmente

Requiere Python 3.10 o superior.

```bash
pip install -r requirements.txt
streamlit run prototipo_servicios.py
```

## Accesos y autenticación

La aplicación admite cuentas individuales configuradas en Streamlit Secrets. Cuando existe la sección `usuarios`, se exige iniciar sesión y el perfil queda asociado a la cuenta; deja de estar disponible el selector libre de perfiles. Si no existe esa sección, la aplicación conserva un modo de demostración sin protección, que no debe usarse para operar con información real.

En Streamlit Cloud, agrega en **Settings → Secrets** una sección como esta:

```toml
[usuarios.admin]
perfil = "Administrador"
password_hash = "PEGA_AQUI_EL_HASH"

[usuarios.recepcion]
perfil = "Recepción"
password_hash = "PEGA_AQUI_EL_HASH"

[usuarios.tecnico_a]
perfil = "Laboratorio"
tecnico = "Técnico A"
password_hash = "PEGA_AQUI_EL_HASH"

[usuarios.gerencia]
perfil = "Gerencia"
password_hash = "PEGA_AQUI_EL_HASH"

[usuarios.direccion]
perfil = "Dirección general"
password_hash = "PEGA_AQUI_EL_HASH"

[usuarios.cobranza]
perfil = "Cobranza"
password_hash = "PEGA_AQUI_EL_HASH"

[usuarios.entrega]
perfil = "Entrega"
password_hash = "PEGA_AQUI_EL_HASH"
```

Para generar cada hash, ejecuta localmente este código y escribe una contraseña distinta para cada cuenta:

```python
import hashlib
import getpass
import secrets

password = getpass.getpass("Contraseña: ")
salt = secrets.token_hex(16)
digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 310000).hex()
print(salt + "$" + digest)
```

Copia el resultado completo en `password_hash`. No guardes contraseñas directamente en el repositorio. Cada cuenta de Laboratorio debe incluir `tecnico` con el nombre exacto que aparece en las asignaciones. Puedes crear más cuentas por perfil repitiendo una sección con otro nombre de usuario.

## Matriz inicial de permisos

- Recepción: registra servicios, consulta servicios recientes y captura pagos de auxiliares.
- Laboratorio: consulta únicamente los servicios del técnico asociado a su cuenta, actualiza estatus y reportes, y registra pagos de equipos.
- Gerencia: consulta servicios e incidencias y registra constancia y comentarios.
- Dirección general: consulta indicadores y servicios, sin modificar registros.
- Cobranza: consulta precios y transacciones, confirma o rechaza pagos.
- Entrega: consulta equipos terminados y registra entregas y pagos recibidos.
- Administrador: administra reglas, catálogos y configuración de accesos, y descarga el reporte PDF.

La administración de cuentas se realiza por ahora desde Streamlit Secrets; el panel de SILCAB muestra la matriz de permisos, pero todavía no crea ni desactiva cuentas desde la interfaz.

## Alcance de esta muestra

- Interfaz de demostración con paleta azul rey, azules claros, grises, amarillo y café.
- Formulario de recepción y vista de asignación propuesta.
- Bandeja de laboratorio, estatus y campos de reportes.
- Panel de gerencia y dirección con constancia de conocimiento y comentarios.
- Panel de administración con reglas de asignación editables visualmente.

**Importante:** la autenticación se activa únicamente cuando se configura al menos una cuenta en Streamlit Secrets. Sin esa configuración, la aplicación queda en modo demostración y el selector de perfiles no ofrece seguridad real. La base SQLite debe configurarse en un almacenamiento persistente para conservar los registros en producción. El envío de correos aún no está conectado.
