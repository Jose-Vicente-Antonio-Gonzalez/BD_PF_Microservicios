# Fase 4 — Paneles unificados

## Qué cambia

Esta actualización conserva las rutas FastAPI, los modelos, las consultas SQL y los seis `.env` actuales. Solo modifica la presentación de los paneles, introduce la navegación entre servicios y actualiza sus pruebas.

- Todos los paneles muestran: **Catálogo · Identidad · Compras · Inventarios · Ventas · Reportes**.
- Catálogo conserva la búsqueda por SKU/nombre, categorías, sedes, proveedores, paginación y formulario de productos.
- Los otros cinco conservan sus consultas y operaciones de registro.
- Reportes no muestra un formulario de escritura: lee únicamente las vistas de `bd_reportes`.
- Se quitan textos introductorios y expresiones de tutorial de la interfaz. La explicación del funcionamiento se conserva en la documentación.

## Instalación en tu proyecto actual

1. Cierra `INICIAR_TODO.bat` con **Ctrl+C**.
2. Haz una copia de seguridad de la carpeta completa de tu proyecto, por si deseas revertir el diseño.
3. Abre el ZIP de actualización. **Copia su contenido directamente a la raíz del proyecto actual** (la que contiene `02_Microservicios`, `INICIAR_TODO.bat`, etc.), sin crear una carpeta adicional anidada.
4. Cuando Windows lo solicite, permite reemplazar los archivos `app/main.py`, `app/panel.html` y `tests/test_api.py`. Se añade `app/navegacion.py` a cada servicio.
5. **No borres ni reemplaces** `.env`, `.venv`, `db.py`, `modelos.py`, `seguridad.py`, `comunicacion.py` o los SQL ya instalados. La actualización no contiene esos archivos.
6. Ejecuta `INICIAR_TODO.bat` y después `VERIFICAR_TODO.bat` desde otra ventana.
7. Abre `http://127.0.0.1:8001/panel`. Verifica los seis enlaces del encabezado y pasa por ellos uno a uno.
8. Comprueba que Catálogo conserva su formulario y que Reportes no muestra la opción de registrar.

No es necesario ejecutar SQL ni volver a configurar credenciales.

## Cómo funciona el menú

En local, cada enlace abre el puerto correspondiente, del 8001 al 8006.

Al publicar las API en dominios diferentes, el navegador consulta la nueva ruta **`/panel/enlaces`** de cada servicio. Este endpoint solo devuelve las URLs públicas que configures en la variable `PANEL_URLS_JSON`; no contiene credenciales de base de datos ni claves API.

Ejemplo de valor para `PANEL_URLS_JSON` (reemplaza las URLs por las reales):

```json
{"catalogo":"https://TU-CATALOGO.onrender.com","identidad":"https://TU-IDENTIDAD.onrender.com","compras":"https://TU-COMPRAS.onrender.com","inventarios":"https://TU-INVENTARIOS.onrender.com","ventas":"https://TU-VENTAS.onrender.com","reportes":"https://TU-REPORTES.onrender.com"}
```

Si se abre un panel publicado y faltan direcciones públicas, los enlaces no configurados se verán desactivados. Esto evita abrir por error el `localhost` del visitante.

## Prueba funcional mínima

| Revisión | Resultado esperado |
|---|---|
| `http://127.0.0.1:8001/panel` | Aparecen los seis módulos |
| Seleccionar Identidad | Abre el puerto 8002 |
| Seleccionar Reportes | Abre el puerto 8006 y no muestra formulario de registro |
| `http://127.0.0.1:8001/salud/bd` | Devuelve `bd_catalogo` y el número actual de productos |
| `VERIFICAR_TODO.bat` | Las seis bases y reporte corporativo responden |

El total de productos puede ser superior a 80 porque ya has agregado registros.

## Comprobación sin Neon

Los archivos `tests/test_api.py` se actualizan para reconocer los nuevos textos. Desde cada carpeta de servicio, con tus dependencias instaladas, puedes ejecutar `python -m pytest -q tests` para verificar las rutas sin alterar la base.
