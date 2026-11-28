-- PASO 06 DEFINITIVO V2 - corrige las dos ambiguedades SQLSTATE 42702.
-- SELECCIONA bd_reportes. Solo cambia HOST y CLAVE en las lineas indicadas.
-- Si la ejecucion anterior fallo en un BEGIN, ejecuta ROLLBACK;
-- en el SQL Editor antes de volver a ejecutar este archivo completo.
-- Puedes volver a ejecutar este PASO 06: CREATE IF NOT EXISTS,
-- CREATE OR REPLACE VIEW y ON CONFLICT DO NOTHING evitan duplicaciones.
-- No repitas los pasos 00 a 05: no modifica esas bases.
-- PASO 06 | SELECCIONA bd_reportes EN EL SQL EDITOR DE NEON.
-- Ejecuta SOLO cuando los PASOS 00 a 05 hayan dado resultado correcto.
-- Este paso es el UNICO que requiere dos ediciones de valores:
--    1) HOST DIRECTO de Neon (sin -pooler, sin postgresql://).
--    2) MISMA clave fuerte de usr_integracion_ro configurada en PASO 00.
-- Se guarda en un esquema privado y la vista de Reportes no expone la clave.
-- CUIDADO: SQL Editor guarda historial; no compartas este archivo editado.
-- Si cambiaste contrasena, actualiza PASO 00 y esta configuracion.
-- No se utiliza CREATE SERVER ni dblink_fdw: es compatibilidad de Neon.
-- =====================================================================
BEGIN;
DO $$ BEGIN IF current_database()<>'bd_reportes' THEN
 RAISE EXCEPTION 'Selecciona bd_reportes antes de ejecutar este archivo';
END IF; END $$;

CREATE SCHEMA IF NOT EXISTS fuentes;
CREATE SCHEMA IF NOT EXISTS reportes;
CREATE SCHEMA IF NOT EXISTS privado_dblink;
REVOKE ALL ON SCHEMA privado_dblink FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE EXTENSION IF NOT EXISTS dblink WITH SCHEMA public;

-- La tabla de configuracion es privada: no dar permisos a los lectores.
CREATE TABLE IF NOT EXISTS privado_dblink.configuracion (
 id SMALLINT PRIMARY KEY CHECK(id=1),
 host TEXT NOT NULL,
 clave TEXT NOT NULL
);
REVOKE ALL ON privado_dblink.configuracion FROM PUBLIC;

INSERT INTO privado_dblink.configuracion(id,host,clave) VALUES
(1,'CAMBIA_POR_TU_HOST_DIRECTO_DE_NEON','CAMBIA_ESTA_CLAVE_POR_32_CARACTERES_ALEATORIOS')
ON CONFLICT (id) DO NOTHING;

-- Creamos UNA vista de conexion para cada fuente (5 bases).
-- Los datos de cada microservicio se consultan por una cuenta SOLO SELECT.
CREATE TABLE IF NOT EXISTS privado_dblink.conexiones (
 nombre TEXT PRIMARY KEY,
 conninfo TEXT NOT NULL
);
REVOKE ALL ON privado_dblink.conexiones FROM PUBLIC;
INSERT INTO privado_dblink.conexiones(nombre,conninfo)
SELECT 'enlace_' || x.basedatos,
 format('host=%s port=5432 dbname=%s user=usr_integracion_ro password=%s sslmode=require connect_timeout=15',
 cfg.host,'bd_'||x.basedatos,cfg.clave)
FROM (VALUES ('catalogo'),('identidad'),('compras'),('inventarios'),('ventas')) AS x(basedatos)
CROSS JOIN privado_dblink.configuracion cfg
WHERE TRUE
ON CONFLICT (nombre) DO NOTHING;

-- Prueba de las CINCO conexiones antes de crear las 20 vistas remotas.
-- Si no hay conexion, el script se revierte completo por ROLLBACK.
DO $$
DECLARE
    v_nombre_enlace TEXT;
    v_resultado INTEGER;
