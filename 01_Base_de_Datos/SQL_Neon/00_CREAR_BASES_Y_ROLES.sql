-- PASO 00 | BASE SELECCIONADA: neondb | NO ejecutar de nuevo si ya instalaste.
-- Proyecto de practica, branch nueva. No hay DROP DATABASE ni borrados.
-- IMPORTANTE: en Neon SQL Editor ejecuta CADA CREATE DATABASE por separado:
--   selecciona UNA linea, clic Run, y repite con las siguientes cinco.
-- Esto es necesario porque CREATE DATABASE no puede ejecutarse dentro de
-- una transaccion; no se puede cambiar la BD activa con USE como en otros SGDB.
-- Al terminar las seis, selecciona y ejecuta todo el BLOQUE DE ROLES.
-- ANTES DEL BLOQUE DE ROLES: cambia la clave marcador por una CLAVE FUERTE,
-- solo para un proyecto academico. La misma clave se coloca en el PASO 06.
-- Nunca compartas scripts ya editados con claves ni capturas que las muestren.
-- =====================================================================

CREATE DATABASE bd_catalogo;
CREATE DATABASE bd_identidad;
CREATE DATABASE bd_compras;
CREATE DATABASE bd_inventarios;
CREATE DATABASE bd_ventas;
CREATE DATABASE bd_reportes;

-- BLOQUE DE ROLES: seleccionar todo desde aqui hasta el final, clic Run.
BEGIN;
DO $$
BEGIN
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_catalogo_editor') THEN
    CREATE ROLE rol_catalogo_editor NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_catalogo_app') THEN
    CREATE ROLE usr_catalogo_app LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_identidad_editor') THEN
    CREATE ROLE rol_identidad_editor NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_identidad_app') THEN
    CREATE ROLE usr_identidad_app LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_compras_editor') THEN
    CREATE ROLE rol_compras_editor NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_compras_app') THEN
    CREATE ROLE usr_compras_app LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_inventarios_editor') THEN
    CREATE ROLE rol_inventarios_editor NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_inventarios_app') THEN
    CREATE ROLE usr_inventarios_app LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_ventas_editor') THEN
    CREATE ROLE rol_ventas_editor NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_ventas_app') THEN
    CREATE ROLE usr_ventas_app LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_reportes_consulta') THEN
    CREATE ROLE rol_reportes_consulta NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_reportes_app') THEN
    CREATE ROLE usr_reportes_app LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_vendedor_sede_1') THEN
    CREATE ROLE rol_vendedor_sede_1 NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_vendedor_sede_1') THEN
    CREATE ROLE usr_vendedor_sede_1 LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_vendedor_sede_2') THEN
    CREATE ROLE rol_vendedor_sede_2 NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_vendedor_sede_2') THEN
    CREATE ROLE usr_vendedor_sede_2 LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_vendedor_sede_3') THEN
    CREATE ROLE rol_vendedor_sede_3 NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_vendedor_sede_3') THEN
    CREATE ROLE usr_vendedor_sede_3 LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_vendedor_sede_4') THEN
    CREATE ROLE rol_vendedor_sede_4 NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_vendedor_sede_4') THEN
    CREATE ROLE usr_vendedor_sede_4 LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='rol_auditor') THEN
    CREATE ROLE rol_auditor NOLOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_auditor_app') THEN
    CREATE ROLE usr_auditor_app LOGIN;
  END IF;
  IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='usr_integracion_ro') THEN
    CREATE ROLE usr_integracion_ro LOGIN;
  END IF;
END $$;

-- Es una sola cuenta de lectura que puede leer las cinco bases fuente;
-- su contraseña se usa en db_reportes para los enlaces dblink.
-- Cambia esta linea por una contrasena aleatoria de al menos 24 caracteres.
ALTER ROLE usr_integracion_ro PASSWORD 'a1b2c3d4e5f6g7h8';
GRANT rol_catalogo_editor TO usr_catalogo_app;
GRANT rol_identidad_editor TO usr_identidad_app;
GRANT rol_compras_editor TO usr_compras_app;
GRANT rol_inventarios_editor TO usr_inventarios_app;
GRANT rol_ventas_editor TO usr_ventas_app;
GRANT rol_reportes_consulta TO usr_reportes_app;
GRANT rol_vendedor_sede_1 TO usr_vendedor_sede_1;
GRANT rol_vendedor_sede_2 TO usr_vendedor_sede_2;
GRANT rol_vendedor_sede_3 TO usr_vendedor_sede_3;
GRANT rol_vendedor_sede_4 TO usr_vendedor_sede_4;
GRANT rol_auditor TO usr_auditor_app;
REVOKE CONNECT ON DATABASE bd_catalogo FROM PUBLIC;
REVOKE CONNECT ON DATABASE bd_identidad FROM PUBLIC;
REVOKE CONNECT ON DATABASE bd_compras FROM PUBLIC;
REVOKE CONNECT ON DATABASE bd_inventarios FROM PUBLIC;
REVOKE CONNECT ON DATABASE bd_ventas FROM PUBLIC;
REVOKE CONNECT ON DATABASE bd_reportes FROM PUBLIC;
GRANT CONNECT ON DATABASE bd_catalogo TO usr_catalogo_app,usr_integracion_ro;
GRANT CONNECT ON DATABASE bd_identidad TO usr_identidad_app,usr_integracion_ro;
GRANT CONNECT ON DATABASE bd_compras TO usr_compras_app,usr_integracion_ro;
GRANT CONNECT ON DATABASE bd_inventarios TO usr_inventarios_app,usr_integracion_ro;
GRANT CONNECT ON DATABASE bd_ventas TO usr_ventas_app,usr_integracion_ro;
GRANT CONNECT ON DATABASE bd_reportes TO usr_reportes_app,usr_auditor_app;
GRANT CONNECT ON DATABASE bd_ventas TO usr_vendedor_sede_1,usr_vendedor_sede_2,usr_vendedor_sede_3,usr_vendedor_sede_4;
COMMIT;

-- Comprobar: 6 filas = 6 databases.
SELECT datname FROM pg_database WHERE datname IN ('bd_catalogo','bd_identidad','bd_compras','bd_inventarios','bd_ventas','bd_reportes') ORDER BY datname;
