"""Identidad y Accesos: dueño de empleados, usuarios y auditoría.

GET de empleados y perfiles NO incluye password_hash: la tabla usuarios
es un modelo académico, no un sistema de login de empleados operativo.
"""
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse

from app.db import get_connection
from app.seguridad import verificar_api_key
from app.modelos import EventoAuditoriaNuevo

app = FastAPI(
    title='Empresa Comercial | Identidad y Accesos',
    description='Microservicio propietario de bd_identidad. Panel sencillo en **/panel**. La tabla usuarios no implementa autenticación web.',
    version='0.3.0',
)

@app.get('/', tags=['Introducción'], summary='Ver el propósito del microservicio')
def inicio():
    return {'servicio': 'identidad', 'panel': '/panel', 'conexion_neon': '/salud/bd', 'documentacion': '/docs'}

@app.get('/panel', tags=['Introducción'], summary='Abrir panel del servicio')
def panel():
    return FileResponse(Path(__file__).with_name('panel.html'), media_type='text/html', headers={'Cache-Control':'no-store'})

@app.get('/salud', tags=['Estado'], summary='Comprobar que la API está encendida')
def salud():
    return {'estado': 'ok', 'servicio': 'identidad'}

@app.get('/salud/bd', tags=['Estado'], summary='Comprobar conexión con bd_identidad')
def salud_bd(conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('SELECT current_database() AS base')
        base=cur.fetchone()['base']
        if base!='bd_identidad':
            raise HTTPException(503,'La URL está apuntando a otra base de datos.')
        cur.execute('SELECT COUNT(*) AS empleados FROM identidad.empleados')
        empleados=cur.fetchone()['empleados']
    return {'conexion':'ok', 'base':base, 'empleados':empleados}

router=APIRouter(prefix='/api/identidad', tags=['Identidad y auditoría'], dependencies=[Depends(verificar_api_key)])

@router.get('/empleados', summary='Listar empleados, sin credenciales')
def empleados(id_sede:int|None=Query(None,ge=1,le=4), limite:int=Query(30,ge=1,le=100), conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_empleado,id_sede,nombre_completo,cargo,estado
                       FROM identidad.empleados
                       WHERE (%s::integer IS NULL OR id_sede=%s)
                       ORDER BY id_empleado LIMIT %s''', (id_sede,id_sede,limite))
        return cur.fetchall()

@router.get('/empleados/{id_empleado}', summary='Buscar empleado por ID para otros microservicios')
def empleado_por_id(id_empleado:int,conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('SELECT id_empleado,id_sede,nombre_completo,cargo,estado FROM identidad.empleados WHERE id_empleado=%s',(id_empleado,))
        fila=cur.fetchone()
    if fila is None:raise HTTPException(404,'Empleado no encontrado.')
    return fila

@router.get('/usuarios', summary='Consultar usuarios (sin contraseñas)')
def usuarios(limite:int=Query(30,ge=1,le=100), conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_usuario,id_empleado,nombre_usuario,rol,estado
                       FROM identidad.usuarios ORDER BY id_usuario LIMIT %s''',(limite,))
        return cur.fetchall()

@router.get('/auditoria', summary='Mostrar el historial de accesos registrados')
def auditoria(limite:int=Query(20,ge=1,le=100), conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        cur.execute('''SELECT id_auditoria,id_usuario,fecha_hora,accion,objeto_consultado
                       FROM identidad.auditoria_accesos ORDER BY id_auditoria DESC LIMIT %s''',(limite,))
        return cur.fetchall()

@router.post('/auditoria',status_code=status.HTTP_201_CREATED,summary='Registrar evento de auditoría')
def registrar_auditoria(nuevo:EventoAuditoriaNuevo, conexion:Any=Depends(get_connection)):
    with conexion.cursor() as cur:
        try:
            cur.execute('''INSERT INTO identidad.auditoria_accesos (id_usuario,accion,objeto_consultado)
                           VALUES (%s,%s,%s)
                           RETURNING id_auditoria,id_usuario,fecha_hora,accion,objeto_consultado''',
                        (nuevo.id_usuario,nuevo.accion.strip(),nuevo.objeto_consultado.strip()))
            return cur.fetchone()
        except Exception as exc:
            if getattr(exc,'sqlstate',None)=='23503':
                raise HTTPException(422,'Ese usuario no existe en bd_identidad.') from exc
            raise
app.include_router(router)


from app.navegacion import router as router_navegacion
app.include_router(router_navegacion)
