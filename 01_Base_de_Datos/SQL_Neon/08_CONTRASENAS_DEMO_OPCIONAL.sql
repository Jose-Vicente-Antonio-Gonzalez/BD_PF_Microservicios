-- ===============================================================
-- PASO 08 (OPCIONAL): CONTRASENAS SIMPLES PARA PRUEBAS DE CLASE
-- EJECUTAR EN NEON SQL EDITOR -> DATABASE: neondb.
-- NO volver a ejecutar 00-07, NO crea ni altera datos de negocio.
-- Ejecucion UNA SOLA VEZ: cambia contrasenas de 11 usuarios LOGIN.
-- No cambia usr_integracion_ro ni las vistas ni los enlaces dblink.
-- IMPORTANTE: uso exclusivo de una RAMA DE PRUEBAS aislada.
-- NO publicar ni utilizar estas claves para despliegue abierto.
-- Los roles rol_* NOLOGIN siguen siendo grupos sin contrasena.
-- ===============================================================

DO $demo$
DECLARE
    r RECORD;
    nueva_clave TEXT;
BEGIN
    FOR r IN
        SELECT x.usuario, x.sufijo
        FROM (VALUES
            ('usr_catalogo_app'::text, 'Catalogo'::text),
            ('usr_identidad_app'::text, 'Identidad'::text),
            ('usr_compras_app'::text, 'Compras'::text),
            ('usr_inventarios_app'::text, 'Inventarios'::text),
            ('usr_ventas_app'::text, 'Ventas'::text),
            ('usr_reportes_app'::text, 'Reportes'::text),
            ('usr_vendedor_sede_1'::text, 'Sede1'::text),
            ('usr_vendedor_sede_2'::text, 'Sede2'::text),
            ('usr_vendedor_sede_3'::text, 'Sede3'::text),
            ('usr_vendedor_sede_4'::text, 'Sede4'::text),
            ('usr_auditor_app'::text, 'Auditor'::text)
        ) AS x(usuario, sufijo)
    LOOP
        -- Validar existencia y permiso LOGIN antes de editar.
        IF NOT EXISTS (
            SELECT 1 FROM pg_roles
            WHERE rolname = r.usuario AND rolcanlogin = TRUE
        ) THEN
            RAISE EXCEPTION 'No existe usuario LOGIN: %', r.usuario;
        END IF;

        -- Regla de clase: Demo2026-<Sufijo>!
        nueva_clave := 'Demo2026-' || r.sufijo || '!';
        EXECUTE format('ALTER ROLE %I WITH PASSWORD %L', r.usuario, nueva_clave);
    END LOOP;
    RAISE NOTICE 'Contrasenas de demostracion configuradas en 11 usuarios LOGIN.';
    RAISE NOTICE 'usr_integracion_ro se mantuvo SIN CAMBIOS.';
END
$demo$;

-- COMPROBACION: esto NO muestra las contrasenas, solo confirma LOGIN.
SELECT rolname AS usuario, rolcanlogin AS permite_login
FROM pg_roles
WHERE rolname IN (
    'usr_catalogo_app',
    'usr_identidad_app',
    'usr_compras_app',
    'usr_inventarios_app',
    'usr_ventas_app',
    'usr_reportes_app',
    'usr_vendedor_sede_1',
    'usr_vendedor_sede_2',
    'usr_vendedor_sede_3',
    'usr_vendedor_sede_4',
    'usr_auditor_app'
)
ORDER BY rolname;
-- Resultado esperado: 11 filas, todas con permite_login = true.
