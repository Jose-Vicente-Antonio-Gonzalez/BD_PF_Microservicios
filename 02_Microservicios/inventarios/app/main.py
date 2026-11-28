"""Inventarios y Transferencias.

Muestra fragmentación horizontal real y permite registrar una existencia.
No actualiza automáticamente stock cuando hay ventas o compras:
no existe transacción distribuida en este prototipo académico.
"""
from pathlib import Path
from typing import Any
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from app.db import get_connection
from app.seguridad import verificar_api_key
from app.modelos import ExistenciaNueva
from app.comunicacion import validar_referencias

app=FastAPI(title='Empresa Comercial | Inventarios y Transferencias',
 description='Datos propios de bd_inventarios y cuatro particiones físicas por sede. Abre **/panel**.', version='0.3.0')

@app.get('/',tags=['Introducción'])
def inicio():return {'servicio':'inventarios','panel':'/panel','conexion_neon':'/salud/bd'}
@app.get('/panel',tags=['Introducción'],summary='Interfaz de inventarios en español')
def panel():return FileResponse(Path(__file__).with_name('panel.html'),media_type='text/html',headers={'Cache-Control':'no-store'})
@app.get('/salud',tags=['Estado'],summary='Comprobar API')
def salud():return {'estado':'ok','servicio':'inventarios'}
@app.get('/salud/bd',tags=['Estado'],summary='Comprobar base y registros físicos')
def salud_bd(conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('SELECT current_database() AS base')
        bd=cur.fetchone()['base']
        if bd!='bd_inventarios':raise HTTPException(503,'La URL no apunta a bd_inventarios.')
        cur.execute('SELECT COUNT(*) AS registros FROM inventarios.inventarios')
        conteo=cur.fetchone()['registros']
    return {'conexion':'ok','base':bd,'registros':conteo}

router=APIRouter(prefix='/api/inventarios',tags=['Inventarios y movimientos'],dependencies=[Depends(verificar_api_key)])

@router.get('/existencias',summary='Consultar existencias por sede y producto')
def existencias(id_sede:int|None=Query(None,ge=1,le=4),
                id_producto:int|None=Query(None,gt=0),
                limite:int=Query(50,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_sede,id_almacen,id_producto,existencia_actual,stock_minimo,fecha_actualizacion
                       FROM inventarios.inventarios
                       WHERE (%s::integer IS NULL OR id_sede=%s)
                         AND (%s::integer IS NULL OR id_producto=%s)
                       ORDER BY id_sede,id_almacen,id_producto LIMIT %s''',
                    (id_sede,id_sede,id_producto,id_producto,limite))
        return cur.fetchall()

@router.get('/alertas',summary='Productos por debajo del stock mínimo')
def alertas(limite:int=Query(50,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_sede,id_almacen,id_producto,existencia_actual,stock_minimo,
                             GREATEST(stock_minimo-existencia_actual,0) AS unidades_faltantes
                       FROM inventarios.inventarios
                       WHERE existencia_actual<stock_minimo
                       ORDER BY unidades_faltantes DESC,id_sede,id_producto LIMIT %s''',(limite,))
        return cur.fetchall()

@router.get('/fragmentos',summary='Demostrar particiones físicas con tableoid')
def fragmentos(conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_sede,tableoid::regclass::text AS particion_fisica,
                              COUNT(*) AS filas
                       FROM inventarios.inventarios
                       GROUP BY id_sede,tableoid ORDER BY id_sede''')
        return cur.fetchall()

@router.get('/transferencias',summary='Consultar transferencias de almacenes')
def transferencias(limite:int=Query(30,ge=1,le=100),conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_transferencia,id_almacen_origen,id_almacen_destino,
                              fecha_solicitud,fecha_despacho,fecha_recepcion,estado
                       FROM inventarios.transferencias
                       ORDER BY id_transferencia DESC LIMIT %s''',(limite,))
        return cur.fetchall()

@router.post('/existencias',status_code=status.HTTP_200_OK,summary='Registrar o actualizar existencia absoluta de un producto')
def guardar_existencia(nueva:ExistenciaNueva,conexion:Any=Depends(get_connection)):
    # Comunicación real HTTP -> Catálogo para comprobar producto y sede.
    validar_referencias(nueva.id_sede,nueva.id_producto)
    with conexion.cursor() as cur:
        try:
            cur.execute('''INSERT INTO inventarios.inventarios
                      (id_sede,id_almacen,id_producto,existencia_actual,stock_minimo,fecha_actualizacion)
                      VALUES(%s,%s,%s,%s,%s,CURRENT_TIMESTAMP)
                      ON CONFLICT (id_sede,id_almacen,id_producto)
                      DO UPDATE SET existencia_actual=EXCLUDED.existencia_actual,
                                    stock_minimo=EXCLUDED.stock_minimo,
                                    fecha_actualizacion=CURRENT_TIMESTAMP
                      RETURNING id_sede,id_almacen,id_producto,existencia_actual,stock_minimo''',
                     (nueva.id_sede,nueva.id_almacen,nueva.id_producto,
                      nueva.existencia_actual,nueva.stock_minimo))
            registro=cur.fetchone()
        except Exception as exc:
            if getattr(exc,'sqlstate',None)=='23514':
                raise HTTPException(422,'La sede debe estar particionada y las cantidades deben ser no negativas.') from exc
            raise
    return {'registro':registro,'aviso':'Esta existencia se guardó en Inventarios, no en Catálogo. Verifica producto y almacén en Catálogo.'}
app.include_router(router)


from app.navegacion import router as router_navegacion
app.include_router(router_navegacion)
