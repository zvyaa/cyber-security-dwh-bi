-- 01_create_schemas.sql
-- Dijalankan otomatis SATU KALI saat container database pertama kali dibuat.
-- Membuat 3 skema (seperti "folder" di dalam database):

-- stg  = Staging (lapisan Silver): data bersih hasil transform, sebelum masuk DWH.
CREATE SCHEMA IF NOT EXISTS stg;

-- dw   = Data Warehouse (lapisan Gold): fact table & dimension table (galaxy schema).
CREATE SCHEMA IF NOT EXISTS dw;

-- meta = Metadata & audit: log ETL, hasil validasi, data lineage.
CREATE SCHEMA IF NOT EXISTS meta;

COMMENT ON SCHEMA stg  IS 'Staging area - data bersih sebelum dimuat ke DWH (Silver)';
COMMENT ON SCHEMA dw   IS 'Data Warehouse - galaxy schema 3 fact + 7 dimensi (Gold)';
COMMENT ON SCHEMA meta IS 'Metadata operasional: etl_log, validasi, audit trail';
