# Empresa Comercial | Documentación técnica

Esta carpeta organiza la implementación en el orden en que se construyó y en que debe verificarse. No es necesario instalar de nuevo PostgreSQL ni crear otras bases de datos.

| Documento | Contenido | Cuándo consultarlo |
|---|---|---|
| `01_INSTALACION_NEON.md` | Bases, SQL, roles, fragmentación y `dblink` | Para revisar la instalación de Neon |
| `02_ESTRUCTURA_Y_EJECUCION.md` | Carpetas, Python, FastAPI, puertos y navegación | Para encender y comprender el sistema local |
| `03_OPERACIONES_Y_PRUEBAS.md` | Consultas, registros, integración y evidencias | Para comprobar resultados y preparar la sustentación |
| `04_PUBLICACION_REMOTA.md` | Seguridad y despliegue HTTPS | Antes de compartir el acceso con otros equipos |
| `05_REGISTRO_DE_AVANCE.md` | Estado comprobado y pendientes | Para seguir el proyecto sin perder decisiones |

**Archivos que se conservan fuera de este índice:**
- `01_Base_de_Datos/SQL_Neon/`: los SQL 00--08 ya utilizados; no volver a ejecutarlos.
- `CREDENCIALES_DEMO_PRIVADAS.md`: registro local de claves académicas; no debe subirse a Git ni distribuirse.
- `03_Despliegue/`: configuraciones de publicación y archivos de automatización.
- Diagramas y entregables académicos existentes: conservarlos sin mezclarlos con el código.

Los documentos antiguos con nombre `GUIA_FASE*`, `BITACORA_FASE*` o `GUIA_0*_` pueden moverse a `04_Documentacion/_Historico/` después de copiar estos manuales. No se eliminan datos ni se cambia el funcionamiento de las API.
