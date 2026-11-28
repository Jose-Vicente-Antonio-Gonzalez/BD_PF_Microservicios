# Etapa futura: acceso desde cualquier computador (NO publicado todavía)

La implementación actual de los seis servicios usa `127.0.0.1`, lo que significa **solo este computador**. Neon SÍ está en Internet y permanece accesible con sus credenciales mientras el servicio de Neon esté disponible. Para cumplir el requisito del profesor de consultar las aplicaciones desde otros equipos, hay que publicar las APIs en un hosting independiente.

## Propuesta de despliegue: Render + Neon

1. **Antes de publicar**: eliminar contraseñas académicas (`Demo2026-*`), generar seis contraseñas PostgreSQL únicas y seis `API_ACCESS_KEY` independientes, y cambiar la contraseña de la cuenta de integración si aparece en algún archivo compartido. No publicar `CREDENCIALES_DEMO_PRIVADAS.md`, `.env` ni ninguna URL con usuario/clave.
2. Subir a un repositorio privado el código de `02_Microservicios` sin `.env` (ya hay `.gitignore`).
3. Crear en Render seis **Web Services** de tipo Python. Para cada uno, seleccionar la carpeta raíz `02_Microservicios/<servicio>`.
4. Para cada servicio, configurar `Build Command`: `pip install -r requirements.txt`; `Start Command`: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`; health check `/salud`.
5. En la configuración de **Environment** de cada servicio, establecer `DATABASE_URL` (el de su propio `bd_*`) y `API_ACCESS_KEY` (clave única de ese servicio). No crear ningún `.env` en Render: usar variables del hosting.
6. Probar las seis URLs HTTPS de Render desde un segundo computador, verificar `/salud/bd` y realizar consultas protegidas por `X-API-Key`. Hay que proteger las rutas administrativas o restringirlas antes de exponer escritura a terceros.

En esta demo cada servicio tiene su propia database; solo **Reportes** usa la integración `dblink` ya montada en Neon. Publicar FastAPI no cambia las bases.

**Importante:** los campos `identidad.usuarios.password_hash` del conjunto académico NO son hashes válidos ni implementan un inicio de sesión de verdad. `X-API-Key` es un control didáctico, NO autenticación por usuario. No desplegar datos reales o credenciales de laboratorio con este prototipo.

### Fuentes oficiales
- Neon: https://neon.com/docs/connect/connect-from-any-app
- Render FastAPI: https://render.com/docs/deploy-fastapi
- Render Health Checks: https://render.com/docs/health-checks
