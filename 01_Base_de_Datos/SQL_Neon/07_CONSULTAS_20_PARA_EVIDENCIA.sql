-- PASO 07 | BASE SELECCIONADA: bd_reportes | NO MODIFICA DATOS.
-- 20 consultas del enunciado. Para evidencia selecciona UNA consulta
-- (Q01 a Q20) con el raton y pulsa Run. Si ejecutas todo junto
-- aparecen muchos resultados; no es necesario.
-- Requiere haber completado el PASO 06 (dblink y 10 vistas).
-- =====================================================================
-- Q01. Inventario por producto y sede.
SELECT sede,almacen,producto,categoria,existencia_actual,stock_minimo,valorizacion_estimada
FROM reportes.vista_inventario_por_sede ORDER BY sede,producto;

-- Q02. Alertas de reabastecimiento.
SELECT sede,almacen,producto,existencia_actual,stock_minimo,unidades_faltantes
FROM reportes.vista_alertas_reabastecimiento
ORDER BY unidades_faltantes DESC,sede,producto;

-- Q03. Productos activos que no aparecen en el inventario de una sede.
-- La vista utiliza NOT EXISTS correlacionado.
SELECT sede,sku,producto FROM reportes.vista_productos_sin_inventario ORDER BY sede,sku;

-- Q04. Cinco productos mas vendidos por sede y mes con ROW_NUMBER().
WITH unidades AS (
 SELECT v.id_sede,DATE_TRUNC('month',v.fecha_pedido)::DATE AS mes,d.id_producto,
        SUM(d.cantidad) AS unidades_vendidas
 FROM fuentes.ventas_pedidos_venta v
 JOIN fuentes.ventas_detalle_pedido d USING(id_sede,id_pedido)
 WHERE v.estado IN ('confirmado','completado')
 GROUP BY v.id_sede,DATE_TRUNC('month',v.fecha_pedido)::DATE,d.id_producto
), ordenados AS (
 SELECT u.*,ROW_NUMBER() OVER(
   PARTITION BY u.id_sede,u.mes ORDER BY u.unidades_vendidas DESC,u.id_producto
 ) AS puesto FROM unidades u
)
SELECT s.nombre AS sede,o.mes,p.nombre AS producto,o.unidades_vendidas,o.puesto
FROM ordenados o JOIN fuentes.catalogo_sedes s ON s.id_sede=o.id_sede
JOIN fuentes.catalogo_productos p ON p.id_producto=o.id_producto
WHERE o.puesto<=5 ORDER BY s.nombre,o.mes,o.puesto;

-- Q05. Ventas mensuales y variacion vs mes anterior (LAG()).
WITH historial AS (
 SELECT v.*,LAG(v.total_ventas) OVER(PARTITION BY v.id_sede ORDER BY v.mes) AS anterior
 FROM reportes.vista_ventas_mensuales_por_sede v
)
SELECT sede,mes,total_ventas,anterior,
       ROUND(100*(total_ventas-anterior)/NULLIF(anterior,0),2) AS variacion_pct
FROM historial ORDER BY sede,mes;

-- Q06. Clientes con compras confirmadas en dos o mas sedes (HAVING).
SELECT c.id_cliente,c.nombre_completo,COUNT(DISTINCT v.id_sede) AS sedes_visitadas,
       STRING_AGG(DISTINCT s.nombre,', ' ORDER BY s.nombre) AS nombres_sedes,
       SUM(d.cantidad*d.precio_unitario)::NUMERIC(16,2) AS total_comprado
FROM fuentes.ventas_pedidos_venta v
JOIN fuentes.ventas_detalle_pedido d USING(id_sede,id_pedido)
JOIN fuentes.catalogo_clientes c ON c.id_cliente=v.id_cliente
JOIN fuentes.catalogo_sedes s ON s.id_sede=v.id_sede
WHERE v.estado IN ('confirmado','completado')
GROUP BY c.id_cliente,c.nombre_completo
HAVING COUNT(DISTINCT v.id_sede)>=2
ORDER BY sedes_visitadas DESC,total_comprado DESC;

-- Q07. Saldo real: separar detalle y pagos, sin multiplicar importes.
SELECT id_sede,id_pedido,cliente,estado,valor_total,pagos_confirmados,saldo_pendiente
FROM reportes.vista_saldos_pendientes
WHERE saldo_pendiente>0 ORDER BY saldo_pendiente DESC;

-- Q08. Pedidos con tres o mas productos diferentes.
SELECT v.id_sede,v.id_pedido,COUNT(DISTINCT d.id_producto) AS productos_diferentes,
       SUM(d.cantidad) AS unidades,
       SUM(d.cantidad*d.precio_unitario)::NUMERIC(16,2) AS importe
FROM fuentes.ventas_pedidos_venta v JOIN fuentes.ventas_detalle_pedido d USING(id_sede,id_pedido)
GROUP BY v.id_sede,v.id_pedido
HAVING COUNT(DISTINCT d.id_producto)>=3
ORDER BY productos_diferentes DESC,v.id_sede,v.id_pedido;

