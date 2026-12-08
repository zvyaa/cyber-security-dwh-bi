-- 02_rbac_test.sql
-- Uji least privilege: setiap role dicoba membaca/menulis tabel yang boleh dan yang tidak boleh.
-- Dijalankan oleh dwh_admin. SET LOCAL ROLE meniru login role lain tanpa perlu password.
-- Setiap percobaan dibatalkan (rollback) sehingga tidak ada data yang berubah.

CREATE TEMP TABLE rbac_test (
    no         INT,
    role_name  TEXT,
    aksi       TEXT,
    diharapkan TEXT,
    aktual     TEXT
);

CREATE OR REPLACE FUNCTION pg_temp.coba(p_no INT, p_role TEXT, p_sql TEXT, p_expect TEXT)
RETURNS VOID LANGUAGE plpgsql AS $$
DECLARE hasil TEXT;
BEGIN
    BEGIN
        EXECUTE format('SET LOCAL ROLE %I', p_role);
        EXECUTE p_sql;
        RAISE EXCEPTION 'batalkan percobaan' USING ERRCODE = 'P0001';
    EXCEPTION
        WHEN insufficient_privilege THEN hasil := 'DITOLAK';
        WHEN raise_exception        THEN hasil := 'DIIZINKAN';
    END;
    INSERT INTO rbac_test VALUES (p_no, p_role, p_sql, p_expect, hasil);
END $$;

SELECT pg_temp.coba(1,  'bi_reader',  'SELECT count(*) FROM dw.fact_vulnerability', 'DIIZINKAN');
SELECT pg_temp.coba(2,  'bi_reader',  'SELECT count(*) FROM stg.kev', 'DITOLAK');
SELECT pg_temp.coba(3,  'bi_reader',  'SELECT count(*) FROM meta.etl_run', 'DITOLAK');
SELECT pg_temp.coba(4,  'bi_reader',  'DELETE FROM dw.dim_vendor WHERE false', 'DITOLAK');
SELECT pg_temp.coba(5,  'analyst',    'SELECT count(*) FROM meta.validation_result', 'DIIZINKAN');
SELECT pg_temp.coba(6,  'analyst',    'SELECT count(*) FROM meta.data_lineage', 'DITOLAK');
SELECT pg_temp.coba(7,  'auditor',    'SELECT count(*) FROM meta.data_lineage', 'DIIZINKAN');
SELECT pg_temp.coba(8,  'auditor',    'SELECT count(*) FROM dw.fact_vulnerability', 'DITOLAK');
SELECT pg_temp.coba(9,  'etl_writer', 'DELETE FROM stg.kev WHERE false', 'DIIZINKAN');
SELECT pg_temp.coba(10, 'etl_writer', 'CREATE TABLE dw.coba_ddl (id INT)', 'DITOLAK');

SELECT no, role_name, aksi, diharapkan, aktual,
       CASE WHEN diharapkan = aktual THEN 'LULUS' ELSE 'GAGAL' END AS hasil
FROM rbac_test ORDER BY no;
