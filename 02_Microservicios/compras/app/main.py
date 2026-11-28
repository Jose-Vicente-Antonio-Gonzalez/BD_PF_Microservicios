"""Compras y Abastecimiento: cabecera y detalle se guardan en UNA transacción.

Los IDs de catálogo/identidad son referencias EXTERNAS (no FK entre bases).
En esta etapa se documentan y deben verificarse con los otros servicios;
la API didáctica no garantiza integridad global entre bases diferentes.
"""
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from app.db import get_connection
from app.seguridad import verificar_api_key
from app.modelos import OrdenCompraNueva
from app.comunicacion import validar_referencias

app=FastAPI(title='Empresa Comercial | Compras y Abastecimiento',
  description='Microservicio de bd_compras: órdenes, detalles y recepciones. Abre **/panel** para la práctica.',
  version='0.3.0')

@app.get('/',tags=['Introducción'])
def inicio():return {'servicio':'compras','panel':'/panel','conexion_neon':'/salud/bd'}
@app.get('/panel',tags=['Introducción'],summary='Interfaz en español')
def panel():return FileResponse(Path(__file__).with_name('panel.html'),media_type='text/html',headers={'Cache-Control':'no-store'})
@app.get('/salud',tags=['Estado'],summary='Comprobar API')
def salud():return {'estado':'ok','servicio':'compras'}
@app.get('/salud/bd',tags=['Estado'],summary='Comprobar bd_compras y número de órdenes')
def salud_bd(conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('SELECT current_database() AS base')
        bd=cur.fetchone()['base']
        if bd!='bd_compras':raise HTTPException(503,'Base equivocada en DATABASE_URL.')
        cur.execute('SELECT COUNT(*) AS ordenes FROM compras.ordenes_compra')
        conteo=cur.fetchone()['ordenes']
    return {'conexion':'ok','base':bd,'ordenes':conteo}

router=APIRouter(prefix='/api/compras',tags=['Compras y recepciones'],dependencies=[Depends(verificar_api_key)])

@router.get('/ordenes',summary='Consultar órdenes de compra y su estado')
def ordenes(limite:int=Query(30,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_orden_compra,id_proveedor,id_almacen_destino,id_empleado,
                       fecha_orden,fecha_estimada,estado
                       FROM compras.ordenes_compra ORDER BY id_orden_compra DESC LIMIT %s''',(limite,))
        return cur.fetchall()

@router.get('/ordenes/{id_orden_compra}/detalle',summary='Ver productos de una orden')
def detalles(id_orden_compra:int,conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_orden_compra,id_producto,cantidad_solicitada,costo_unitario,
                       cantidad_solicitada*costo_unitario AS subtotal
                       FROM compras.detalle_orden_compra WHERE id_orden_compra=%s
                       ORDER BY id_producto''',(id_orden_compra,))
        return cur.fetchall()

@router.get('/recepciones',summary='Consultar recepciones parciales y totales')
def recepciones(limite:int=Query(30,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT r.id_recepcion,r.id_orden_compra,r.fecha_recepcion,r.estado,
                              COALESCE(SUM(d.cantidad_recibida),0) AS unidades_recibidas
                       FROM compras.recepciones_compra r
                       LEFT JOIN compras.detalle_recepcion d
                         ON d.id_recepcion=r.id_recepcion AND d.id_orden_compra=r.id_orden_compra
                       GROUP BY r.id_recepcion,r.id_orden_compra,r.fecha_recepcion,r.estado
                       ORDER BY r.id_recepcion DESC LIMIT %s''',(limite,))
        return cur.fetchall()

@router.post('/ordenes',status_code=status.HTTP_201_CREATED,summary='Crear orden y detalles con una transacción')
def crear_orden(nueva:OrdenCompraNueva,conexion:Any=Depends(get_connection)):
    # Consultar ANTES a los servicios dueños de productos, proveedores y empleados.
    # El almacén de destino todavía se verifica manualmente en Catálogo.
    validar_referencias(nueva.id_proveedor,nueva.id_empleado,[d.id_producto for d in nueva.detalles])
    with conexion.cursor() as cur:
        try:
            cur.execute('''INSERT INTO compras.ordenes_compra
                 (id_proveedor,id_almacen_destino,id_empleado,fecha_orden,fecha_estimada,estado)
                 VALUES(%s,%s,%s,%s,%s,'pendiente') RETURNING id_orden_compra,estado''',
                (nueva.id_proveedor,nueva.id_almacen_destino,nueva.id_empleado,nueva.fecha_orden,nueva.fecha_estimada))
            orden=cur.fetchone()
            for linea in nueva.detalles:
                cur.execute('''INSERT INTO compras.detalle_orden_compra
                    (id_orden_compra,id_producto,cantidad_solicitada,costo_unitario)
                    VALUES(%s,%s,%s,%s)''',
                    (orden['id_orden_compra'],linea.id_producto,linea.cantidad_solicitada,linea.costo_unitario))
        except Exception as exc:
            if getattr(exc,'sqlstate',None)=='23505':raise HTTPException(409,'Producto repetido en la orden.') from exc
            if getattr(exc,'sqlstate',None)=='23514':raise HTTPException(422,'Cantidades, costos o fechas incumplen las reglas.') from exc
            raise
    return {'id_orden_compra':orden['id_orden_compra'],'estado':orden['estado'],
            'lineas_registradas':len(nueva.detalles),
            'aviso':'IDs de proveedores, almacenes y empleados son referencias a otras bases. Verificarlos antes del registro.'}

app.include_router(router)


from app.navegacion import router as router_navegacion
app.include_router(router_navegacion)
