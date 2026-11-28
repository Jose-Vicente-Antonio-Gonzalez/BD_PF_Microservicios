# Empresa Comercial | Microservicios y Neon

## Estado del proyecto

- Seis bases PostgreSQL independientes alojadas en Neon.
- Veinte consultas SQL y diez vistas corporativas disponibles.
- Seis servicios FastAPI funcionando localmente, según las pruebas realizadas en el equipo.
- Menú de los seis paneles y presentación de Catálogo unificados.
- Pendientes de cierre: evidencias de restricciones/permisos y publicación HTTPS para otros equipos.

## Cómo usarlo en Windows

1. Ejecuta `INICIAR_TODO.bat` desde la raíz del proyecto.
2. En otra ventana ejecuta `VERIFICAR_TODO.bat`.
3. Entra a `http://127.0.0.1:8001/panel` y navega por el menu hasta los otros servicios.
4. Usa la clave HTTP de tu archivo `.env` en cada panel para las consultas protegidas.
5. Para apagar los servicios, pulsa `Ctrl+C` en la ventana de arranque.

**No repitas SQL 00--08, no regeneres los .env y no compartas credenciales.**

## Documentación vigente, en orden de implementación

- `04_Documentacion/00_INDICE.md` : punto de partida.
- `04_Documentacion/01_INSTALACION_NEON.md` : arquitectura de las seis bases y SQL.
- `04_Documentacion/02_ESTRUCTURA_Y_EJECUCION.md` : carpetas, Python y arranque local.
- `04_Documentacion/03_OPERACIONES_Y_PRUEBAS.md` : consultas, escrituras y evidencias.
- `04_Documentacion/04_PUBLICACION_REMOTA.md` : seguridad y HTTPS.
- `04_Documentacion/05_REGISTRO_DE_AVANCE.md` : comprobaciones realizadas y pendientes.

El registro `04_Documentacion/CREDENCIALES_DEMO_PRIVADAS.md` se conserva **solo de manera local** y no se incluye en esta actualización.

## Aplicar esta actualización

1. Cierra `INICIAR_TODO.bat` y haz una copia del proyecto.
2. Copia las carpetas `02_Microservicios` y `04_Documentación` de este ZIP, y este `README_EMPIEZA_AQUI.md`, dentro de tu proyecto actual.
3. Solo se reemplaza `02_Microservicios/catalogo/app/panel.html` como código del servicio. No se modifican `main.py`, las demás API, `.env`, `.venv` ni PostgreSQL.
4. Opcional: ejecuta `ORDENAR_DOCUMENTACION.bat` para archivar guías antiguas sin borrarlas.
5. Vuelve a abrir los paneles y a ejecutar `VERIFICAR_TODO.bat`.

La publicación remota se realizará después de comprobar la navegación actualizada y sustituir las claves de demostración por claves privadas seguras.
