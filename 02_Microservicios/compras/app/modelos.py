"""Validación ANTES de enviar la orden a la base bd_compras."""
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator

class LineaCompraNueva(BaseModel):
    id_producto:int=Field(gt=0,description='ID del producto del servicio de Catálogo')
    cantidad_solicitada:int=Field(gt=0,le=100000)
    costo_unitario:Decimal=Field(ge=0,max_digits=12,decimal_places=2)

class OrdenCompraNueva(BaseModel):
    id_proveedor:int=Field(gt=0)
    id_almacen_destino:int=Field(gt=0)
    id_empleado:int=Field(gt=0)
    fecha_orden:date=Field(default_factory=date.today)
    fecha_estimada:date
    detalles:list[LineaCompraNueva]=Field(min_length=1,max_length=15)

    @model_validator(mode='after')
    def validar_orden(self):
        if self.fecha_estimada < self.fecha_orden:
            raise ValueError('La fecha estimada no puede ser anterior a la fecha de la orden.')
        ids=[x.id_producto for x in self.detalles]
        if len(set(ids))!=len(ids):
            raise ValueError('Un producto no puede aparecer dos veces en una misma orden.')
        return self