BEGIN
    FOR v_nombre_enlace IN
        SELECT c.nombre
        FROM privado_dblink.conexiones AS c
        ORDER BY c.nombre
    LOOP
        SELECT x.valor INTO v_resultado
        FROM public.dblink(
            (
                SELECT c.conninfo
                FROM privado_dblink.conexiones AS c
                WHERE c.nombre = v_nombre_enlace
            ),
            'SELECT 1::integer'
        ) AS x(valor INTEGER);

        IF v_resultado IS DISTINCT FROM 1 THEN
            RAISE EXCEPTION 'Enlace dblink % no respondio', v_nombre_enlace;
        END IF;
    END LOOP;
END $$;

-- 20 VISTAS REMOTAS TIPADAS: un solo nombre para cada tabla de origen.
CREATE OR REPLACE VIEW fuentes.catalogo_sedes AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_catalogo'),
     'SELECT id_sede, nombre, ciudad, tipo_sede, estado FROM catalogo.sedes')
 AS remoto(id_sede integer, nombre varchar(80), ciudad varchar(70), tipo_sede varchar(20), estado varchar(15));

CREATE OR REPLACE VIEW fuentes.catalogo_almacenes AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_catalogo'),
     'SELECT id_almacen, id_sede, nombre, tipo_almacen FROM catalogo.almacenes')
 AS remoto(id_almacen integer, id_sede integer, nombre varchar(80), tipo_almacen varchar(20));

CREATE OR REPLACE VIEW fuentes.catalogo_categorias AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_catalogo'),
     'SELECT id_categoria, nombre FROM catalogo.categorias')
 AS remoto(id_categoria integer, nombre varchar(80));

CREATE OR REPLACE VIEW fuentes.catalogo_productos AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_catalogo'),
     'SELECT id_producto, sku, nombre, id_categoria, precio_lista, estado FROM catalogo.productos')
 AS remoto(id_producto integer, sku varchar(30), nombre varchar(120), id_categoria integer, precio_lista numeric(12,2), estado varchar(15));

CREATE OR REPLACE VIEW fuentes.catalogo_proveedores AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_catalogo'),
     'SELECT id_proveedor, razon_social FROM catalogo.proveedores')
 AS remoto(id_proveedor integer, razon_social varchar(120));

CREATE OR REPLACE VIEW fuentes.catalogo_clientes AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_catalogo'),
     'SELECT id_cliente, nombre_completo FROM catalogo.clientes')
 AS remoto(id_cliente integer, nombre_completo varchar(120));

CREATE OR REPLACE VIEW fuentes.catalogo_producto_proveedor AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_catalogo'),
     'SELECT id_producto, id_proveedor FROM catalogo.producto_proveedor')
 AS remoto(id_producto integer, id_proveedor integer);

CREATE OR REPLACE VIEW fuentes.identidad_empleados AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_identidad'),
     'SELECT id_empleado, id_sede, nombre_completo, cargo, estado FROM identidad.v_empleados_lectura')
 AS remoto(id_empleado integer, id_sede integer, nombre_completo varchar(120), cargo varchar(70), estado varchar(15));

CREATE OR REPLACE VIEW fuentes.compras_ordenes_compra AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_compras'),
     'SELECT id_orden_compra, id_proveedor, id_almacen_destino, id_empleado, fecha_orden, fecha_estimada, estado FROM compras.ordenes_compra')
 AS remoto(id_orden_compra integer, id_proveedor integer, id_almacen_destino integer, id_empleado integer, fecha_orden date, fecha_estimada date, estado varchar(15));

CREATE OR REPLACE VIEW fuentes.compras_detalle_orden_compra AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_compras'),
     'SELECT id_orden_compra, id_producto, cantidad_solicitada, costo_unitario FROM compras.detalle_orden_compra')
 AS remoto(id_orden_compra integer, id_producto integer, cantidad_solicitada integer, costo_unitario numeric(12,2));

CREATE OR REPLACE VIEW fuentes.compras_recepciones_compra AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_compras'),
     'SELECT id_recepcion, id_orden_compra, fecha_recepcion, estado FROM compras.recepciones_compra')
 AS remoto(id_recepcion integer, id_orden_compra integer, fecha_recepcion date, estado varchar(15));

