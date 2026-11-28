# Guía de estudio y ejecución — Fase 2

Esta guía se puede completar paso por paso, guardando evidencia de cada punto.

## Conceptos básicos que usaremos

| Concepto | Explicación en nuestro proyecto |
|---|---|
| **Base de datos** | `bd_catalogo` es un almacén de datos en Neon; sus tablas ya existen. |
| **Microservicio** | Programa Python independiente que atiende únicamente su dominio y su DB. |
| **API** | Direcciones HTTP por las que otros programas consultan el servicio. |
| **Endpoint** | Una ruta concreta, p. ej. `GET /api/catalogo/productos`. |
| **GET** | Lee información; no debe modificar la base. |
| **POST** | Envía datos nuevos que el servidor valida antes de insertar. |
| **JSON** | Formato de respuesta e intercambio de datos HTTP. |
| **DATABASE_URL** | Cadena de conexión privada: PostgreSQL + rol + contraseña + host + base. |
| **Rol de PostgreSQL** | `usr_catalogo_app` tiene permisos definidos en los SQL 00/01. |
| **API_ACCESS_KEY** | Clave separada para acceder a la API; no es la contraseña de Neon. |
| **FastAPI** | Librería Python que publica rutas y permite probarlas en `/docs`. |
| **Psycopg** | Librería que envía consultas SQL desde Python a PostgreSQL. |
| **Swagger** | Interfaz visual auto-generada para probar la API sin crear frontend. |
| **Entorno virtual** | `.venv`: instalación aislada de las librerías Python del proyecto. |
| **Despliegue** | Ejecutar el servicio en hosting con HTTPS para permitir acceso remoto. |

## Paso 1. Comprobar tus herramientas en Windows

En VS Code selecciona **Terminal > New Terminal**, luego:

```powershell
py --version
```

Debe mostrar una versión Python 3.11 o mayor. Si no existe, instala Python desde python.org, marca la instalación para PATH y reinicia VS Code.

## Paso 2. Entorno aislado

Abre en VS Code la carpeta `02_Microservicios/catalogo`, para que la terminal quede ubicada allí.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Si PowerShell impide ejecutar `Activate.ps1`, no hay necesidad de modificar políticas: invoca el ejecutable `.venv\Scripts\python.exe` como en estos ejemplos.

## Paso 3. Habilitar el rol de aplicación ya creado

En Neon SQL Editor selecciona `neondb` y comprueba:

```sql
SELECT rolname, rolcanlogin
FROM pg_roles
WHERE rolname = 'usr_catalogo_app';
```

Debe existir y `rolcanlogin` debe ser verdadero. Después establece una contraseña privada (no coloques valores reales en la evidencia):

```sql
-- OPCION A: configura una clave privada nueva para un solo usuario.
ALTER ROLE usr_catalogo_app WITH PASSWORD 'REEMPLAZAR_POR_CLAVE_PROPIA';
```

**Alternativa de laboratorio:** en lugar de esa instrucción manual, puedes ejecutar una sola vez `01_Base_de_Datos/SQL_Neon/08_CONTRASENAS_DEMO_OPCIONAL.sql` en `neondb`. Asigna claves de demostración a los once usuarios sin alterar `usr_integracion_ro`; consulta el registro PRIVADO `04_Documentacion/CREDENCIALES_DEMO_PRIVADAS.md`. No son claves aptas para publicar.

No se crean roles nuevos, pues el archivo 00 ya creó este rol y el 01 le dio permisos. Si obtienes `permission denied`, copia únicamente el error sin la contraseña y revisaremos los privilegios de administración.

## Paso 4. Configurar `.env` en tu computador

Dentro de la carpeta `catalogo`, crea el archivo `.env` desde la plantilla:

```powershell
Copy-Item .env.example .env
```

En Neon Console pulsa **Connect**, selecciona la **rama correcta**, `bd_catalogo` y rol `usr_catalogo_app`, y copia la cadena de conexión tal como aparece. Su host puede incluir `-pooler`, apropiado para consultas normales de aplicación. Pégala en `DATABASE_URL` de `.env` (no la copies al chat). Crea además una clave independiente `API_ACCESS_KEY`.

