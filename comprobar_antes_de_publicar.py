"""Comprobación local de archivos y credenciales antes de subir el código."""
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

RAIZ = Path(__file__).resolve().parent
SERVICIOS = ('catalogo', 'identidad', 'compras', 'inventarios', 'ventas', 'reportes')
PATRONES_INSEGUROS = ('Demo2026-', '1234', 'ApiDemo2026-')


def revisar():
    problemas=[]
    for servicio in SERVICIOS:
        carpeta=RAIZ/'02_Microservicios'/servicio
        for archivo in ('app/main.py', 'app/panel.html', 'app/navegacion.py', 'requirements.txt'):
            if not (carpeta/archivo).is_file():
                problemas.append(f'{servicio}: falta {archivo}')
        # Solo comprueba si .env existe, NO imprime valores confidenciales.
        env=carpeta/'.env'
        if not env.exists():
            problemas.append(f'{servicio}: falta .env local (en Render se definirán variables de entorno)')
            continue
        texto=env.read_text(encoding='utf8')
        for etiqueta in PATRONES_INSEGUROS:
            if etiqueta in texto:
                problemas.append(f'{servicio}: contiene una credencial de demostración; rótala para publicar')
                break
        if not re.search(r'^DATABASE_URL=',texto,re.M):
            problemas.append(f'{servicio}: no contiene DATABASE_URL')
        if not re.search(r'^API_ACCESS_KEY=',texto,re.M):
            problemas.append(f'{servicio}: no contiene API_ACCESS_KEY')
    gitignore=RAIZ/'.gitignore'
    if not gitignore.exists():
        problemas.append('Falta .gitignore para proteger los .env.')
    else:
        txt=gitignore.read_text(encoding='utf8')
        if '.env' not in txt:problemas.append('.gitignore no excluye .env')
        if 'CREDENCIALES_DEMO_PRIVADAS.md' not in txt:
            problemas.append('.gitignore no excluye registro de contraseñas de prueba')
    print('REVISIÓN PREVIA A PUBLICACIÓN')
    if problemas:
        for problema in problemas:print(' -',problema)
        print('NO PUBLICAR hasta resolver estas observaciones.')
        return 1
    print('Archivos y credenciales de prueba revisados. Todavía debes probar el despliegue y los permisos.')
    return 0

if __name__=='__main__':sys.exit(revisar())
