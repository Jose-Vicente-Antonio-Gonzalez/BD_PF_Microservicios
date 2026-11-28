# 02. Estructura del proyecto y ejecución local

## Estructura vigente

```text
Empresa_Comercial/
|-- 01_Base_de_Datos/
|   `-- SQL_Neon/                  scripts 00-08; ya ejecutados
|-- 02_Microservicios/
|   |-- catalogo/
|   |-- identidad/
|   |-- compras/
|   |-- inventarios/
|   |-- ventas/
|   `-- reportes/
|-- 03_Despliegue/               configuración para acceso remoto
|-- 04_Documentacion/            estos manuales y evidencias
|-- CONFIGURAR_NUEVOS.bat        prepara 5 conexiones (ya realizado)
|-- INICIAR_TODO.bat             enciende las 6 API
|-- VERIFICAR_TODO.bat           comprueba las API y el consolidado
|-- configurar_nuevos.py
|-- iniciar_servicios.py
`-- verificar_servicios.py
```

Dentro de cada servicio:

```text
servicio/
|-- .env                privado, contiene URL de Neon y API_ACCESS_KEY
|-- .env.example        plantilla sin secretos
|-- app/
|   |-- main.py         rutas HTTP y consultas SQL
|   |-- db.py           conexión a PostgreSQL
|   |-- modelos.py      validación de solicitudes
|   |-- seguridad.py    clave X-API-Key
|   |-- panel.html      interfaz en español
|   `-- navegacion.py   direcciones de los otros paneles
|-- requirements.txt
`-- tests/test_api.py
```

Compras e Inventarios también tienen `app/comunicacion.py` para consultas HTTP a otras API. Los directorios `.venv` y `__pycache__` son artefactos locales: no deben subirse al repositorio.

## Cómo funcionan las peticiones

1. El navegador abre `http://127.0.0.1:8001/panel` y carga un archivo HTML.
2. Al pulsar **Consultar datos**, JavaScript envía una petición a una ruta FastAPI, por ejemplo `GET /api/catalogo/productos`.
3. `seguridad.py` valida la cabecera HTTP `X-API-Key` de demostración.
4. `main.py` pide a `db.py` una conexión a la base propia (`bd_catalogo`).
5. PostgreSQL en Neon ejecuta SQL; la respuesta vuelve como JSON y el panel muestra una tabla.

La interfaz y la API son dos piezas del mismo servicio, mientras que Neon es un servidor PostgreSQL alojado aparte. El menú superior solamente abre otra interfaz; la comunicación real entre servicios se efectúa por HTTP.

## Encender el sistema en Windows

1. Abre la carpeta raíz que contiene `INICIAR_TODO.bat`.
2. Haz doble clic en `INICIAR_TODO.bat` y deja abierta la ventana.
3. En otra ventana ejecuta `VERIFICAR_TODO.bat`.
4. Abre los paneles:

| Servicio | Base propia | Panel local |
|---|---|---|
| Catálogo | `bd_catalogo` | `http://127.0.0.1:8001/panel` |
| Identidad | `bd_identidad` | `http://127.0.0.1:8002/panel` |
| Compras | `bd_compras` | `http://127.0.0.1:8003/panel` |
| Inventarios | `bd_inventarios` | `http://127.0.0.1:8004/panel` |
| Ventas | `bd_ventas` | `http://127.0.0.1:8005/panel` |
| Reportes | `bd_reportes` | `http://127.0.0.1:8006/panel` |

Para apagar los servidores pulsa `Ctrl+C` en la ventana que los inició. Si aparece *Address already in use*, cierra una instancia antigua que utilice el mismo puerto. No hace falta volver a ejecutar `CONFIGURAR_NUEVOS.bat` ni recrear los archivos `.env` que funcionan.

## Claves y permisos

Cada `.env` contiene su propia `DATABASE_URL`; las claves se consultan en el documento **privado** de credenciales, no en este manual. La cabecera HTTP `X-API-Key` sirve como protección básica del laboratorio. **No equivale a iniciar sesión como uno de los usuarios de `bd_identidad`.** Los roles de PostgreSQL limitan los permisos de cada microservicio sobre su base.
