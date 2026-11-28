# Publicación desde otro computador (fase siguiente, NO desplegado aún)

## Por qué todavía no funciona desde otro computador

`http://127.0.0.1:8001` es un servicio local en el equipo donde ejecutas FastAPI.
El servidor Neon está en Internet, pero **eso no publica automáticamente la API**.

## Qué haremos después de validar Catálogo

1. Publicar el código Python en un repositorio sin archivos `.env`.
2. Seleccionar un hosting compatible con procesos Python/ASGI y HTTPS.
3. Configurar `DATABASE_URL` y `API_ACCESS_KEY` como **secretos del hosting** (nunca pegarlos en el repositorio).
4. Definir comando de arranque: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   desde el directorio del microservicio.
5. Comprobar `/salud`, `/salud/bd` y `/docs` en la URL HTTPS pública.
6. Reemplazar la clave única de práctica por autenticación y autorización por usuarios/roles antes de publicar las operaciones de negocio.
7. Repetir para las otras cinco API, una por base y con su propia cadena de conexión.

El hosting puede suspender instancias gratuitas por inactividad y Neon también puede
entrar en reposo. La disponibilidad remota depende de ambos servicios y su plan.
No se garantiza servicio 24/7 sin verificar la configuración y disponibilidad real.