-- Q09. Pendientes antiguos: umbral de 30 dias (se puede modificar).
SELECT sede,id_pedido,cliente,fecha_pedido,dias_pendiente,total_pedido
FROM reportes.vista_pedidos_pendientes
WHERE dias_pendiente>30 ORDER BY dias_pendiente DESC;

-- Q10. Demanda de pedido pendiente superior a existencia del mismo almacen.
SELECT v.id_sede,v.id_pedido,d.id_producto,p.nombre AS producto,
       d.cantidad AS solicitado,COALESCE(i.existencia_actual,0) AS disponible,
       d.cantidad-COALESCE(i.existencia_actual,0) AS faltante
FROM fuentes.ventas_pedidos_venta v JOIN fuentes.ventas_detalle_pedido d USING(id_sede,id_pedido)
JOIN fuentes.catalogo_productos p ON p.id_producto=d.id_producto
LEFT JOIN fuentes.inventarios_inventarios i
 ON i.id_sede=v.id_sede AND i.id_almacen=v.id_almacen AND i.id_producto=d.id_producto
WHERE v.estado='pendiente' AND d.cantidad>COALESCE(i.existencia_actual,0)
ORDER BY faltante DESC;

-- Q11. Cumplimiento de proveedores (2 CTE independientes).
WITH solicitado AS (
 SELECT id_orden_compra,SUM(cantidad_solicitada) AS unidades_pedidas
 FROM fuentes.compras_detalle_orden_compra GROUP BY id_orden_compra
), recibido AS (
 SELECT r.id_orden_compra,SUM(dr.cantidad_recibida) AS unidades_recibidas,
        MAX(r.fecha_recepcion) AS ultima_recepcion
 FROM fuentes.compras_recepciones_compra r
 JOIN fuentes.compras_detalle_recepcion dr
 ON dr.id_recepcion=r.id_recepcion AND dr.id_orden_compra=r.id_orden_compra
 WHERE r.estado='confirmada' GROUP BY r.id_orden_compra
)
SELECT pr.razon_social AS proveedor,COUNT(*) AS total_ordenes,
       COUNT(*) FILTER(WHERE COALESCE(r.unidades_recibidas,0)>=s.unidades_pedidas
                        AND r.ultima_recepcion<=oc.fecha_estimada) AS completas_en_plazo,
       ROUND(AVG(GREATEST(r.ultima_recepcion-oc.fecha_estimada,0)) FILTER(
        WHERE COALESCE(r.unidades_recibidas,0)>=s.unidades_pedidas),2) AS retraso_promedio_dias
FROM fuentes.compras_ordenes_compra oc
JOIN fuentes.catalogo_proveedores pr ON pr.id_proveedor=oc.id_proveedor
JOIN solicitado s USING(id_orden_compra)
LEFT JOIN recibido r USING(id_orden_compra)
WHERE oc.estado<>'cancelada'
GROUP BY pr.id_proveedor,pr.razon_social ORDER BY proveedor;

-- Q12. Ordenes con cantidades solicitadas menos cantidades recibidas.
SELECT id_orden_compra,proveedor,producto,cantidad_solicitada,cantidad_recibida,cantidad_pendiente
FROM reportes.vista_compras_pendientes ORDER BY id_orden_compra,producto;

-- Q13. Transferencias despachadas, en transito.
SELECT id_transferencia,sede_origen,sede_destino,producto,
       cantidad_enviada,fecha_despacho,dias_en_transito
FROM reportes.vista_transferencias_en_transito
ORDER BY dias_en_transito DESC,id_transferencia;

-- Q14. Diferencias fisicas en transferencias recibidas.
SELECT t.id_transferencia,p.nombre AS producto,
       d.cantidad_enviada,d.cantidad_recibida,
       d.cantidad_enviada-d.cantidad_recibida AS unidades_diferencia
FROM fuentes.inventarios_transferencias t
JOIN fuentes.inventarios_detalle_transferencia d USING(id_transferencia)
JOIN fuentes.catalogo_productos p ON p.id_producto=d.id_producto
WHERE t.estado='recibida' AND d.cantidad_enviada<>d.cantidad_recibida
ORDER BY t.id_transferencia,producto;

-- Q15. Posibles redistribuciones entre sedes: excedente y deficit.
WITH por_sede AS (
 SELECT id_sede,id_producto,SUM(existencia_actual) AS existencia,
        SUM(stock_minimo) AS minimo
 FROM fuentes.inventarios_inventarios GROUP BY id_sede,id_producto
)
SELECT so.nombre AS sede_origen,sd.nombre AS sede_destino,p.nombre AS producto,
       a.existencia-a.minimo AS excedente,b.minimo-b.existencia AS faltante,
       LEAST(a.existencia-a.minimo,b.minimo-b.existencia) AS cantidad_sugerida
