# Fase 3 — De un Catálogo a SEIS microservicios conectados con Neon

**Objetivo:** mantener los SQL 00–08 y tu Catálogo en funcionamiento; añadir cinco aplicaciones FastAPI con panel en español, conexiones privadas propias y comunicación HTTP entre servicios.

## 0. Qué tenemos comprobado

- Tú ya verificaste que `/salud/bd` de Catálogo respondió `bd_catalogo` y productos, y que su panel escribe y consulta datos reales.
- Los 20 SQL de Neon ya responden, según tus pruebas. **NO volver a ejecutar** los scripts de creación.
- Esta actualización incorpora cinco aplicaciones nuevas y 30 pruebas locales de rutas con bases simuladas. La conexión efectiva de las cinco API nuevas a Neon se debe verificar en tu computador.

## 1. Poner la actualización en el sitio correcto (Windows)

**A) Cierra** la terminal donde Catálogo está ejecutándose con `Ctrl+C`; así el puerto 8001 queda libre.

**B) Descomprime** el archivo `ACTUALIZACION_FASE3_5_MICROSERVICIOS.zip` y copia **su contenido** al interior de tu carpeta principal actual (la que contiene `01_Base_de_Datos`, `02_Microservicios`, `03_Despliegue`, `04_Documentacion`). El resultado esperado es:

```text
Empresa_Comercial/             <- tu carpeta existente, el nombre no importa
├─ 01_Base_de_Datos/          <- NO CAMBIA; ya instalaste SQL en Neon
│  └─ SQL_Neon/               <- NO ejecutar otra vez
├─ 02_Microservicios/
│  ├─ catalogo/               <- NO CAMBIAR ni .env ni .venv
│  │  ├─ .env                 <- TUS datos locales de conexión que ya funcionan
│  │  ├─ .venv/               <- entorno Python que ya instalaste
│  │  └─ app/                 <- tu panel y tu API actuales
│  ├─ identidad/              <- NUEVO: puerto 8002
│  ├─ compras/                <- NUEVO: puerto 8003
│  ├─ inventarios/            <- NUEVO: puerto 8004
│  ├─ ventas/                 <- NUEVO: puerto 8005
│  └─ reportes/               <- NUEVO: puerto 8006
├─ 03_Despliegue/             <- guía de publicación futura
├─ 04_Documentacion/          <- guías y bitácora
├─ configurar_nuevos.py       <- NUEVO, crea 5 .env privados
├─ iniciar_servicios.py       <- NUEVO, inicia 6 procesos
├─ CONFIGURAR_NUEVOS.bat      <- NUEVO, botón de configuración
└─ INICIAR_TODO.bat           <- NUEVO, botón para encender seis API
```

**No pegues la actualización como una carpeta dentro de otra** (no debe existir `Empresa_Comercial/ACTUALIZACION_FASE3/02_Microservicios`). Si al abrir tu carpeta ves otra carpeta de nombre parecido dentro, copiaste un nivel de más.

## 2. Configurar cinco conexiones nuevas automáticamente

El script `configurar_nuevos.py` lee el **host** de tu archivo `catalogo/.env` y lo reutiliza. Genera para los otros cinco microservicios una URL de PostgreSQL con **su propia base y su propio usuario**. No toca `catalogo/.env`, no modifica Neon y nunca imprime las contraseñas.

Esto supone que ejecutaste el **SQL 08** de contraseñas de laboratorio y conservas los usuarios `usr_identidad_app`, `usr_compras_app`, `usr_inventarios_app`, `usr_ventas_app`, `usr_reportes_app` con ese patrón de prueba.

**Opción fácil:** doble clic en `CONFIGURAR_NUEVOS.bat`.

**Opción desde VS Code**, con la terminal situada en la **raíz** del proyecto:

```powershell
.\02_Microservicios\catalogo\.venv\Scripts\python.exe configurar_nuevos.py --demo
```