CREATE OR REPLACE VIEW fuentes.compras_detalle_recepcion AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_compras'),
     'SELECT id_recepcion, id_orden_compra, id_producto, cantidad_recibida FROM compras.detalle_recepcion')
 AS remoto(id_recepcion integer, id_orden_compra integer, id_producto integer, cantidad_recibida integer);

CREATE OR REPLACE VIEW fuentes.inventarios_inventarios AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_inventarios'),
     'SELECT id_sede, id_almacen, id_producto, existencia_actual, stock_minimo, fecha_actualizacion FROM inventarios.inventarios')
 AS remoto(id_sede integer, id_almacen integer, id_producto integer, existencia_actual integer, stock_minimo integer, fecha_actualizacion timestamp);

CREATE OR REPLACE VIEW fuentes.inventarios_transferencias AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_inventarios'),
     'SELECT id_transferencia, id_almacen_origen, id_almacen_destino, fecha_solicitud, fecha_despacho, fecha_recepcion, estado FROM inventarios.transferencias')
 AS remoto(id_transferencia integer, id_almacen_origen integer, id_almacen_destino integer, fecha_solicitud date, fecha_despacho date, fecha_recepcion date, estado varchar(15));

CREATE OR REPLACE VIEW fuentes.inventarios_detalle_transferencia AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_inventarios'),
     'SELECT id_transferencia, id_producto, cantidad_enviada, cantidad_recibida FROM inventarios.detalle_transferencia')
 AS remoto(id_transferencia integer, id_producto integer, cantidad_enviada integer, cantidad_recibida integer);

CREATE OR REPLACE VIEW fuentes.ventas_pedidos_venta AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_ventas'),
     'SELECT id_sede, id_pedido, id_almacen, id_cliente, id_empleado, fecha_pedido, estado FROM ventas.pedidos_venta')
 AS remoto(id_sede integer, id_pedido bigint, id_almacen integer, id_cliente integer, id_empleado integer, fecha_pedido date, estado varchar(15));

CREATE OR REPLACE VIEW fuentes.ventas_detalle_pedido AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_ventas'),
     'SELECT id_sede, id_pedido, id_producto, cantidad, precio_unitario FROM ventas.detalle_pedido')
 AS remoto(id_sede integer, id_pedido bigint, id_producto integer, cantidad integer, precio_unitario numeric(12,2));

CREATE OR REPLACE VIEW fuentes.ventas_pagos AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_ventas'),
     'SELECT id_pago, id_sede, id_pedido, fecha_pago, valor, medio_pago, estado FROM ventas.pagos')
 AS remoto(id_pago bigint, id_sede integer, id_pedido bigint, fecha_pago date, valor numeric(12,2), medio_pago varchar(20), estado varchar(15));

CREATE OR REPLACE VIEW fuentes.ventas_devoluciones AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_ventas'),
     'SELECT id_devolucion, id_sede, id_pedido, fecha_solicitud, motivo, estado FROM ventas.devoluciones')
 AS remoto(id_devolucion integer, id_sede integer, id_pedido bigint, fecha_solicitud date, motivo varchar(200), estado varchar(15));

CREATE OR REPLACE VIEW fuentes.ventas_detalle_devolucion AS
SELECT * FROM public.dblink((SELECT conninfo FROM privado_dblink.conexiones WHERE nombre = 'enlace_ventas'),
     'SELECT id_devolucion, id_sede, id_pedido, id_producto, cantidad, condicion_producto FROM ventas.detalle_devolucion')
 AS remoto(id_devolucion integer, id_sede integer, id_pedido bigint, id_producto integer, cantidad integer, condicion_producto varchar(20));

-- 10 VISTAS CORPORATIVAS OBLIGATORIAS DEL PROYECTO
CREATE OR REPLACE VIEW reportes.vista_inventario_por_sede AS
SELECT i.id_sede,s.nombre AS sede,i.id_almacen,a.nombre AS almacen,
       i.id_producto,p.sku,p.nombre AS producto,c.nombre AS categoria,
       i.existencia_actual,i.stock_minimo,
       (i.existencia_actual*p.precio_lista)::NUMERIC(16,2) AS valorizacion_estimada,
       i.fecha_actualizacion