**No uses** `bd_reportes`, `usr_integracion_ro`, `neondb_owner` ni el usuario de administrador para la API de Catálogo.

## Paso 5. Ejecutar FastAPI

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

- `-m uvicorn`: ejecuta el servidor HTTP de Python.
- `app.main:app`: archivo `app/main.py`, objeto FastAPI llamado `app`.
- `--reload`: reinicia automáticamente cuando guardes cambios (solo desarrollo).
- `--port 8001`: primer microservicio; luego podremos usar 8002...8006.

En la terminal debe aparecer algo parecido a `Uvicorn running on http://127.0.0.1:8001`. Mantén esa terminal abierta; cerrarla apaga el servidor **local**, no Neon.

## Paso 6. Prueba incremental

1. Abre `/salud`: si responde, Python y FastAPI funcionan aunque Neon esté caído.
2. Abre `/salud/bd`: si responde `bd_catalogo` y `80` productos, ya funciona la conexión PostgreSQL. Si falla, el problema está en el `.env`, la conectividad o el rol.
3. Abre `/docs`. Pulsa **Authorize** y pega `API_ACCESS_KEY`.
4. Prueba `GET /api/catalogo/categorias`: se esperan al menos cinco categorías.
5. Prueba `GET /api/catalogo/productos` con `limite=5`, `pagina=1`: se esperan cinco productos.
6. Prueba `GET /api/catalogo/productos/1`: se espera el producto `SKU-0001`.
7. Prueba `GET /api/catalogo/productos/99999`: se espera respuesta **404**.
8. Cuando estemos listos para crear datos, probaremos POST; NO es indispensable para confirmar las consultas iniciales.

## Ejemplo de entrada de un producto (PRUEBA POST, OPCIONAL, EN ETAPA POSTERIOR)

```json
{
  "sku": "SKU-PRUEBA-081",
  "nombre": "Producto registrado desde FastAPI",
  "id_categoria": 1,
  "unidad_medida": "unidad",
  "precio_lista": "24900.00",
  "estado": "activo"
}
```

Después de POST, abre Neon SQL Editor, selecciona `bd_catalogo` y comprueba (no ejecuta inserciones):

```sql
SELECT id_producto, sku, nombre, precio_lista
FROM catalogo.productos
WHERE sku = 'SKU-PRUEBA-081';
```

Un `POST` exitoso modifica Neon en forma persistente. El script original que creó los 80 productos **no debe repetirse**.

## Paso 7. Pruebas en tu computador

```powershell
.\.venv\Scripts\python.exe -m pip install pytest httpx
.\.venv\Scripts\python.exe -m pytest -q
```

Las pruebas incluidas usan un cursor simulado y no comprueban la conexión real a Neon. Su propósito es mostrar que las rutas HTTP, la validación de datos y la clave de API se comportan como se espera.

## ¿Qué debería mostrar el profesor al terminar este microservicio?

- Las seis bases siguen separadas y funcionando en Neon.
- La API `Catálogo` está disponible en el equipo como proceso Python independiente.
- `/salud` confirma servidor, `/salud/bd` confirma Neon.
- `/docs` ofrece pruebas sin interfaz web adicional.
- Los datos de los 80 productos provienen de `bd_catalogo`, no de una lista programada en Python.
- Se usa `usr_catalogo_app` con permisos propios, no la cuenta de administrador ni dblink para consultas locales.
- Las rutas de datos están protegidas por `X-API-Key` (control básico de laboratorio).

## Próximos pasos del proyecto

**Etapa A:** completar Catálogo y validar la consulta y el registro.

**Etapa B:** Identidad, Compras, Inventarios y Ventas, cada uno con `DATABASE_URL` distinta. En las operaciones entre servicios utilizaremos sus API o validaciones explícitas, y documentaremos las limitaciones de coherencia remota.

**Etapa C:** Reportes. Consultará las vistas ya instaladas en `bd_reportes`, por lo que no debe recrear sus tablas.

**Etapa D:** publicar los servicios con HTTPS y verificar consultas desde otro computador; reforzar permisos y evidenciar accesos permitidos/denegados.
