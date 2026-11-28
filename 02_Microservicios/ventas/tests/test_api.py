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
        if 'current_database()' in self.sql:return {'base':'bd_ventas'}
        if 'COUNT(*) AS ' in self.sql:return {'pedidos':300}
        if 'SELECT estado FROM ventas.pedidos_venta' in self.sql:return {'estado':'pendiente'}
        if 'AS total' in self.sql:return {'total':'20000.00'}
        if 'AS pagado' in self.sql:return {'pagado':'1000.00'}
        if 'INSERT INTO ventas.pagos' in self.sql:return {'id_pago':999,'id_sede':1,'id_pedido':1,'valor':'2000.00','estado':'confirmado'}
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
    assert cliente.get('/salud/bd').json()['base']=='bd_ventas'
    assert cliente.get('/panel').status_code==200
    assert 'Consultas' in cliente.get('/panel').text
    assert cliente.get('/docs').status_code==200

def test_acceso_denegado_sin_clave(cli):
    cliente,_=cli
    assert cliente.get('/api/ventas/pedidos').status_code==401

def test_consulta_autorizada(cli):
    cliente,con=cli
    resultado=cliente.get('/api/ventas/pedidos',headers={'X-API-Key':'CLAVE_TEST_87654321'})
    assert resultado.status_code==200
    assert isinstance(resultado.json(),list)
    assert len(con.consultas)>0

def test_pagar_pedido_y_no_exceder_saldo(cli):
    c,con=cli
    data={'id_sede':1,'id_pedido':1,'valor':'2000.00','medio_pago':'transferencia','estado':'confirmado'}
    r=c.post('/api/ventas/pagos',headers={'X-API-Key':'CLAVE_TEST_87654321'},json=data)
    assert r.status_code==201
    assert any('FOR UPDATE' in sql for sql,par in con.consultas)
    data['valor']='25000'
    fallo=c.post('/api/ventas/pagos',headers={'X-API-Key':'CLAVE_TEST_87654321'},json=data)
    assert fallo.status_code==409