FROM fuentes.inventarios_inventarios i
JOIN fuentes.catalogo_sedes s ON s.id_sede=i.id_sede
JOIN fuentes.catalogo_almacenes a ON a.id_almacen=i.id_almacen
JOIN fuentes.catalogo_productos p ON p.id_producto=i.id_producto
JOIN fuentes.catalogo_categorias c ON c.id_categoria=p.id_categoria;

CREATE OR REPLACE VIEW reportes.vista_alertas_reabastecimiento AS
SELECT v.*,GREATEST(v.stock_minimo-v.existencia_actual,0) AS unidades_faltantes
FROM reportes.vista_inventario_por_sede v
WHERE v.existencia_actual=0 OR v.existencia_actual<v.stock_minimo;

CREATE OR REPLACE VIEW reportes.vista_productos_sin_inventario AS
SELECT s.id_sede,s.nombre AS sede,p.id_producto,p.sku,p.nombre AS producto
FROM fuentes.catalogo_sedes s CROSS JOIN fuentes.catalogo_productos p
WHERE s.estado='activa' AND p.estado='activo'
AND NOT EXISTS(
 SELECT 1 FROM fuentes.inventarios_inventarios i
 WHERE i.id_sede=s.id_sede AND i.id_producto=p.id_producto
);

CREATE OR REPLACE VIEW reportes.vista_ventas_mensuales_por_sede AS
SELECT v.id_sede,s.nombre AS sede,DATE_TRUNC('month',v.fecha_pedido)::DATE AS mes,
       COUNT(DISTINCT v.id_pedido) AS pedidos_vendidos,
       SUM(d.cantidad*d.precio_unitario)::NUMERIC(16,2) AS total_ventas
FROM fuentes.ventas_pedidos_venta v
JOIN fuentes.ventas_detalle_pedido d
  ON d.id_sede=v.id_sede AND d.id_pedido=v.id_pedido
JOIN fuentes.catalogo_sedes s ON s.id_sede=v.id_sede
WHERE v.estado IN ('confirmado','completado')
GROUP BY v.id_sede,s.nombre,DATE_TRUNC('month',v.fecha_pedido)::DATE;

CREATE OR REPLACE VIEW reportes.vista_pedidos_pendientes AS
SELECT v.id_sede,v.id_pedido,s.nombre AS sede,v.id_almacen,
       v.id_cliente,c.nombre_completo AS cliente,v.fecha_pedido,
       COALESCE(SUM(d.cantidad*d.precio_unitario),0)::NUMERIC(16,2) AS total_pedido,
       CURRENT_DATE-v.fecha_pedido AS dias_pendiente
FROM fuentes.ventas_pedidos_venta v
JOIN fuentes.catalogo_sedes s ON s.id_sede=v.id_sede
JOIN fuentes.catalogo_clientes c ON c.id_cliente=v.id_cliente
LEFT JOIN fuentes.ventas_detalle_pedido d
  ON d.id_sede=v.id_sede AND d.id_pedido=v.id_pedido
WHERE v.estado='pendiente'
GROUP BY v.id_sede,v.id_pedido,s.nombre,v.id_almacen,v.id_cliente,c.nombre_completo,v.fecha_pedido;

CREATE OR REPLACE VIEW reportes.vista_saldos_pendientes AS
WITH importe AS (
 SELECT id_sede,id_pedido,SUM(cantidad*precio_unitario)::NUMERIC(16,2) AS valor_total
 FROM fuentes.ventas_detalle_pedido GROUP BY id_sede,id_pedido
), pagos_confirmados AS (
 SELECT id_sede,id_pedido,SUM(valor)::NUMERIC(16,2) AS total_pagado
 FROM fuentes.ventas_pagos WHERE estado='confirmado' GROUP BY id_sede,id_pedido
)
SELECT v.id_sede,v.id_pedido,v.fecha_pedido,v.estado,
       c.nombre_completo AS cliente,
       COALESCE(i.valor_total,0)::NUMERIC(16,2) AS valor_total,
       COALESCE(p.total_pagado,0)::NUMERIC(16,2) AS pagos_confirmados,
       GREATEST(COALESCE(i.valor_total,0)-COALESCE(p.total_pagado,0),0)::NUMERIC(16,2)
        AS saldo_pendiente
