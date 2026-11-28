"""Direcciones públicas de los paneles, sin información de conexión a PostgreSQL."""
import json
import os
from fastapi import APIRouter

router = APIRouter()
_SERVICIOS = ('catalogo', 'identidad', 'compras', 'inventarios', 'ventas', 'reportes')

@router.get('/panel/enlaces', include_in_schema=False)
def enlaces_del_panel():
    valor = os.getenv('PANEL_URLS_JSON', '{}')
    try:
        datos = json.loads(valor)
    except (TypeError, ValueError):
        return {}
    if not isinstance(datos, dict):
        return {}
    return {
        nombre: datos[nombre].strip().rstrip('/')
        for nombre in _SERVICIOS
        if isinstance(datos.get(nombre), str) and datos[nombre].strip()
    }