FROM por_sede a JOIN por_sede b ON a.id_producto=b.id_producto AND a.id_sede<>b.id_sede
JOIN fuentes.catalogo_sedes so ON so.id_sede=a.id_sede
JOIN fuentes.catalogo_sedes sd ON sd.id_sede=b.id_sede
JOIN fuentes.catalogo_productos p ON p.id_producto=a.id_producto
WHERE a.existencia>a.minimo AND b.existencia<b.minimo
ORDER BY cantidad_sugerida DESC,producto;

-- Q16. Productos con stock positivo y sin ventas recientes en 90 dias.
SELECT DISTINCT p.id_producto,p.nombre AS producto
FROM fuentes.catalogo_productos p
JOIN fuentes.inventarios_inventarios i ON i.id_producto=p.id_producto
WHERE p.estado='activo' AND i.existencia_actual>0
AND NOT EXISTS(
 SELECT 1 FROM fuentes.ventas_pedidos_venta v
 JOIN fuentes.ventas_detalle_pedido d USING(id_sede,id_pedido)
 WHERE d.id_producto=p.id_producto AND v.estado IN ('confirmado','completado')
   AND v.fecha_pedido>=CURRENT_DATE-90
) ORDER BY producto;

-- Q17. Devoluciones por mes, producto y categoria.
WITH vendidos AS (
 SELECT DATE_TRUNC('month',v.fecha_pedido)::DATE AS mes,d.id_producto,
        SUM(d.cantidad) AS unidades_vendidas
 FROM fuentes.ventas_pedidos_venta v JOIN fuentes.ventas_detalle_pedido d USING(id_sede,id_pedido)
 WHERE v.estado IN ('confirmado','completado')
 GROUP BY DATE_TRUNC('month',v.fecha_pedido)::DATE,d.id_producto
), devueltos AS (
 SELECT mes,id_producto,unidades_devueltas FROM reportes.vista_devoluciones_por_producto
)
SELECT COALESCE(v.mes,d.mes) AS mes,p.nombre AS producto,c.nombre AS categoria,
       COALESCE(v.unidades_vendidas,0) AS unidades_vendidas,
       COALESCE(d.unidades_devueltas,0) AS unidades_devueltas,
       ROUND(100.0*COALESCE(d.unidades_devueltas,0)/NULLIF(v.unidades_vendidas,0),2)
        AS porcentaje_devolucion
FROM vendidos v FULL JOIN devueltos d
 ON v.mes=d.mes AND v.id_producto=d.id_producto
JOIN fuentes.catalogo_productos p ON p.id_producto=COALESCE(v.id_producto,d.id_producto)
JOIN fuentes.catalogo_categorias c ON c.id_categoria=p.id_categoria
ORDER BY mes,producto;

-- Q18. Comparacion de surtido entre sedes, EXCEPT + INTERSECT + UNION ALL.
WITH solo_sede_1 AS (
 SELECT id_producto FROM fuentes.inventarios_inventarios WHERE id_sede=1
 EXCEPT SELECT id_producto FROM fuentes.inventarios_inventarios WHERE id_sede=2
), ambas AS (
 SELECT id_producto FROM fuentes.inventarios_inventarios WHERE id_sede=1
 INTERSECT SELECT id_producto FROM fuentes.inventarios_inventarios WHERE id_sede=2
), comparacion AS (
 SELECT 'solo_sede_1' AS tipo,id_producto FROM solo_sede_1
 UNION ALL SELECT 'en_ambas',id_producto FROM ambas
)
SELECT c.tipo,p.nombre AS producto,p.sku
FROM comparacion c JOIN fuentes.catalogo_productos p ON p.id_producto=c.id_producto
ORDER BY tipo,sku;

-- Q19. Ranking por vendedor y sede: RANK() ventana.
WITH por_empleado AS (
 SELECT v.id_sede,v.id_empleado,
        SUM(d.cantidad*d.precio_unitario)::NUMERIC(16,2) AS total_vendido
 FROM fuentes.ventas_pedidos_venta v JOIN fuentes.ventas_detalle_pedido d USING(id_sede,id_pedido)
 WHERE v.estado IN ('confirmado','completado') GROUP BY v.id_sede,v.id_empleado
)
SELECT s.nombre AS sede,e.nombre_completo AS empleado,p.total_vendido,
       RANK() OVER(PARTITION BY p.id_sede ORDER BY p.total_vendido DESC) AS puesto
FROM por_empleado p
JOIN fuentes.identidad_empleados e ON e.id_empleado=p.id_empleado
JOIN fuentes.catalogo_sedes s ON s.id_sede=p.id_sede
ORDER BY sede,puesto;

-- Q20. Consolidado CORRECTO: cada fuente se suma antes de relacionarla.
SELECT * FROM reportes.vista_reporte_corporativo ORDER BY id_sede;