FROM fuentes.ventas_pedidos_venta v
JOIN fuentes.catalogo_clientes c ON c.id_cliente=v.id_cliente
LEFT JOIN importe i ON i.id_sede=v.id_sede AND i.id_pedido=v.id_pedido
LEFT JOIN pagos_confirmados p ON p.id_sede=v.id_sede AND p.id_pedido=v.id_pedido
WHERE v.estado<>'cancelado';

CREATE OR REPLACE VIEW reportes.vista_compras_pendientes AS
WITH recibidas AS (
 SELECT r.id_orden_compra,dr.id_producto,SUM(dr.cantidad_recibida) AS cantidad_recibida
 FROM fuentes.compras_recepciones_compra r
 JOIN fuentes.compras_detalle_recepcion dr
   ON dr.id_recepcion=r.id_recepcion AND dr.id_orden_compra=r.id_orden_compra
 WHERE r.estado='confirmada'
 GROUP BY r.id_orden_compra,dr.id_producto
)
SELECT oc.id_orden_compra,pr.razon_social AS proveedor,
       oc.id_almacen_destino,oc.fecha_orden,oc.fecha_estimada,oc.estado,
       d.id_producto,p.nombre AS producto,d.cantidad_solicitada,
       COALESCE(r.cantidad_recibida,0) AS cantidad_recibida,
       GREATEST(d.cantidad_solicitada-COALESCE(r.cantidad_recibida,0),0) AS cantidad_pendiente,
       d.costo_unitario
FROM fuentes.compras_ordenes_compra oc
JOIN fuentes.compras_detalle_orden_compra d ON d.id_orden_compra=oc.id_orden_compra
JOIN fuentes.catalogo_proveedores pr ON pr.id_proveedor=oc.id_proveedor
JOIN fuentes.catalogo_productos p ON p.id_producto=d.id_producto
LEFT JOIN recibidas r
  ON r.id_orden_compra=d.id_orden_compra AND r.id_producto=d.id_producto
WHERE oc.estado<>'cancelada' AND d.cantidad_solicitada>COALESCE(r.cantidad_recibida,0);

CREATE OR REPLACE VIEW reportes.vista_transferencias_en_transito AS
SELECT t.id_transferencia,t.fecha_solicitud,t.fecha_despacho,
       so.id_sede AS id_sede_origen,so.nombre AS sede_origen,
       sd.id_sede AS id_sede_destino,sd.nombre AS sede_destino,
       ao.nombre AS almacen_origen,ad.nombre AS almacen_destino,
       d.id_producto,p.nombre AS producto,d.cantidad_enviada,
       CURRENT_DATE-t.fecha_despacho AS dias_en_transito
FROM fuentes.inventarios_transferencias t
JOIN fuentes.inventarios_detalle_transferencia d
  ON d.id_transferencia=t.id_transferencia
JOIN fuentes.catalogo_productos p ON p.id_producto=d.id_producto
JOIN fuentes.catalogo_almacenes ao ON ao.id_almacen=t.id_almacen_origen
JOIN fuentes.catalogo_almacenes ad ON ad.id_almacen=t.id_almacen_destino
JOIN fuentes.catalogo_sedes so ON so.id_sede=ao.id_sede
JOIN fuentes.catalogo_sedes sd ON sd.id_sede=ad.id_sede
WHERE t.estado='despachada' AND t.fecha_recepcion IS NULL;

CREATE OR REPLACE VIEW reportes.vista_devoluciones_por_producto AS
SELECT DATE_TRUNC('month',dv.fecha_solicitud)::DATE AS mes,
       dd.id_producto,p.nombre AS producto,c.id_categoria,c.nombre AS categoria,
       SUM(dd.cantidad) AS unidades_devueltas
FROM fuentes.ventas_devoluciones dv
JOIN fuentes.ventas_detalle_devolucion dd
  ON dd.id_devolucion=dv.id_devolucion
 AND dd.id_sede=dv.id_sede
 AND dd.id_pedido=dv.id_pedido
