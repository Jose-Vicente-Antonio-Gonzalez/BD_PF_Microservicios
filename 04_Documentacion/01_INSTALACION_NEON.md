# 01. Instalación de PostgreSQL en Neon

## Resultado obtenido

El proyecto utiliza un mismo proyecto de Neon con **seis bases de datos PostgreSQL independientes**, una por servicio. Las bases no son seis esquemas dentro de una sola base.

| Base de datos | Propietario lógico | Contenido principal |
|---|---|---|
| `bd_catalogo` | Catálogo y Terceros | Sedes, almacenes, productos, categorías, proveedores y clientes |
| `bd_identidad` | Identidad y Accesos | Empleados, usuarios y auditoría |
| `bd_compras` | Compras y Abastecimiento | Órdenes, detalles y recepciones |
| `bd_inventarios` | Inventarios y Transferencias | Existencias, fragmentación por sede y traslados |
| `bd_ventas` | Ventas y Pagos | Pedidos, pagos, devoluciones y fragmentación por sede |
| `bd_reportes` | Reportes Corporativos | Vistas de solo lectura y consultas consolidadas mediante `dblink` |

## Orden de instalación que se siguió

| Orden | Archivo | Base seleccionada en Neon SQL Editor |
|---|---|---|
| 00 | `00_CREAR_BASES_Y_ROLES.sql` | `neondb` |
| 01 | `01_CATALOGO_TABLAS_Y_DATOS.sql` | `bd_catalogo` |
| 02 | `02_IDENTIDAD_TABLAS_Y_DATOS.sql` | `bd_identidad` |
| 03 | `03_COMPRAS_TABLAS_Y_DATOS.sql` | `bd_compras` |
| 04 | `04_INVENTARIOS_TABLAS_Y_DATOS.sql` | `bd_inventarios` |
| 05 | `05_VENTAS_TABLAS_Y_DATOS.sql` | `bd_ventas` |
| 06 | `06_REPORTES_DBLINK_Y_10_VISTAS_CORREGIDO_V2.sql` | `bd_reportes` |
| 07 | `07_CONSULTAS_20_PARA_EVIDENCIA.sql` | `bd_reportes` |
| 08 | `08_CONTRASENAS_DEMO_OPCIONAL.sql` | `neondb` (configuración de usuarios de prueba) |

**Importante:** el paso 06 utilizado fue la versión corregida V2, que resuelve ambigüedades de columnas y variables. El proyecto ya está instalado; estos archivos se guardan como respaldo y evidencia, **no deben volver a ejecutarse** sobre las tablas con datos.

## Lo que implementa la capa de datos

- Tablas operativas con PK, FK locales, UNIQUE, NOT NULL y CHECK.
- Fragmentación física por sede en inventarios y pedidos de venta.
- Usuarios PostgreSQL de cada servicio, grupos de permisos y una cuenta de integración de lectura.
- En `bd_reportes`: vistas de origen consultadas mediante `dblink` y diez vistas corporativas.
- Veinte consultas obligatorias para demostrar agregaciones, subconsultas, CTE, funciones de ventana y conjuntos.

## Verificación básica en SQL Editor

Selecciona `bd_reportes` y revisa las vistas:

```sql
SELECT table_schema, COUNT(*) AS cantidad
FROM information_schema.views
WHERE table_schema IN ('fuentes', 'reportes')
GROUP BY table_schema
ORDER BY table_schema;
```

Se esperan 20 vistas en `fuentes` y 10 en `reportes`, si el esquema no ha cambiado. El archivo 07 debe devolver resultados para las veinte consultas. Esto comprueba lectura e integración; las pruebas negativas de roles y restricciones requieren evidencias independientes.

**Seguridad:** no compartas las URL de PostgreSQL con sus contraseñas; el archivo SQL 06 de tu equipo podría contener la clave técnica de `dblink`. Antes de publicar los servicios, cambia las claves de demostración.
