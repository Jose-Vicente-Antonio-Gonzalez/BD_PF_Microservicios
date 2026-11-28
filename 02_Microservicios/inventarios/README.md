# Microservicio: Inventarios y Transferencias

- **Base propia:** `bd_inventarios`
- **Rol LOGIN:** `usr_inventarios_app`
- **Puerto local:** `8004`
- **Panel en español:** `http://127.0.0.1:8004/panel`
- **Estado:** `/salud` (aplicación) y `/salud/bd` (base propia).
- **Swagger:** `/docs`, documentación técnica opcional.

Este módulo no crea ni reconfigura la base de datos: **usa las tablas existentes**.

## Para comenzar

Consulta `README_EMPIEZA_AQUI.md` en la raíz. Ejecuta `configurar_nuevos.py --demo` una sola vez desde la raíz para generar los cinco `.env` privados, utilizando la dirección de Neon del Catálogo ya probado. Después ejecuta `iniciar_servicios.py` con el Python del entorno virtual del Catálogo.

**Seguridad:** los permisos SQL son administrados por PostgreSQL; `X-API-Key` es un control didáctico por servicio. No se debe publicar con contraseñas de clase sin reemplazarlas.