JOIN fuentes.catalogo_productos p ON p.id_producto=dd.id_producto
JOIN fuentes.catalogo_categorias c ON c.id_categoria=p.id_categoria
WHERE dv.estado IN ('aprobada','recibida')
GROUP BY DATE_TRUNC('month',dv.fecha_solicitud)::DATE,
         dd.id_producto,p.nombre,c.id_categoria,c.nombre;

CREATE OR REPLACE VIEW reportes.vista_reporte_corporativo AS
WITH inv AS (
 SELECT i.id_sede,COUNT(DISTINCT i.id_producto) FILTER(WHERE p.estado='activo') AS productos_activos,
        SUM(i.existencia_actual) AS unidades_inventario
 FROM fuentes.inventarios_inventarios i
 JOIN fuentes.catalogo_productos p ON p.id_producto=i.id_producto
 GROUP BY i.id_sede
), pendientes AS (
 SELECT id_sede,COUNT(*) FILTER(WHERE estado='pendiente') AS pedidos_pendientes
 FROM fuentes.ventas_pedidos_venta GROUP BY id_sede
), ven AS (
 SELECT v.id_sede,SUM(d.cantidad*d.precio_unitario)::NUMERIC(16,2) AS ventas_confirmadas
 FROM fuentes.ventas_pedidos_venta v
 JOIN fuentes.ventas_detalle_pedido d
  ON d.id_sede=v.id_sede AND d.id_pedido=v.id_pedido
 WHERE v.estado IN ('confirmado','completado') GROUP BY v.id_sede
), com AS (
 SELECT a.id_sede,COUNT(DISTINCT o.id_orden_compra) AS ordenes_compra,
        SUM(d.cantidad_solicitada*d.costo_unitario)::NUMERIC(16,2) AS importe_compras
 FROM fuentes.compras_ordenes_compra o
 JOIN fuentes.catalogo_almacenes a ON a.id_almacen=o.id_almacen_destino
 JOIN fuentes.compras_detalle_orden_compra d ON d.id_orden_compra=o.id_orden_compra
 WHERE o.estado<>'cancelada' GROUP BY a.id_sede
), tra AS (
 SELECT id_sede,COUNT(DISTINCT id_transferencia) AS transferencias
 FROM (
  SELECT a.id_sede,t.id_transferencia FROM fuentes.inventarios_transferencias t
  JOIN fuentes.catalogo_almacenes a ON a.id_almacen=t.id_almacen_origen
  UNION ALL
  SELECT a.id_sede,t.id_transferencia FROM fuentes.inventarios_transferencias t
  JOIN fuentes.catalogo_almacenes a ON a.id_almacen=t.id_almacen_destino
 ) movimientos GROUP BY id_sede
)
SELECT s.id_sede,s.nombre AS sede,s.tipo_sede,
       COALESCE(inv.productos_activos,0) AS productos_activos,
       COALESCE(inv.unidades_inventario,0) AS unidades_inventario,
       COALESCE(ven.ventas_confirmadas,0)::NUMERIC(16,2) AS ventas_confirmadas,
       COALESCE(pendientes.pedidos_pendientes,0) AS pedidos_pendientes,
       COALESCE(com.ordenes_compra,0) AS ordenes_compra,
       COALESCE(com.importe_compras,0)::NUMERIC(16,2) AS importe_compras,
       COALESCE(tra.transferencias,0) AS transferencias
FROM fuentes.catalogo_sedes s
LEFT JOIN inv ON inv.id_sede=s.id_sede
LEFT JOIN pendientes ON pendientes.id_sede=s.id_sede
LEFT JOIN ven ON ven.id_sede=s.id_sede
LEFT JOIN com ON com.id_sede=s.id_sede
LEFT JOIN tra ON tra.id_sede=s.id_sede;

GRANT USAGE ON SCHEMA reportes,fuentes TO rol_reportes_consulta,rol_auditor;
GRANT SELECT ON ALL TABLES IN SCHEMA reportes,fuentes TO rol_reportes_consulta,rol_auditor;
COMMIT;

-- COMPROBACION: 4 sedes -> dblink funciona.
SELECT * FROM fuentes.catalogo_sedes ORDER BY id_sede;

-- COMPROBACION: la base central muestra 4 sedes.
SELECT * FROM reportes.vista_reporte_corporativo ORDER BY id_sede;
