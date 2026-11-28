# Microservicio 1: Catálogo (FastAPI + `bd_catalogo` en Neon)

Esta aplicación usa la **base de datos ya creada**. No ejecutes de nuevo los scripts 00–07 de Neon.

- **`app/main.py`**: qué rutas hay, qué SQL consulta y qué devuelve.
- **`app/db.py`**: conecta a PostgreSQL Neon usando `DATABASE_URL` en `.env`.
- **`app/modelos.py`**: valida un producto antes de escribirlo.
- **`app/seguridad.py`**: solicita `X-API-Key` en todas las rutas `/api/catalogo`.
- **`tests/test_api.py`**: prueba la API sin tocar Neon (usa una BD simulada).
- **`requirements.txt`**: bibliotecas que Python debe instalar.
- **`.env.example`**: plantilla de configuración; copiarla como `.env`, completar claves solo en tu PC.

## Comandos en Windows PowerShell (VS Code Terminal)

1. Abre la carpeta `02_Microservicios/catalogo` en VS Code.
2. Crea entorno virtual e instala paquetes:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. En Neon SQL Editor, selecciona `neondb` (o la base del proyecto) y ejecuta **solo una vez**:

```sql
-- La cuenta usr_catalogo_app ya existe desde el script 00.
-- Cambia la clave de ejemplo por una clave fuerte creada por ti.
ALTER ROLE usr_catalogo_app WITH PASSWORD 'ESCRIBE_AQUI_UNA_CLAVE_PRIVADA_FUERTE';
```

4. En Neon Console -> **Connect** elige la misma rama que tiene las bases, selecciona `bd_catalogo` y el usuario `usr_catalogo_app`. Copia la URL de conexión (preferiblemente pooled para esta API). En el mismo directorio del microservicio:

```powershell
Copy-Item .env.example .env
```

5. Abre `.env` y reemplaza la URL de ejemplo por la cadena copiada de Neon. En `API_ACCESS_KEY` define una clave **diferente** de la contraseña de Neon. No subas `.env` a GitHub ni lo envíes a chats.
6. Arranca el servidor:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

7. Visita estas direcciones en tu navegador:

- `http://127.0.0.1:8001/` -> JSON del servicio.
- `http://127.0.0.1:8001/salud` -> prueba que FastAPI está encendido.
- `http://127.0.0.1:8001/salud/bd` -> prueba la conexión real con `bd_catalogo` y cuenta productos.
- `http://127.0.0.1:8001/docs` -> interfaz Swagger para probar las consultas.

En `/docs`, pulsa **Authorize** e introduce la clave de `API_ACCESS_KEY`, no la contraseña de Neon. Abre `GET /api/catalogo/productos`, pulsa **Try it out** y **Execute**. Debes recibir una lista de productos. Prueba `?limite=5` o el parámetro `busqueda=Producto`.

> **No hagas aún la prueba POST** hasta comprobar las lecturas. Cuando quieras crear un producto de prueba, `POST /api/catalogo/productos` aceptará un JSON; su SKU debe ser único. Los datos serán persistentes en Neon y no desaparecerán al apagar la API.

## Comandos macOS / Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
# Completar .env en tu editor
.venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

## Tests sin conexión remota

```powershell
.\.venv\Scripts\python.exe -m pip install pytest httpx
.\.venv\Scripts\python.exe -m pytest -q
```

Son pruebas con una conexión **falsa**. Comprueban estructura de respuestas, filtros y seguridad de la API sin tocar la información real. `GET /salud/bd` y los endpoints en Swagger deben probarse desde tu equipo contra Neon para confirmar la integración real.

## Problemas frecuentes

| Síntoma | Qué verificar |
|---|---|
| `503 Falta DATABASE_URL` | Copiaste `.env.example` como `.env` en la carpeta correcta. |
| `503 No fue posible conectar` | Host/puerto/rol `usr_catalogo_app`, contraseña, `bd_catalogo`, SSL o acceso a Internet. |
| `401 Falta X-API-Key` | Introduce `API_ACCESS_KEY` mediante **Authorize** de Swagger. |
| `403/permission denied for schema` | En Neon, el script 01 debe haber concedido USAGE/SELECT al rol `rol_catalogo_editor`; `usr_catalogo_app` debe heredarlo. |
| `409 El SKU ya está registrado` | Elige un SKU nuevo; UNIQUE evita duplicados. |
| `422 La categoría no existe` | Usa `GET /api/catalogo/categorias` para conocer IDs válidos. |
| `GET /salud/bd` retorna una base distinta | Tu `.env` debe apuntar exactamente a **`bd_catalogo`**. |

## Seguridad y publicación

La API escucha solo en `127.0.0.1` durante esta práctica: **otro computador aún no puede abrirla**, aunque Neon sí sea accesible por red. En una próxima fase publicaremos la API en un hosting con HTTPS, claves privadas como variables de entorno y autorización por usuario/rol. El esquema `X-API-Key` compartido es suficiente como primer control de laboratorio, **no reemplaza un sistema de acceso empresarial**.
