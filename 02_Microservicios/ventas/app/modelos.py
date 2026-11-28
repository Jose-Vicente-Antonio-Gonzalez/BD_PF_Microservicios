"""Modelo del pago; se valida el valor y el medio antes de SQL."""
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel,Field

class PagoNuevo(BaseModel):
    id_sede:int=Field(ge=1,le=4,description='Sede del pedido')
    id_pedido:int=Field(gt=0,description='Pedido existente de esa sede')
    valor:Decimal=Field(gt=0,max_digits=12,decimal_places=2)
    medio_pago:Literal['efectivo','tarjeta','transferencia','pse']='transferencia'
    estado:Literal['confirmado','pendiente']='confirmado'
