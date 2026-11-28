"""API de Catálogo y Terceros, conectada a bd_catalogo."""
from typing import Any
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse

from app.db import get_connection
from app.modelos import Producto, ProductoNuevo
from app.seguridad import verificar_api_key

app = FastAPI(
    title='Empresa Comercial | Catálogo y Terceros',
    description=(
        'API de consulta y registro de productos en '
        '**bd_catalogo**, alojada en Neon. '
        'Panel de gestión: **[/panel](/panel)**. '
        'Las rutas `/api/catalogo/*` requieren una clave de acceso X-API-Key.'
    ),
    version='0.1.0',
)


@app.get('/', tags=['Inicio'])
def inicio():
    return {
        'servicio': 'catalogo',
        'version': '0.1.0',
        'documentacion': '/docs',
        'panel_en_espanol': '/panel',
        'verificacion_conexion': '/salud/bd',
    }


@app.get('/panel', tags=['Inicio'], include_in_schema=True,
         summary='Abrir panel de Catálogo',
         description='Panel de consulta y registro de productos.')
def panel_en_espanol():
    return FileResponse(
        Path(__file__).with_name('panel.html'),
        media_type='text/html',
        headers={'Cache-Control': 'no-store'},
    )


@app.get('/salud', tags=['Estado'], summary='Comprobar que FastAPI está encendido')
def salud():
    return {'estado': 'ok', 'servicio': 'catalogo'}


@app.get('/salud/bd', tags=['Estado'], summary='Comprobar conexión real con Neon')
def salud_bd(conexion: Any = Depends(get_connection)):
    with conexion.cursor() as cursor:
        cursor.execute('SELECT current_database() AS base')
        base = cursor.fetchone()['base']
        if base != 'bd_catalogo':
            raise HTTPException(status_code=503, detail='DATABASE_URL apunta a otra base, no a bd_catalogo.')
        cursor.execute('SELECT COUNT(*) AS productos FROM catalogo.productos')
        cantidad = cursor.fetchone()['productos']
    return {'conexion': 'ok', 'base': base, 'productos': cantidad}


router = APIRouter(
    prefix='/api/catalogo',
    tags=['Catálogo y terceros'],
    dependencies=[Depends(verificar_api_key)],
)


@router.get('/categorias', summary='Consultar categorías')
def consultar_categorias(conexion: Any = Depends(get_connection)):
    with conexion.cursor() as cursor:
        cursor.execute('''
            SELECT id_categoria, nombre, descripcion, estado
            FROM catalogo.categorias
            ORDER BY id_categoria
        ''')
        return cursor.fetchall()


@router.get('/sedes', summary='Consultar las sedes de la empresa')
def consultar_sedes(conexion: Any = Depends(get_connection)):
    with conexion.cursor() as cursor:
        cursor.execute('''
            SELECT id_sede, nombre, ciudad, tipo_sede, estado
            FROM catalogo.sedes
            ORDER BY id_sede
        ''')
        return cursor.fetchall()


@router.get('/proveedores', summary='Consultar proveedores')
def consultar_proveedores(conexion: Any = Depends(get_connection)):
    with conexion.cursor() as cursor:
        cursor.execute('''
            SELECT id_proveedor, identificacion, razon_social, ciudad, estado
            FROM catalogo.proveedores
            ORDER BY id_proveedor
        ''')
        return cursor.fetchall()


@router.get('/productos', response_model=list[Producto], summary='Buscar productos por nombre o SKU')
def consultar_productos(
    busqueda: str = Query(default='', max_length=100, description='Nombre o SKU (ejemplo: SKU-0001)'),
    limite: int = Query(default=20, ge=1, le=100, description='Máximo de productos que devuelve esta página'),
    pagina: int = Query(default=1, ge=1, le=10000, description='Número de la página de resultados, empezando en 1'),
    conexion: Any = Depends(get_connection),
):
    patron = '%' + busqueda.strip() + '%'
    desplazamiento = (pagina - 1) * limite
    with conexion.cursor() as cursor:
        cursor.execute('''
            SELECT p.id_producto, p.sku, p.nombre, p.id_categoria,
                   c.nombre AS categoria, p.unidad_medida,
                   p.precio_lista, p.estado
            FROM catalogo.productos AS p
            JOIN catalogo.categorias AS c ON c.id_categoria = p.id_categoria
            WHERE p.nombre ILIKE %s OR p.sku ILIKE %s
            ORDER BY p.id_producto
            LIMIT %s OFFSET %s
        ''', (patron, patron, limite, desplazamiento))
        return cursor.fetchall()


@router.get('/productos/{id_producto}', response_model=Producto, summary='Buscar un producto por su identificador')
def consultar_producto(id_producto: int, conexion: Any = Depends(get_connection)):
    with conexion.cursor() as cursor:
        cursor.execute('''
            SELECT p.id_producto, p.sku, p.nombre, p.id_categoria,
                   c.nombre AS categoria, p.unidad_medida,
                   p.precio_lista, p.estado
            FROM catalogo.productos AS p
            JOIN catalogo.categorias AS c ON c.id_categoria = p.id_categoria
            WHERE p.id_producto = %s
        ''', (id_producto,))
        producto = cursor.fetchone()
    if producto is None:
        raise HTTPException(status_code=404, detail='No existe ningún producto con ese identificador.')
    return producto


@router.post('/productos', status_code=status.HTTP_201_CREATED, summary='Registrar un producto nuevo (modifica Neon)')
def registrar_producto(nuevo: ProductoNuevo, conexion: Any = Depends(get_connection)):
    with conexion.cursor() as cursor:
        try:
            cursor.execute('''
                INSERT INTO catalogo.productos
                    (sku, nombre, id_categoria, unidad_medida, precio_lista, estado)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id_producto, sku, nombre, id_categoria, estado
            ''', (
                nuevo.sku.upper(), nuevo.nombre, nuevo.id_categoria,
                nuevo.unidad_medida, nuevo.precio_lista, nuevo.estado,
            ))
            creado = cursor.fetchone()
        except Exception as exc:
            # UNIQUE (23505) y FK (23503) devuelven errores claros al cliente.
            if getattr(exc, 'sqlstate', None) == '23505':
                raise HTTPException(status_code=409, detail='El código SKU ya está registrado.') from exc
            if getattr(exc, 'sqlstate', None) == '23503':
                raise HTTPException(status_code=422, detail='La categoría indicada no existe.') from exc
            raise
    return creado


app.include_router(router)


from app.navegacion import router as router_navegacion
app.include_router(router_navegacion)
