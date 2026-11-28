"""Reportes Corporativos: solamente SELECT sobre 10 vistas de bd_reportes.

Las vistas consultan otras bases a través del dblink ya instalado en Neon.
Este microservicio NO se conecta directamente a las otras cinco bases.
"""
from pathlib import Path
from typing import Any
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from app.db import get_connection
from app.seguridad import verificar_api_key
from app.modelos import VISTAS

app=FastAPI(title='Empresa Comercial | Reportes Corporativos',
 description='API de solo lectura sobre bd_reportes y sus vistas dblink. Abre **/panel**.',version='0.3.0')

@app.get('/',tags=['Introducción'])
def inicio():return {'servicio':'reportes','panel':'/panel','conexion_neon':'/salud/bd'}
@app.get('/panel',tags=['Introducción'],summary='Panel de Reportes en español')
def panel():return FileResponse(Path(__file__).with_name('panel.html'),media_type='text/html',headers={'Cache-Control':'no-store'})
@app.get('/salud',tags=['Estado'],summary='Comprobar API')
def salud():return {'estado':'ok','servicio':'reportes'}
@app.get('/salud/bd',tags=['Estado'],summary='Comprobar bd_reportes y sus vistas')
def salud_bd(conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('SELECT current_database() AS base')
        bd=cur.fetchone()['base']
        if bd!='bd_reportes':raise HTTPException(503,'La URL no apunta a bd_reportes.')
        cur.execute("""SELECT COUNT(*) AS vistas FROM information_schema.views
                       WHERE table_schema='reportes'""")
        total=cur.fetchone()['vistas']
    return {'conexion':'ok','base':bd,'vistas':total}

router=APIRouter(prefix='/api/reportes',tags=['Informes corporativos'],dependencies=[Depends(verificar_api_key)])

@router.get('/vistas',summary='Consultar catálogo de diez vistas disponibles')
def vistas():return [{'nombre':n,'descripcion':d} for n,d in VISTAS.items()]

@router.get('/vista/{nombre_vista}',summary='Ejecutar UNA de las diez vistas oficiales')
def consultar_vista(nombre_vista:str,limite:int=Query(50,ge=1,le=100),conexion:Any=Depends(get_connection)):
    # Los nombres de tabla NUNCA provienen directamente del navegador:
    # se aceptan solo las diez cadenas definidas de forma fija en VISTAS.
    if nombre_vista not in VISTAS:
        raise HTTPException(404,'La vista no forma parte del catálogo autorizado.')
    sentencia='SELECT * FROM reportes.'+nombre_vista+' LIMIT %s'
    with conexion.cursor() as cur:
        cur.execute(sentencia,(limite,))
        return cur.fetchall()
app.include_router(router)


from app.navegacion import router as router_navegacion
app.include_router(router_navegacion)
