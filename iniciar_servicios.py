"""Enciende los SEIS servicios con el Python usado para llamar este archivo.

Uso: .\\02_Microservicios\\catalogo\\.venv\\Scripts\\python.exe iniciar_servicios.py
Cada app funciona en su propia carpeta, puerto y base Neon.
Ctrl+C detiene los procesos iniciados en esta sesión.
"""
from pathlib import Path
import subprocess,sys,time,signal

ROOT=Path(__file__).resolve().parent
SERVICIOS=[('catalogo',8001),('identidad',8002),('compras',8003),('inventarios',8004),('ventas',8005),('reportes',8006)]

def main():
    procesos=[]
    try:
        for nombre,puerto in SERVICIOS:
            ruta=ROOT/'02_Microservicios'/nombre
            if not (ruta/'.env').exists():
                print(f'[FALTA CONFIGURAR] {nombre}/.env. Ejecuta primero configurar_nuevos.py --demo o crea las URL privadas.')
                return 2
        print('\nENCENDIENDO SEIS MICROSERVICIOS EN LOCALHOST...\n')
        for nombre,puerto in SERVICIOS:
            ruta=ROOT/'02_Microservicios'/nombre
            args=[sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',str(puerto)]
            p=subprocess.Popen(args,cwd=ruta)
            procesos.append((nombre,puerto,p))
            print(f'  {nombre.upper():12} http://127.0.0.1:{puerto}/panel')
        print('\nAbre el PANEL de cada servicio en el navegador y comprueba /salud/bd.')
        print('TODOS están limitados a 127.0.0.1: NO son públicos. Ctrl+C termina los procesos.\n')
        while True:
            time.sleep(1)
            for nombre,puerto,p in procesos:
                if p.poll() is not None:
                    print(f'\n[ERROR] El microservicio {nombre} terminó (código {p.returncode}).')
                    return 1
    except KeyboardInterrupt:
        print('\nDeteniendo todos los microservicios...')
    finally:
        for nombre,puerto,p in procesos:
            if p.poll() is None:p.terminate()
        for nombre,puerto,p in procesos:
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill()
    return 0

if __name__=='__main__':
    sys.exit(main())
