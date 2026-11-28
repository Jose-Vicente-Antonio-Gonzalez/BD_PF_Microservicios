import importlib.util
from pathlib import Path
import pytest

RAIZ=Path(__file__).resolve().parents[1]

@pytest.mark.parametrize('servicio',('compras','inventarios'))
def test_tiempo_espera_local(servicio,monkeypatch):
    archivo=RAIZ/'02_Microservicios'/servicio/'app/comunicacion.py'
    spec=importlib.util.spec_from_file_location('comunicacion_'+servicio,archivo)
    modulo=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    monkeypatch.delenv('SERVICIO_HTTP_TIMEOUT',raising=False)
    assert modulo.tiempo_espera()==8.0
    monkeypatch.setenv('SERVICIO_HTTP_TIMEOUT','90')
    assert modulo.tiempo_espera()==90.0
    monkeypatch.setenv('SERVICIO_HTTP_TIMEOUT','700')
    assert modulo.tiempo_espera()==120.0
    monkeypatch.setenv('SERVICIO_HTTP_TIMEOUT','no-es-numero')
    assert modulo.tiempo_espera()==8.0
