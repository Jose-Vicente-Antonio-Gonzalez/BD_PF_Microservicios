"""La cantidad escrita es un valor ABSOLUTO de existencia, no un incremento."""
from pydantic import BaseModel, Field

class ExistenciaNueva(BaseModel):
    id_sede:int=Field(ge=1,le=4,description='Sede/partición (1 a 4)')
    id_almacen:int=Field(gt=0,description='Almacén de esa sede; ID de catálogo')
    id_producto:int=Field(gt=0,description='Producto existente en Catálogo (otra base)')
    existencia_actual:int=Field(ge=0,le=1000000,description='Existencia final registrada')
    stock_minimo:int=Field(ge=0,le=1000000,description='Umbral de alerta')