El resultado esperado es cinco líneas `[CREADO] ...` correspondientes a las cinco bases. Si el archivo `.env` de un microservicio ya existe, lo conservará sin sobrescribirlo.

Si no usaste las contraseñas académicas del paso 08, **NO ejecutes `--demo`**: crea manualmente el `.env` de cada módulo a partir de su `.env.example` con tus credenciales reales (no las compartas por chat).

## 3. Encender seis servicios con UN solo comando

**Opción fácil:** doble clic en `INICIAR_TODO.bat`.

**Opción VS Code:**

```powershell
.\02_Microservicios\catalogo\.venv\Scripts\python.exe iniciar_servicios.py
```

Es importante que uses el **Python de `.venv` de Catálogo**, porque allí ya están instaladas las dependencias `fastapi`, `uvicorn`, `psycopg` y `python-dotenv` que comprobaste en la fase anterior. No tienes que crear cinco entornos nuevos para la práctica local.

**No dejes abierta la instancia anterior** de Catálogo por separado, porque usa el puerto 8001 y bloquearía el inicio de seis servicios.

Una sola ventana mostrará las seis URLs. Mientras el comando esté ejecutándose, las aplicaciones estarán activas. Pulsa `Ctrl+C` para cerrar los seis procesos. Esto sigue siendo **solo acceso local** (host `127.0.0.1`).

## 4. Comprobar uno por uno, sin modificar registros

Primero puedes ejecutar `VERIFICAR_TODO.bat` desde otra ventana mientras los seis servicios están encendidos: comprueba las seis bases y una consulta real del consolidado de Reportes, sin escribir información. Después abre los paneles para aprender visualmente.


| Orden | Servicio | Panel | Resultado esperado de `/salud/bd` |
|---|---|---|---|
| 1 | Catálogo | http://127.0.0.1:8001/panel | `bd_catalogo`, cantidad real de productos (puede ser 81 o más). |
| 2 | Identidad | http://127.0.0.1:8002/panel | `bd_identidad`, 20 empleados. |
| 3 | Compras | http://127.0.0.1:8003/panel | `bd_compras`, 60 órdenes (antes de tus pruebas). |
| 4 | Inventarios | http://127.0.0.1:8004/panel | `bd_inventarios`, 309 filas inicialmente. |
| 5 | Ventas | http://127.0.0.1:8005/panel | `bd_ventas`, 300 pedidos inicialmente. |
| 6 | Reportes | http://127.0.0.1:8006/panel | `bd_reportes`, 10 vistas (sin ejecutar dblink todavía). |

En cada panel, haz clic en **Comprobar conexión con Neon**. Después copia **API_ACCESS_KEY** de tu archivo `catalogo/.env` en el campo «Clave de acceso HTTP» y pulsa un botón de consulta. El script usa esa misma clave para las otras cinco API **solo en el laboratorio local**.

En Reportes, el botón **Consolidado por sede** sí ejecuta una vista que consulta las bases operativas por `dblink`. El botón `/salud/bd` únicamente verifica la base Reportes y el conteo de vistas; **no demuestra por sí solo que los enlaces remotos funcionen**.

## 5. Tres prácticas: relación entre dominios

**Práctica A (lectura sin cambios):** en Identidad, pulsa «Empleados» y «Usuarios»; observa cómo `identidad.usuarios` devuelve rol y nombre de usuario, pero no `password_hash`. La clave de API que pegaste es una protección HTTP de demostración: **no** es una sesión iniciada con `identidad.usuarios`.

**Práctica B (existencias):** en Catálogo identifica el ID del producto que agregaste previamente. En Inventarios pulsa «Existencias» (solo lectura); después, si deseas registrar stock para tu **nuevo producto**, en el formulario indica `id_sede=1`, `id_almacen=1`, el **id_producto real** de Catálogo, `existencia_actual=12`, `stock_minimo=3`. Al pulsar Guardar, Inventarios consulta por HTTP la API de Catálogo para comprobar que la sede y el producto existen. Después hace un `INSERT ... ON CONFLICT DO UPDATE` en **bd_inventarios**, sin modificar **bd_catalogo**. **Evita registrar `id_producto=1` por error:** sobrescribiría la existencia 100 del producto semilla.

