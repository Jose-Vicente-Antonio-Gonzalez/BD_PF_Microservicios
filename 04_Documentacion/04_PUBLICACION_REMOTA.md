# 04. Publicación remota de los microservicios

## Objetivo

Conseguir que cualquier equipo autorizado pueda abrir el sistema por HTTPS, sin instalar Python ni conectarse directamente a PostgreSQL. Neon ya aloja las seis bases: el componente que falta publicar son las seis aplicaciones FastAPI.

## Antes de subir el código

1. Cambiar las contraseñas académicas de los usuarios `usr_*_app` por claves aleatorias distintas. Actualizar las `DATABASE_URL` de cada servicio de despliegue.
2. Generar una `API_ACCESS_KEY` larga por servicio; configurar `CATALOGO_API_KEY` en Compras e Inventarios y `IDENTIDAD_API_KEY` en Compras.
3. **No rotar `usr_integracion_ro` sin actualizar también las conexiones `dblink` guardadas en `bd_reportes`.**
4. Preparar un repositorio privado. Excluir `.env`, `CREDENCIALES_DEMO_PRIVADAS.md`, copias ZIP y el SQL 06 editado con credenciales.
5. Verificar que el archivo `render.yaml` esté en la raíz y que las seis aplicaciones mantengan sus carpetas originales.

## Secuencia de despliegue propuesta

1. Publicar **Catálogo** primero y probar `https://URL-CATALOGO/salud/bd` y `/panel` desde otro computador.
2. Publicar **Identidad** y verificar empleados y usuarios autorizados.
3. Publicar Compras e Inventarios, configurando las URL HTTPS de Catálogo/Identidad necesarias para las consultas entre servicios.
4. Publicar Ventas y Reportes, verificando que Reportes consulta el consolidado por `dblink`.
5. Configurar `PANEL_URLS_JSON` en los seis servicios con un JSON que relacione el nombre de servicio con su URL pública. El menú superior utiliza `/panel/enlaces` para recuperar esas direcciones; no debe enviar a `localhost` de otro computador.
6. Guardar capturas de al menos dos equipos distintos accediendo a HTTPS y consultando datos reales.

El archivo `render.yaml` del proyecto define los seis servicios. Un hosting como Render puede administrarlos, pero revisa los límites y costos vigentes antes de desplegar los seis: el plan gratuito puede suspender procesos inactivos y no garantiza disponibilidad permanente. Un VPS con proxy HTTPS es otra posibilidad si se requiere acceso continuo.

## Comprobaciones previas a la publicación

- [ ] Ninguna contraseña académica aparece en Git ni en variables públicas de JavaScript.
- [ ] Cada servicio utiliza exclusivamente su `bd_*` y su cuenta propia.
- [ ] La interfaz pública no expone ni imprime `DATABASE_URL`.
- [ ] Hay HTTPS y se revisaron los permisos de escritura.
- [ ] El acceso remoto se comprueba desde una red o equipo diferente.
- [ ] Se documentan las limitaciones de autenticación, permisos y disponibilidad de la versión demostrativa.

Este documento es la preparación del despliegue; **no afirma que los servicios ya estén publicados**.
