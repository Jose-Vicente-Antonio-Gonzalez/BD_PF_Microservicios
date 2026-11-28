"""Datos necesarios para registrar un evento de auditoría en la BD propia."""
from pydantic import BaseModel, Field

class EventoAuditoriaNuevo(BaseModel):
    id_usuario: int = Field(gt=0, description='ID de usuario registrado en bd_identidad')
    accion: str = Field(min_length=2, max_length=60, description='Acción realizada (por ejemplo CONSULTA_DEMO)')
    objeto_consultado: str = Field(min_length=2, max_length=150, description='Tabla o módulo al que se accedió')