**Práctica C (reportes integrados):** entra a Reportes y pulsa «Consolidado por sede». La API de Reportes se conecta a **bd_reportes**, la vista consulta otras cinco bases a través de `dblink` y devuelve un resultado por sede. Esta es la integración que ya creaste desde SQL Editor, ahora utilizada mediante una aplicación HTTP.

**Opcionales que sí escriben:** en Identidad «Registrar auditoría» crea un evento académico; en Compras «Crear orden con una línea» crea una orden y su detalle en una sola transacción (antes consulta Catálogo e Identidad por HTTP); en Ventas «Registrar pago» agrega un abono a un pedido existente y comprueba que el saldo no se exceda. Ejecuta estos formularios solo si quieres dejar registros de prueba en Neon.

## 6. Tres tipos de protección; qué falta

1. `usr_*_app` (roles PostgreSQL): cada microservicio inicia sesión en **su** base Neon y recibe solo los permisos de esa base.
2. `X-API-Key` (cabecera HTTP): impide consultas triviales sin clave, pero **no equivale** a un sistema completo de autenticación, perfiles y autorización.
3. `dblink` desde Reportes: usa `usr_integracion_ro` para lectura. **No modifiques su contraseña**: romperías las vistas remotas si no la actualizaras coordinadamente.

La demostración NO sincroniza automáticamente inventario con pagos o compras, y no puede garantizar una FK real entre bases. Para crear información entre dominios, Inventarios y Compras consultan a las API propietarias, lo que demuestra una interacción de microservicios; queda pendiente validar todos los posibles casos de consistencia y transacciones distribuidas.

## 7. ¿Por qué todavía no es acceso desde otro equipo?

El servidor local escucha en `127.0.0.1`: solo tu computador puede abrir `http://127.0.0.1:8002`. La base Neon ya está hospedada, pero **FastAPI no**. En la siguiente fase desplegaremos seis servicios web con HTTPS. En `03_Despliegue/PLAN_PUBLICACION.md` están los pasos propuestos, incluyendo el requisito de rotar las claves de demostración antes de exponer las API.

## 8. Si aparece un error

- `ModuleNotFoundError: fastapi/psycopg`: ejecutaste un Python distinto del `.venv` ya instalado de Catálogo.
- `Falta configurar .env`: revisa que el archivo esté directamente en `02_Microservicios/<servicio>/.env`, junto a `requirements.txt`, no dentro de `app/`.
- `password authentication failed`: el paso 08 no se aplicó al usuario de esa base o usaste una contraseña distinta.
- `permission denied for ...`: los roles de base no tienen los GRANT previstos; toma captura del error y no vuelvas a ejecutar SQL 00–07.
- `Address already in use`: sigue ejecutándose Catálogo en otra terminal. Ciérrala con `Ctrl+C` antes de usar `INICIAR_TODO.bat`.
- `Error 503 al registrar stock u orden`: Catálogo o Identidad no responde en su puerto; verifica que estén encendidos y que las claves HTTP coincidan.
- `Reporte falla pero /salud/bd funciona`: la conexión de Reportes a su propia database funciona, pero el SQL interno `dblink` no pudo ejecutarse bajo `usr_reportes_app` o falló la base remota. Anota el mensaje del servidor (sin secretos).

## 9. Siguiente etapa real

Probar los seis paneles contra Neon y conseguir una captura de cada uno; después hacer la primera prueba desde otro computador con servicios HTTPS publicados. Antes de eso, cambiar las contraseñas de laboratorio y las claves HTTP.
