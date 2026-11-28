"""Crea SOLO los 5 archivos .env que faltan utilizando el .env existente de Catálogo.

Uso educativo: python configurar_nuevos.py --demo
- NO ejecuta SQL.
- NO modifica el .env de Catálogo.
- NO imprime ni guarda credenciales en el proyecto que se comparte.
- NO modifica los .env que ya existen.
"""
import argparse
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,quote,parse_qsl,urlencode
from dotenv import dotenv_values

RAIZ=Path(__file__).resolve().parent
MODULOS={'identidad':('bd_identidad','usr_identidad_app','Identidad'),
         'compras':('bd_compras','usr_compras_app','Compras'),
         'inventarios':('bd_inventarios','usr_inventarios_app','Inventarios'),
         'ventas':('bd_ventas','usr_ventas_app','Ventas'),
         'reportes':('bd_reportes','usr_reportes_app','Reportes')}

def configurar(demo=False):
    if not demo:
        raise SystemExit('Para las claves del paso 08, ejecuta: python configurar_nuevos.py --demo. No uses este modo para publicar servicios.')
    origen=RAIZ/'02_Microservicios/catalogo/.env'
    if not origen.exists():
        raise SystemExit('No encuentro catalogo/.env: copia la carpeta del proyecto a la que ya tiene Catálogo funcionando o crea ese archivo primero.')
    valores=dotenv_values(origen)
    catalogo_url=(valores.get('DATABASE_URL') or '').strip()
    clave_api=(valores.get('API_ACCESS_KEY') or '').strip()
    if not catalogo_url or not clave_api:
        raise SystemExit('En Catálogo deben estar configuradas DATABASE_URL y API_ACCESS_KEY.')
    url=urlsplit(catalogo_url)
    if url.scheme not in ('postgresql','postgres') or not url.hostname or url.path.strip('/')!='bd_catalogo':
        raise SystemExit('DATABASE_URL del Catálogo no parece una conexión válida a bd_catalogo.')
    params=dict(parse_qsl(url.query,keep_blank_values=True))
    params.setdefault('sslmode','require')
    if params['sslmode']=='disable':
        raise SystemExit('Conexiones a Neon requieren SSL: cambia sslmode a require.')
    creado=0
    for modulo,(database,usuario,sufijo) in MODULOS.items():
        destino=RAIZ/f'02_Microservicios/{modulo}/.env'
        if destino.exists():
            print(f'  [CONSERVADO] {modulo}: ya tiene .env. No sobrescribo tus datos.')
            continue
        # Solo durante práctica privada. Estos usuarios fueron creados en PASO 08.
        clave='Demo2026-'+sufijo+'!'
        host=url.hostname
        if url.port:host+=':'+str(url.port)
        db_url=urlunsplit(('postgresql',quote(usuario,safe='')+':'+quote(clave,safe='')+'@'+host,'/'+database,urlencode(params),''))
        contenido=(f'# ARCHIVO PRIVADO: no subir a repositorios ni compartir.\n'
                   f'# Microservicio {modulo}. Cambiar contrasena antes de publicar.\n'
                   f'DATABASE_URL="{db_url}"\n'
                   f'API_ACCESS_KEY="{clave_api}"\n')
        destino.write_text(contenido,encoding='utf8')
        print(f'  [CREADO] {modulo} -> {database} ({usuario})')
        creado+=1
    print(f'\nSe crearon {creado} archivos .env privados. Catálogo NO se modificó.')
    print('Si ya desplegaste los servicios o están públicos, NO uses las claves de demostración; rótalas primero.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Configura las nuevas 5 API con las claves académicas del paso 08.')
    parser.add_argument('--demo',action='store_true',help='Usar patrón de clase Demo2026-...! SOLO para pruebas locales')
    args=parser.parse_args()
    configurar(demo=args.demo)
