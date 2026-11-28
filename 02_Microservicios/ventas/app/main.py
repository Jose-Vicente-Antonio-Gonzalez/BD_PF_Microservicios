"""Ventas y Pagos: consulta pedidos y registra abonos a pedidos existentes.

Pago y pedido SI tienen FK local (id_sede, id_pedido). Para mostrar
separación de servicios, el inventario NO se descuenta automáticamente.
"""
from pathlib import Path
from typing import Any
from decimal import Decimal
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from app.db import get_connection
from app.seguridad import verificar_api_key
from app.modelos import PagoNuevo

app=FastAPI(title='Empresa Comercial | Ventas y Pagos',
 description='Microservicio de bd_ventas: pedidos por sede, renglones, pagos y devoluciones. Abre **/panel**.',version='0.3.0')

@app.get('/',tags=['Introducción'])
def inicio():return {'servicio':'ventas','panel':'/panel','conexion_neon':'/salud/bd'}
@app.get('/panel',tags=['Introducción'],summary='Panel de Ventas en español')
def panel():return FileResponse(Path(__file__).with_name('panel.html'),media_type='text/html',headers={'Cache-Control':'no-store'})
@app.get('/salud',tags=['Estado'],summary='Comprobar API')
def salud():return {'estado':'ok','servicio':'ventas'}
@app.get('/salud/bd',tags=['Estado'],summary='Comprobar bd_ventas y pedidos')
def salud_bd(conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('SELECT current_database() AS base')
        bd=cur.fetchone()['base']
        if bd!='bd_ventas':raise HTTPException(503,'Se esperaba bd_ventas.')
        cur.execute('SELECT COUNT(*) AS pedidos FROM ventas.pedidos_venta')
        total=cur.fetchone()['pedidos']
    return {'conexion':'ok','base':bd,'pedidos':total}

router=APIRouter(prefix='/api/ventas',tags=['Ventas, pagos y devoluciones'],dependencies=[Depends(verificar_api_key)])

@router.get('/pedidos',summary='Listar pedidos por sede')
def pedidos(id_sede:int|None=Query(None,ge=1,le=4),limite:int=Query(40,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_sede,id_pedido,id_almacen,id_cliente,id_empleado,fecha_pedido,estado
                       FROM ventas.pedidos_venta
                       WHERE (%s::integer IS NULL OR id_sede=%s)
                       ORDER BY id_pedido DESC LIMIT %s''',(id_sede,id_sede,limite))
        return cur.fetchall()

@router.get('/pedidos/{id_sede}/{id_pedido}/detalle',summary='Ver productos vendidos del pedido')
def detalle(id_sede:int,id_pedido:int,conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_sede,id_pedido,id_producto,cantidad,precio_unitario,
                              cantidad*precio_unitario AS subtotal
                       FROM ventas.detalle_pedido WHERE id_sede=%s AND id_pedido=%s
                       ORDER BY id_producto''',(id_sede,id_pedido))
        return cur.fetchall()

@router.get('/pagos',summary='Consultar pagos confirmados y pendientes')
def pagos(limite:int=Query(30,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_pago,id_sede,id_pedido,fecha_pago,valor,medio_pago,estado
                       FROM ventas.pagos ORDER BY id_pago DESC LIMIT %s''',(limite,))
        return cur.fetchall()

@router.get('/devoluciones',summary='Consultar devoluciones de pedidos')
def devoluciones(limite:int=Query(30,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_devolucion,id_sede,id_pedido,fecha_solicitud,motivo,estado
                       FROM ventas.devoluciones ORDER BY id_devolucion DESC LIMIT %s''',(limite,))
        return cur.fetchall()

@router.post('/pagos',status_code=status.HTTP_201_CREATED,summary='Registrar un pago: se valida pedido y saldo')
def registrar_pago(nuevo:PagoNuevo,conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        # Bloquea el pedido en esta BD mientras calcula el saldo e inserta el pago:
        # dos pagos simultáneos por esta API no deberían sobrepasar el importe.
        cur.execute('''SELECT estado FROM ventas.pedidos_venta
                       WHERE id_sede=%s AND id_pedido=%s FOR UPDATE''',(nuevo.id_sede,nuevo.id_pedido))
        pedido=cur.fetchone()
        if pedido is None:raise HTTPException(404,'No existe un pedido con esa sede y número.')
        if pedido['estado']=='cancelado':raise HTTPException(409,'No se puede abonar un pedido cancelado.')
        cur.execute('''SELECT COALESCE(SUM(cantidad*precio_unitario),0) AS total
                       FROM ventas.detalle_pedido WHERE id_sede=%s AND id_pedido=%s''',
                    (nuevo.id_sede,nuevo.id_pedido))
        total=Decimal(str(cur.fetchone()['total']))
        cur.execute('''SELECT COALESCE(SUM(valor),0) AS pagado
                       FROM ventas.pagos WHERE id_sede=%s AND id_pedido=%s AND estado='confirmado' ''',
                    (nuevo.id_sede,nuevo.id_pedido))
        pagado=Decimal(str(cur.fetchone()['pagado']))
        if total<=0:raise HTTPException(409,'El pedido no tiene detalles con importe positivo.')
        if nuevo.estado=='confirmado' and pagado+nuevo.valor>total:
            raise HTTPException(409,f'El pago confirmado excede el saldo disponible ({total-pagado}).')
        cur.execute('''INSERT INTO ventas.pagos
                       (id_sede,id_pedido,fecha_pago,valor,medio_pago,estado)
                       VALUES(%s,%s,CURRENT_DATE,%s,%s,%s)
                       RETURNING id_pago,id_sede,id_pedido,fecha_pago,valor,medio_pago,estado''',
                    (nuevo.id_sede,nuevo.id_pedido,nuevo.valor,nuevo.medio_pago,nuevo.estado))
        return cur.fetchone()

app.include_router(router)


from app.navegacion import router as router_navegacion
app.include_router(router_navegacion)
