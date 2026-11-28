import importlib.util
from pathlib import Path

import pytest

RAIZ=Path(__file__).resolve().parents[1]
SERVICIOS=('catalogo','identidad','compras','inventarios','ventas','reportes')

@pytest.mark.parametrize('nombre',SERVICIOS)
def test_panel_con_menu_consistente(nombre):
    panel=(RAIZ/'02_Microservicios'/nombre/'app'/'panel.html').read_text(encoding='utf8')
    assert 'cargarMenuServicios' in panel
    assert 'nav-servicios' in panel or 'id="nav"' in panel
    assert 'Panel educativo' not in panel
    for modulo in SERVICIOS:
        assert "['"+modulo+"'," in panel

@pytest.mark.parametrize('nombre',SERVICIOS)
def test_configuracion_no_expone_credenciales(nombre,monkeypatch):
    archivo=RAIZ/'02_Microservicios'/nombre/'app'/'navegacion.py'
    spec=importlib.util.spec_from_file_location('navegacion_'+nombre,archivo)
    modulo=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    monkeypatch.setenv('PANEL_URLS_JSON','{"catalogo":"https://ejemplo.com/","secreto":"PASSWORD"}')
    resultado=modulo.enlaces_del_panel()
    assert resultado=={'catalogo':'https://ejemplo.com'}
