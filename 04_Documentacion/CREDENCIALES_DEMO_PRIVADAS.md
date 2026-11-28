# Credenciales de demostración — **ARCHIVO PRIVADO**

**Proyecto:** Empresa Comercial / Neon / FastAPI.  **Uso:** pruebas académicas en una rama de Neon desechable.  **Estado:** propuesta; se activan únicamente después de ejecutar el SQL `08_CONTRASENAS_DEMO_OPCIONAL.sql`.

> **No subir este archivo a GitHub, no enviarlo al profesor ni incluirlo en un repositorio público.** Estas claves siguen un patrón deliberadamente fácil de memorizar y por eso **no son seguras para un despliegue accesible por Internet**. Antes de publicar las API o usar datos reales, cambiar todas por contraseñas aleatorias diferentes y actualizar las variables de entorno.

## Credenciales de los usuarios de prueba

La nomenclatura es `Demo2026-` + nombre corto + `!`. Ejemplo: el usuario de Catálogo utiliza `Demo2026-Catalogo!`.

| Microservicio / propósito | Usuario LOGIN | Base permitida | Contraseña de prueba |
|---|---|---|---|
| API Catálogo | `usr_catalogo_app` | `bd_catalogo` | `Demo2026-Catalogo!` |
| API Identidad | `usr_identidad_app` | `bd_identidad` | `Demo2026-Identidad!` |
| API Compras | `usr_compras_app` | `bd_compras` | `Demo2026-Compras!` |
| API Inventarios | `usr_inventarios_app` | `bd_inventarios` | `Demo2026-Inventarios!` |
| API Ventas | `usr_ventas_app` | `bd_ventas` | `Demo2026-Ventas!` |
| API Reportes | `usr_reportes_app` | `bd_reportes` | `Demo2026-Reportes!` |
| Prueba permisos sede 1 | `usr_vendedor_sede_1` | `bd_ventas` | `Demo2026-Sede1!` |
| Prueba permisos sede 2 | `usr_vendedor_sede_2` | `bd_ventas` | `Demo2026-Sede2!` |
| Prueba permisos sede 3 | `usr_vendedor_sede_3` | `bd_ventas` | `Demo2026-Sede3!` |
| Prueba permisos sede 4 | `usr_vendedor_sede_4` | `bd_ventas` | `Demo2026-Sede4!` |
| Prueba solo lectura auditor | `usr_auditor_app` | `bd_reportes` | `Demo2026-Auditor!` |

## Cuenta de integración `dblink` — NO MODIFICADA

| Usuario | Bases de lectura | Contraseña | Motivo |
|---|---|---|---|
| `usr_integracion_ro` | Catálogo, Identidad, Compras, Inventarios, Ventas | **Mantener la ya configurada en el paso 00**; no se escribe aquí | Las vistas de `bd_reportes` utilizan esta cuenta. Cambiarla sin actualizar las conexiones rompería la integración. |

## Grupos de privilegios sin contraseña

Los roles `rol_catalogo_editor`, `rol_identidad_editor`, `rol_compras_editor`, `rol_inventarios_editor`, `rol_ventas_editor`, `rol_reportes_consulta`, `rol_auditor` y `rol_vendedor_sede_1..4` son de tipo **NOLOGIN**: agrupan permisos, pero no inician sesión. Las contraseñas van en los usuarios `usr_*`, **no en los grupos `rol_*`**.

## Cómo usar el registro con FastAPI

1. Neon Console > SQL Editor > seleccionar `neondb` > ejecutar **solo el paso 08**.
2. En `02_Microservicios/catalogo/.env`, `DATABASE_URL` debe usar `usr_catalogo_app` y `Demo2026-Catalogo!`. Obtén el host real de Neon pulsando **Connect** y eligiendo la base `bd_catalogo` y el rol indicado.
3. `API_ACCESS_KEY` es una contraseña **distinta** para llamar al servicio HTTP desde Swagger. Usa un valor privado distinto y no lo incluyas en esta tabla.
4. Cuando crees otro microservicio, consulta la fila de su `usr_*` y crea **su propia** URL de conexión, apuntando a **su** `bd_*`.
5. No modificar `06_REPORTES...` ni `usr_integracion_ro` si reportes ya funciona.

## Cuando se publique el proyecto

- [ ] Cambiar las contraseñas de los 11 usuarios por valores únicos y aleatorios.
- [ ] Actualizar todas las `DATABASE_URL` o secretos del alojamiento, sin compartirlos.
- [ ] Mantener `usr_integracion_ro` como lector de mínimo privilegio y rotar su contraseña actualizando simultáneamente los enlaces.
- [ ] No conservar este archivo con contraseñas de demostración dentro de la versión pública del proyecto.
- [ ] Revisar quién puede acceder a Neon y a las API expuestas.
