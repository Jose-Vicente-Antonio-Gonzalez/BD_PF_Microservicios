# 03. Operaciones, integración y pruebas

## Operaciones implementadas

Las rutas `/api/...` requieren la clave de acceso HTTP del servicio correspondiente; las rutas `/salud` y `/salud/bd` permiten comprobar el estado.

| Servicio | Consultas representativas (GET) | Escritura de prueba (POST) |
|---|---|---|
| Catálogo | `/api/catalogo/productos`, `/categorias`, `/sedes`, `/proveedores` bajo el prefijo `/api/catalogo` | `/api/catalogo/productos` |
| Identidad | `/api/identidad/empleados`, `/usuarios`, `/auditoria` | `/api/identidad/auditoria` |
| Compras | `/api/compras/ordenes`, `/recepciones` | `/api/compras/ordenes` |
| Inventarios | `/api/inventarios/existencias`, `/alertas`, `/fragmentos`, `/transferencias` | `/api/inventarios/existencias` |
| Ventas | `/api/ventas/pedidos`, `/pagos`, `/devoluciones` | `/api/ventas/pagos` |
| Reportes | `/api/reportes/vistas`, `/api/reportes/vista/{nombre_vista}` | No admite escritura |

El registro de Catálogo crea un **producto**, no inventario disponible. Para registrar existencia se utiliza Inventarios, que valida referencias en Catálogo por HTTP y escribe en `bd_inventarios`.

## Tres verificaciones esenciales

1. **API frente a Neon:** en cada panel pulsa «Comprobar conexión con Neon». `GET /salud/bd` devuelve la base del servicio y un conteo; no cambia datos.
2. **Autorización HTTP:** intenta una consulta protegida con clave correcta y otra sin clave; debe autorizar o rechazar de acuerdo con `X-API-Key`.
3. **Integración:** consulta el Consolidado por sede desde Reportes. Esa API ejecuta una vista de `bd_reportes` y sus `dblink` leen las bases operativas. En Compras/Inventarios, la validación de Catálogo/Identidad ocurre mediante HTTP.

## Pruebas de integridad para la sustentación

- Validar una inserción con SKU único y un intento de duplicar ese SKU.
- Probar que un CHECK rechaza cantidades negativas.
- Comprobar una clave foránea inexistente en una relación local.
- Demostrar los fragmentos reales de dos sedes y la unificación de inventarios de cuatro sedes.
- Ejecutar las veinte consultas SQL obligatorias, guardar un resultado y una breve interpretación de cada una.
- Verificar dos operaciones autorizadas y dos denegadas utilizando roles diferentes.
- Comparar sedes con EXCEPT o INTERSECT y demostrar funciones de ventana.
- Consultar el reporte corporativo comprobando que no duplica cantidades.

Los registros iniciales eran 80 productos, 20 empleados, 60 órdenes, 309 filas de inventario y 300 pedidos; esos valores pueden haber cambiado durante las pruebas de escritura.

## Evidencia recomendada

Guardar en `04_Documentacion/Evidencias/` capturas de:

- SQL Editor: las seis bases y las 20 consultas.
- Las cuatro particiones de Inventarios y las cuatro de Pedidos (mediante SQL y consulta de fragmentos).
- `VERIFICAR_TODO.bat` y las seis respuestas `/salud/bd`.
- Un registro creado desde Catálogo y su posterior consulta desde Neon.
- Reportes ejecutando el consolidado, con resultados en múltiples sedes.
- Acceso permitido y rechazado de acuerdo con la clave HTTP y permisos SQL.

**No incluir** contraseñas, URL privadas con credenciales ni capturas de `.env`.
