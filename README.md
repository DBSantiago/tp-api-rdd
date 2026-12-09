# API CRUD de Premios Nobel (`tp-api-rdd`)

Proyecto cliente-servidor en Python desarrollado con **FastAPI**, **Uvicorn**, **Pydantic** y **Requests** para consultar y administrar premios Nobel persistidos en formato JSON.

---

## Requisitos previos

- **Python 3.10 o superior** (el proyecto utiliza sintaxis de tipado moderno como `str | None`; probado con Python 3.11 y Python 3.13).
- **`pip`** (incluido con Python).
- **Conexión a internet** para instalar las dependencias y, en caso de que no exista `data/nobels.json`, para que el servidor descargue automáticamente el dataset inicial desde `https://api.nobelprize.org/v1/prize.json`.

---

## Estructura del proyecto

| Archivo / Carpeta | Descripción |
| :--- | :--- |
| `servidor.py` | Punto de entrada del servidor FastAPI (`Api`) y configuración de Uvicorn en `0.0.0.0:6767`. |
| `endpoints.py` | Definición de rutas bajo `/prizes` (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) y validación HTTP Basic. |
| `servicios.py` | Lógica de negocio y persistencia (`UserService` sobre `data/usuarios.json` y `PrizeRepository` sobre `data/nobels.json`). |
| `middlewares.py` | Middleware `RateLimitHTTPMiddleware` (límite de 1 solicitud por segundo por IP). |
| `contratos/` | Modelos y esquemas Pydantic para requests, responses y entidades (`Prize`, `Laureate`, `UserCredentials`). |
| `cliente.py` | Cliente de consola interactivo principal. |
| `cliente3123.py` | Cliente de consola interactivo extendido (incluye `PUT`, descarga de datos, gestión de credenciales y prueba de rate limiting). |
| `requirements.txt` | Dependencias del proyecto. |
| `data/` | Almacenamiento local (`nobels.json`, `usuarios.json` y registros de rate limiting en `data/requests/`). |

---

## 1. Preparación del entorno desde cero

1. Abrir una terminal y ubicarse en la raíz del proyecto (`tp-api-rdd`).

2. Crear un entorno virtual:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **Windows (CMD):**
   ```cmd
   python -m venv .venv
   .venv\Scripts\activate.bat
   ```

   **Linux / macOS:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instalar las dependencias del proyecto:
   ```bash
   pip install -r requirements.txt
   ```

---

## 2. Cómo levantar el servidor

Con el entorno virtual activado, ejecutar:

```bash
python servidor.py
```

*(Opcionalmente, en modo desarrollo con recarga automática: `uvicorn servidor:app --host 0.0.0.0 --port 6767 --reload`)*

### ¿Qué sucede al iniciar el servidor?

1. **Escucha de red:** Uvicorn levanta la API en `http://0.0.0.0:6767` (accesible localmente en `http://127.0.0.1:6767`).
2. **Generación de credenciales:** Al arrancar, `UserService.generate_startup_user()` crea un usuario y contraseña aleatorios (basados en UUID4), los guarda en `data/usuarios.json` y los muestra en la consola del servidor:
   ```text
   Credenciales Basic -> usuario: <usuario> | contraseña: <contraseña>
   ```
   > **Importante:** Guardá estas credenciales si vas a crear (`POST`) o eliminar (`DELETE`) premios. Se regeneran cada vez que se reinicia el servidor.
3. **Carga de datos (`data/nobels.json`):** Al recibir solicitudes en `/prizes`, `PrizeRepository` crea la carpeta `data/` si no existe. Si falta `data/nobels.json`, lo descarga automáticamente desde la API pública de Premios Nobel.
4. **Documentación interactiva (Swagger UI):** Podés explorar y probar los endpoints desde el navegador en:
   `http://127.0.0.1:6767/docs`

---

## 3. Cómo levantar el cliente

Con el servidor corriendo en una terminal, abrir una **segunda terminal** en la raíz del proyecto, activar el entorno virtual (`.venv`) y ejecutar el cliente disponible.


- **Conexión local por defecto (`127.0.0.1:6767`):**
  ```bash
  python cliente.py
  ```
- **Conexión a otro host o puerto:**
  ```bash
  python cliente.py <HOST> <PUERTO>
  ```
  Ejemplo:
  ```bash
  python cliente.py 192.168.1.50 6767
  ```

Operaciones incluidas en el menú:
1. Listar / filtrar premios (`GET /prizes`)
2. Ver un premio específico (`GET /prizes/{year}/{category}`)
3. Crear un premio (`POST /prizes`) — *requiere autenticación Basic*
4. Modificar la motivación general (`PATCH /prizes/{year}/{category}`)
5. Eliminar un premio (`DELETE /prizes/{year}/{category}`) — *requiere autenticación Basic*


## Notas sobre seguridad y límites

- **Autenticación HTTP Basic:** Solo los endpoints `POST /prizes` y `DELETE /prizes/{year}/{category}` solicitan usuario y contraseña (los generados al iniciar el servidor en `data/usuarios.json`).
- **Rate Limiting:** `RateLimitHTTPMiddleware` restringe a **1 solicitud por segundo por IP** (devuelve `429 Too Many Requests` si se excede el límite). Las rutas de documentación (`/docs`, `/openapi.json`, `/favicon.ico`) están excluidas de este límite.
