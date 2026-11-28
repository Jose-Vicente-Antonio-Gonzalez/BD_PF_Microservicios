# Próxima fase — Publicar seis microservicios en Internet

La base de datos ya está alojada en Neon. Lo que falta publicar son las **seis aplicaciones FastAPI**, no PostgreSQL. Cada servicio debe funcionar por HTTPS y acceder únicamente a su base Neon.

## Opción preparada: Render

En la raíz se incluye `render.yaml`. Define seis servicios web independientes con los puertos asignados automáticamente por Render. **No ejecutes aún el Blueprint hasta completar la seguridad del siguiente apartado.** El archivo no contiene contraseñas, hosts privados ni claves HTTP.

### 1. Preparar las credenciales antes de publicar

- Cambiar todas las contraseñas `Demo2026-*` de los usuarios de aplicación en Neon por contraseñas aleatorias distintas (solo las que se usarán en las APIs). Actualizar `DATABASE_URL` individualmente en cada servicio de Render. Estas contraseñas ya no deben estar en el documento de demostración.
- Generar claves HTTP `API_ACCESS_KEY` nuevas y largas. Para Compras e Inventarios, configurar también las claves `CATALOGO_API_KEY`; en Compras configurar `IDENTIDAD_API_KEY`.
- **No modificar sin planificación `usr_integracion_ro`**: la consulta `dblink` del servicio Reportes utiliza sus credenciales. Si se rota esa cuenta, también hay que actualizar la configuración de conexiones en `bd_reportes`.
- No subir a GitHub `.env`, la lista de credenciales, un ZIP de respaldo ni el SQL 06 editado con host/contraseña.
- Ejecutar `python comprobar_antes_de_publicar.py` desde la raíz; el chequeo es local, lee las cadenas sin imprimirlas y avisa si todavía hay claves conocidas de demostración. La revisión de Git debe hacerse adicionalmente.

### 2. Crear un repositorio de código

1. Crear un repositorio **privado** en GitHub o GitLab.
2. Subir solamente el código y `render.yaml`. Comprobar antes con `git status` y `git check-ignore` que las credenciales estén ignoradas.
3. El repositorio debe conservar las seis carpetas de `02_Microservicios/`.

### 3. Crear los servicios en Render

1. Ingresar a https://dashboard.render.com/.
2. Elegir **New → Blueprint** y conectar el repositorio.
3. Render leerá `render.yaml` y mostrará los seis servicios de tipo Web Service.
4. Cada servicio necesita `DATABASE_URL` con **su** base Neon (`bd_catalogo`, `bd_identidad`, `bd_compras`, `bd_inventarios`, `bd_ventas`, `bd_reportes`). Cada cadena debe tener SSL habilitado.
5. Cada servicio necesita su propia `API_ACCESS_KEY` robusta.
6. Durante la creación inicial, puedes colocar `{}` en `PANEL_URLS_JSON`. Después de recibir las seis URLs HTTPS definitivas, sustituirlo por **el mismo JSON** `PANEL_URLS_JSON` a los seis servicios y volver a desplegarlos si Render lo solicita.
7. Configurar `CATALOGO_API_URL` en Compras e Inventarios y `IDENTIDAD_API_URL` en Compras, con URLs públicas HTTPS. Configurar las claves correspondientes. El código solo usa HTTP entre servicios, no conexiones a otras bases. Para los servicios gratuitos que se suspenden por inactividad, el Blueprint configura `SERVICIO_HTTP_TIMEOUT=90` en Compras e Inventarios, porque el servicio externo puede tardar en despertar.
8. Abrir `https://URL_DE_CATALOGO/panel`, consultar productos y probar enlaces entre servicios.

### 4. Comprobar desde otro computador

- En un equipo distinto, abrir la URL HTTPS de Catálogo, navegar hasta Inventarios y Reportes, y consultar sin instalar Python ni pgAdmin.
- Guardar capturas de pantalla de los paneles, las respuestas de `/salud/bd`, una consulta del reporte corporativo y una prueba permitida/denegada con `X-API-Key`.
- No pegar contraseñas en las capturas ni compartir capturas de `.env`.

## Limitaciones y decisión de alojamiento

El plan gratuito de Render permite pruebas, pero **suspende instancias tras 15 minutos de inactividad**; el arranque posterior puede tardar aproximadamente un minuto. Render comparte **750 horas gratuitas por espacio de trabajo al mes**: seis servicios encendidos continuamente no caben en esa cuota. Para una demostración disponible permanentemente, considera servicios de pago o un VPS que ejecute los seis procesos con un proxy HTTPS.

Para un proyecto académico, podemos publicar primero Catálogo, comprobar la seguridad y repetir el proceso con los otros cinco. El Blueprint deja descrita la arquitectura completa, pero no garantiza que el conjunto funcione en el plan gratuito sin limitaciones.

## Pendiente de resolver antes de afirmar que está desplegado

- [ ] Rotar contraseñas y claves de aplicación.
- [ ] Preparar repositorio privado sin secretos.
- [ ] Aprovisionar los seis servicios web.
- [ ] Configurar URLs de comunicación entre servicios.
- [ ] Probar desde un segundo computador y guardar evidencias.
