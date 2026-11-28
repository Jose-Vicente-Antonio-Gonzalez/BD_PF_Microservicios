"""Modelos de entrada/salida. FastAPI valida los datos antes de ejecutar SQL."""
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ProductoNuevo(BaseModel):
    sku: str = Field(min_length=2, max_length=30, description='Código único del producto (SKU)', examples=['SKU-PRUEBA-081'])
    nombre: str = Field(min_length=2, max_length=120, description='Nombre comercial del producto', examples=['Producto creado desde FastAPI'])
    id_categoria: int = Field(gt=0, description='Categoría existente en el catálogo (por ejemplo 1)', examples=[1])
    unidad_medida: str = Field(default='unidad', min_length=1, max_length=20, description='Unidad usada para medir el producto')
    precio_lista: Decimal = Field(ge=0, max_digits=12, decimal_places=2, description='Precio no negativo de catálogo', examples=['24900.00'])
    estado: Literal['activo', 'inactivo'] = 'activo'

    @field_validator('sku', 'nombre', 'unidad_medida')
    @classmethod
    def quitar_espacios(cls, valor: str) -> str:
        if not valor.strip():
            raise ValueError('Este campo no puede estar vacio o contener solo espacios.')
        return valor.strip()


class Producto(BaseModel):
    id_producto: int
    sku: str
    nombre: str
    id_categoria: int
    categoria: str
    unidad_medida: str
    precio_lista: Decimal
    estado: str
