-- 01_rbac.sql
-- Role-Based Access Control (RBAC) dengan prinsip least privilege.
-- Dijalankan oleh pemilik database (dwh_admin) SETELAH skema stg, dw, meta terbentuk:
--     powershell -File scripts/setup_rbac.ps1
-- Skrip ini aman dijalankan berulang (idempotent).
--
-- Rancangan peran:
--   dwh_admin  : pemilik skema dan tabel, DDL, backup (DBA)            -> akun bawaan container
--   etl_writer : menulis ke stg, dw, meta saat ETL berjalan             (Data Engineer)
--   bi_reader  : hanya SELECT pada skema dw untuk dashboard             (akun aplikasi dashboard)
--   analyst    : SELECT pada dw + hasil validasi di meta                (Data Analyst / SOC)
--   auditor    : SELECT pada seluruh skema meta (log, lineage, validasi) (Auditor / Data Steward)
--
-- Role dibuat tanpa password. Password diberikan DBA secara terpisah, misalnya:
--     ALTER ROLE bi_reader PASSWORD '...';
-- sehingga tidak ada credential yang tersimpan di repository.

-- 1. Buat role bila belum ada --------------------------------------------------
DO $$
DECLARE r TEXT;
BEGIN
    FOREACH r IN ARRAY ARRAY['etl_writer', 'bi_reader', 'analyst', 'auditor'] LOOP
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
            EXECUTE format('CREATE ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE', r);
        END IF;
    END LOOP;
END $$;

COMMENT ON ROLE etl_writer IS 'Akun layanan ETL: tulis stg, dw, meta';
COMMENT ON ROLE bi_reader  IS 'Akun dashboard: baca skema dw saja';
COMMENT ON ROLE analyst    IS 'Analis SOC: baca dw dan hasil validasi';
COMMENT ON ROLE auditor    IS 'Auditor: baca log, lineage, dan validasi di meta';

-- 2. Tutup akses bawaan PUBLIC ---------------------------------------------------
REVOKE ALL ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON SCHEMA stg, dw, meta FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA stg, dw, meta FROM PUBLIC;

-- 3. etl_writer: baca-tulis data di tiga skema, tanpa hak DDL ------------------
GRANT CONNECT ON DATABASE cyber_dwh TO etl_writer, bi_reader, analyst, auditor;
GRANT USAGE ON SCHEMA stg, dw, meta TO etl_writer;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA stg, dw, meta TO etl_writer;
GRANT USAGE, SELECT, UPDATE ON ALL SEQUENCES IN SCHEMA stg, dw, meta TO etl_writer;

-- 4. bi_reader: hanya membaca data gold (skema dw) ------------------------------
GRANT USAGE ON SCHEMA dw TO bi_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA dw TO bi_reader;

-- 5. analyst: dw + hasil quality gate -------------------------------------------
GRANT USAGE ON SCHEMA dw, meta TO analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA dw TO analyst;
GRANT SELECT ON meta.etl_run, meta.validation_result TO analyst;

-- 6. auditor: seluruh jejak audit di meta, tanpa akses data dw ------------------
GRANT USAGE ON SCHEMA meta TO auditor;
GRANT SELECT ON ALL TABLES IN SCHEMA meta TO auditor;

-- 7. Tabel baru yang dibuat dwh_admin otomatis mengikuti aturan yang sama --------
ALTER DEFAULT PRIVILEGES IN SCHEMA stg, dw, meta
    GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON TABLES TO etl_writer;
ALTER DEFAULT PRIVILEGES IN SCHEMA stg, dw, meta
    GRANT USAGE, SELECT, UPDATE ON SEQUENCES TO etl_writer;
ALTER DEFAULT PRIVILEGES IN SCHEMA dw   GRANT SELECT ON TABLES TO bi_reader, analyst;
ALTER DEFAULT PRIVILEGES IN SCHEMA meta GRANT SELECT ON TABLES TO auditor;
