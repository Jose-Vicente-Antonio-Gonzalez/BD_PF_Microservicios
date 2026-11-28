"""Pruebas de API con conexión SIMULADA: NO acceden a Neon ni alteran datos."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import get_connection

class FakeCursor:
    def __init__(self, con):self.con=con;self.sql='';self.par=None
    def __enter__(self):return self
    def __exit__(self,*args):return False
    def execute(self,query,params=None):
        self.sql=query;self.par=params;self.con.consultas.append((query,params))
    def fetchone(self):
        if 'current_database()' in self.sql:return {'base':'bd_identidad'}
        if 'COUNT(*) AS ' in self.sql:return {'empleados':20}
        if 'INSERT INTO identidad.auditoria_accesos' in self.sql:return {'id_auditoria':41,'id_usuario':1,'accion':'CONSULTA','objeto_consultado':'demo'}
        return None
    def fetchall(self):return []
class FakeConn:
    def __init__(self):self.consultas=[]
    def cursor(self):return FakeCursor(self)

@pytest.fixture
def cli(monkeypatch):
    monkeypatch.setenv('API_ACCESS_KEY','CLAVE_TEST_87654321')
    con=FakeConn()
    def fake():yield con
    app.dependency_overrides[get_connection]=fake
    with TestClient(app) as c:yield c,con
    app.dependency_overrides.clear()

def test_puertos_y_panel(cli):
    cliente,_=cli
    assert cliente.get('/salud').status_code==200
    assert cliente.get('/salud/bd').json()['base']=='bd_identidad'
    assert cliente.get('/panel').status_code==200
    assert 'Consultas' in cliente.get('/panel').text
    assert cliente.get('/docs').status_code==200

def test_acceso_denegado_sin_clave(cli):
    cliente,_=cli
    assert cliente.get('/api/identidad/empleados').status_code==401

def test_consulta_autorizada(cli):
    cliente,con=cli
    resultado=cliente.get('/api/identidad/empleados',headers={'X-API-Key':'CLAVE_TEST_87654321'})
    assert resultado.status_code==200
    assert isinstance(resultado.json(),list)
    assert len(con.consultas)>0

def test_registrar_auditoria(cli):
    c,con=cli
    r=c.post('/api/identidad/auditoria',json={'id_usuario':1,'accion':'CONSULTA','objeto_consultado':'demo'},headers={'X-API-Key':'CLAVE_TEST_87654321'})
    assert r.status_code==201 and 'INSERT INTO identidad.auditoria_accesos' in con.consultas[-1][0]

