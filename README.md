# BIOMEDICS

Aplicación para gestionar clientes, estudios, citas y búsquedas de expedientes.

## Modo de prueba

Si no existe la variable `DATABASE_URL`, la aplicación inicia en modo de prueba y guarda registros en `biomedics_demo.db`. En Streamlit Cloud ese archivo no debe considerarse almacenamiento permanente.

## Base permanente

Cuando se configure PostgreSQL, agrega en Streamlit → Settings → Secrets:

```toml
DATABASE_URL = "postgresql://usuario:contraseña@servidor:5432/base?sslmode=require"
```

La aplicación detecta la conexión y utiliza PostgreSQL automáticamente.

## Instalación local

```bash
pip install -r requirements.txt
streamlit run app.py
```


## SILCAB: gestión de servicios técnicos

SILCAB es una aplicación independiente de BIOMEDICS. Su punto de entrada es `SILCAB.py`, que ejecuta `prototipo_servicios.py`. Se conserva `app.py` como punto de entrada de BIOMEDICS.

### Ejecución local

```bash
pip install -r requirements.txt
streamlit run SILCAB.py
```

### Publicación en Streamlit Community Cloud

En Streamlit Community Cloud crea una segunda aplicación para SILCAB (con su propia URL, sin modificar la aplicación BIOMEDICS). Selecciona la rama `prototipo-gestion-servicios` y establece `SILCAB.py` como **Main file path**. No uses `app.py`, porque ese archivo inicia BIOMEDICS.

### Configuración de accesos

En Streamlit → Settings → Secrets, establece `APP_ENV = "production"` y configura una cuenta por persona o usuario. En producción, la aplicación se detiene si no encuentra cuentas configuradas. Genera cada hash con este código local:

```python
import getpass
import secrets
import hashlib

sal = secrets.token_hex(16)
clave = getpass.getpass("Contraseña: ")
hash_clave = hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), sal.encode("utf-8"), 310000).hex()
print(f"{sal}${hash_clave}")
```

Copia el resultado completo en el campo `password_hash` de la cuenta.

```toml
[usuarios.recepcion]
perfil = "Recepción"
password_hash = "SAL$HASH_HEXADECIMAL"

[usuarios.laboratorio]
perfil = "Laboratorio"
tecnico = "Técnico A"
password_hash = "SAL$HASH_HEXADECIMAL"

[usuarios.gerencia]
perfil = "Gerencia"
password_hash = "SAL$HASH_HEXADECIMAL"

[usuarios.direccion]
perfil = "Dirección general"
password_hash = "SAL$HASH_HEXADECIMAL"

[usuarios.cobranza]
perfil = "Cobranza"
password_hash = "SAL$HASH_HEXADECIMAL"

[usuarios.entrega]
perfil = "Entrega"
password_hash = "SAL$HASH_HEXADECIMAL"

[usuarios.administrador]
perfil = "Administrador"
password_hash = "SAL$HASH_HEXADECIMAL"
```

Cada `password_hash` debe generarse con PBKDF2-HMAC-SHA256 y 310,000 iteraciones, en el formato `sal$hash_hexadecimal`. No uses los textos de ejemplo como contraseñas. La matriz de permisos se administra desde el perfil Administrador y se guarda en la tabla `configuracion` de la base SQLite `silcab.db`.
