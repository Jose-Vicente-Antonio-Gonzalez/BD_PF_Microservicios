# 05. Registro de implementación y verificaciones

| Orden | Componente | Situación | Evidencia disponible |
|---|---|---|---|
| 1 | Seis bases en Neon | Instaladas | El equipo ejecutó SQL 00--06 sin errores finales |
| 2 | Vistas `dblink` y consultas SQL | Consultables | El equipo ejecutó las veinte consultas del SQL 07 |
| 3 | Usuarios y contraseñas de prueba | Configurados | Script 08 ejecutado y paneles conectados |
| 4 | Catálogo con FastAPI | Conexión y lectura verificadas | `/salud/bd` respondió con `bd_catalogo` y productos |
| 5 | Escritura desde Catálogo | Verificada por el usuario | Se registró un producto y se consultó en Neon |
| 6 | Seis microservicios locales | Funcionan según pruebas del usuario | Tres BAT ejecutados y seis paneles operativos |
| 7 | Unificación visual de Catálogo | Parche entregado; verificación visual pendiente | Sustituir solo `panel.html` y abrir `/panel` |
| 8 | Pruebas de restricciones y privilegios | No hay evidencia completa confirmada | Falta guardar casos positivos y negativos |
| 9 | Acceso HTTPS desde otro equipo | Pendiente | Preparar seguridad y alojamiento |

## Registro de incidencias

| Fecha | Servicio | Problema | Corrección | Comprobación |
|---|---|---|---|---|
| 2026-11-26 | Reportes SQL | Ambigüedad del identificador `nombre` | Renombrar variable PL/pgSQL | SQL 06 corregido |
| 2026-11-26 | Reportes SQL | `USING (id_sede)` ambiguo | Uniones `ON` explícitas | SQL 06 V2, ejecutado por el usuario |
| 2026-11-26 | Catálogo | Diferencia visual respecto a otros paneles | Alinear HTML/CSS con plantilla compartida | Pendiente de comprobación en navegador del usuario |

Al terminar cada tarea, añade: fecha, cambio, prueba, resultado y ubicación de captura. **No guardar secretos en esta bitácora.**
