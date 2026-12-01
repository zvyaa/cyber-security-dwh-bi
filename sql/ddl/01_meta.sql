-- =============================================================================
-- 01_meta.sql  —  Skema META: logging, audit trail, data lineage, hasil validasi
-- Idempotent: aman dijalankan berulang (CREATE ... IF NOT EXISTS)
-- =============================================================================
CREATE SCHEMA IF NOT EXISTS meta;

-- Satu baris = satu kali ETL dijalankan (batch)
CREATE TABLE IF NOT EXISTS meta.etl_run (
    run_id        SERIAL PRIMARY KEY,
    started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at   TIMESTAMPTZ,
    status        VARCHAR(20) NOT NULL DEFAULT 'RUNNING',   -- RUNNING / SUCCESS / FAILED
    triggered_by  VARCHAR(50) NOT NULL DEFAULT 'manual',    -- manual / airflow
    message       TEXT
);

-- Satu baris = satu langkah di dalam batch (extract/transform/load per tabel)
CREATE TABLE IF NOT EXISTS meta.etl_step_log (
    log_id        SERIAL PRIMARY KEY,
    run_id        INT NOT NULL REFERENCES meta.etl_run(run_id),
    step          VARCHAR(30) NOT NULL,                      -- EXTRACT / TRANSFORM / LOAD_STG / LOAD_DW / VALIDATE
    table_name    VARCHAR(60),
    rows_in       INT,
    rows_out      INT,
    status        VARCHAR(20) NOT NULL,                      -- SUCCESS / FAILED
    duration_sec  NUMERIC(10,2),
    message       TEXT,
    logged_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Data lineage: file sumber mana yang dipakai di batch ini (bukti SHA-256)
CREATE TABLE IF NOT EXISTS meta.data_lineage (
    lineage_id        SERIAL PRIMARY KEY,
    run_id            INT NOT NULL REFERENCES meta.etl_run(run_id),
    source_name       VARCHAR(30),
    data_owner        VARCHAR(100),
    source_file       VARCHAR(200),
    sheet             VARCHAR(60),
    rows_extracted    INT,
    file_sha256       CHAR(64),
    extracted_at_utc  TIMESTAMPTZ
);

-- Catatan baris bermasalah dari Transform (TC-04: tidak dihapus diam-diam)
CREATE TABLE IF NOT EXISTS meta.validation_issue (
    issue_id     SERIAL PRIMARY KEY,
    run_id       INT NOT NULL REFERENCES meta.etl_run(run_id),
    rule_code    VARCHAR(10),
    source       VARCHAR(30),
    record_key   TEXT,
    message      TEXT
);

-- Hasil pengecekan Source -> Staging -> DWH (quality gate)
CREATE TABLE IF NOT EXISTS meta.validation_result (
    check_id     SERIAL PRIMARY KEY,
    run_id       INT NOT NULL REFERENCES meta.etl_run(run_id),
    check_code   VARCHAR(10),
    check_name   TEXT,
    expected     TEXT,
    actual       TEXT,
    passed       BOOLEAN,
    checked_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
