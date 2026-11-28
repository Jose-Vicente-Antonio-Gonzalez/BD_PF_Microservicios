"""Comprueba seis API ENCENDIDAS contra Neon desde ESTE computador.

Solo hace solicitudes GET. No modifica datos, no expone contraseñas.
"""
from pathlib import Path
import json
from urllib.request import Request,urlopen
from urllib.error import URLError,HTTPError
from dotenv import dotenv_values

ROOT=Path(__file__).resolve().parent
SERVICIOS=[('Catálogo',8001,'bd_catalogo'),('Identidad',8002,'bd_identidad'),
('Compras',8003,'bd_compras'),('Inventarios',8004,'bd_inventarios'),
('Ventas',8005,'bd_ventas'),('Reportes',8006,'bd_reportes')]

def leer(url,clave=None):
    headers={'X-API-Key':clave} if clave else {}
    with urlopen(Request(url,headers=headers),timeout=20) as resp:
        return json.loads(resp.read().decode('utf8'))

def main():
    errores=0
    print('\nVERIFICACIÓN DE MICROSERVICIOS Y BASES NEON\n')
    for nombre,port,esperado in SERVICIOS:
        try:
            r=leer(f'http://127.0.0.1:{port}/salud/bd')
            if r.get('conexion')!='ok' or r.get('base')!=esperado:
                print(f'  [ERROR] {nombre:13} responde datos inesperados: {r}')
                errores+=1
            else:
                detalle=', '.join(f'{k}={v}' for k,v in r.items() if k not in ('base','conexion'))
                print(f'  [OK]    {nombre:13} {esperado}: {detalle}')
        except (URLError,HTTPError,TimeoutError,ValueError) as exc:
            errores+=1
            print(f'  [ERROR] {nombre:13} no responde como se esperaba ({type(exc).__name__})')
    config=dotenv_values(ROOT/'02_Microservicios/catalogo/.env')
    clave=config.get('API_ACCESS_KEY','')
    try:
        datos=leer('http://127.0.0.1:8006/api/reportes/vista/vista_reporte_corporativo?limite=10',clave)
        if not isinstance(datos,list) or not datos:
            raise ValueError('El reporte no devolvió filas')
        print(f'\n  [OK]    Reporte corporativo: {len(datos)} sede(s), usando dblink.')
    except (URLError,HTTPError,TimeoutError,ValueError) as exc:
        errores+=1
        print(f'\n  [ERROR] Reportes mediante dblink: {type(exc).__name__}. Prueba el panel Reportes para más detalle.')
    print('\nResultado:', 'TODO CORRECTO' if errores==0 else f'{errores} comprobación(es) pendiente(s)')
    return 0 if errores==0 else 1

if __name__=='__main__':raise SystemExit(main())
