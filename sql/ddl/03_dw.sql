-- =============================================================================
-- 03_dw.sql  —  Skema DW (Data Warehouse / Gold)
-- Galaxy schema (fact constellation): 7 dimensi + 3 fact table
-- Pendekatan Kimball. Dimensi memakai SCD Type 1 (upsert berdasarkan kunci bisnis),
-- sehingga surrogate key tetap stabil antar batch.
-- =============================================================================
CREATE SCHEMA IF NOT EXISTS dw;

-- -----------------------------------------------------------------------------
-- DIMENSI
-- -----------------------------------------------------------------------------

-- 1. dim_date: satu baris = satu hari (2021-01-01 s.d. 2026-12-31). Role-playing:
--    dipakai untuk tanggal masuk KEV (date_added) dan tenggat perbaikan (due_date).
CREATE TABLE IF NOT EXISTS dw.dim_date (
    date_key      INT PRIMARY KEY,              -- format YYYYMMDD (TE-02)
    full_date     DATE NOT NULL UNIQUE,
    day_of_month  SMALLINT NOT NULL,
    day_name      VARCHAR(10) NOT NULL,
    week_of_year  SMALLINT NOT NULL,
    month_number  SMALLINT NOT NULL,
    month_name    VARCHAR(10) NOT NULL,
    year_month    CHAR(7) NOT NULL,             -- contoh 2026-10 (untuk drill-down)
    quarter       SMALLINT NOT NULL,
    year          SMALLINT NOT NULL,
    is_weekend    BOOLEAN NOT NULL
);

-- 2. dim_vendor
CREATE TABLE IF NOT EXISTS dw.dim_vendor (
    vendor_key   SERIAL PRIMARY KEY,
    vendor_name  VARCHAR(150) NOT NULL UNIQUE,  -- kunci bisnis
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 3. dim_product (snowflake ringan: product -> vendor)
CREATE TABLE IF NOT EXISTS dw.dim_product (
    product_key       SERIAL PRIMARY KEY,
    vendor_key        INT NOT NULL REFERENCES dw.dim_vendor(vendor_key),
    product_name      VARCHAR(250) NOT NULL,
    eol_slug          VARCHAR(100),             -- terisi hanya jika MATCHED
    candidate_slug    VARCHAR(200),
    eol_match_status  VARCHAR(20) NOT NULL,     -- MATCHED / AMBIGUOUS / UNMATCHED
    match_method      VARCHAR(20),              -- EXACT / ALIAS / NONE
    match_note        TEXT,
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (vendor_key, product_name)           -- kunci bisnis
);

-- 4. dim_lifecycle: satu baris = satu produk x cycle (SEMUA cycle disimpan)
CREATE TABLE IF NOT EXISTS dw.dim_lifecycle (
    lifecycle_key          SERIAL PRIMARY KEY,
    eol_slug               VARCHAR(100) NOT NULL,
    product_name           VARCHAR(200),
    category               VARCHAR(50),
    cycle                  VARCHAR(100) NOT NULL,
    release_date           DATE,
    support_end_date       DATE,
    eol_date               DATE,                 -- NULL = tidak ada tanggal (TC-03)
    extended_support_date  DATE,
    lifecycle_status       VARCHAR(30) NOT NULL, -- Sudah EOL / Belum EOL / Tidak ditandai EOL
    days_to_eol            INT,                  -- eol_date - cutoff 2026-10-08 (negatif = sudah lewat)
    is_lts                 VARCHAR(10),
    latest_version         VARCHAR(100),
    latest_release_date    DATE,
    is_selected_cycle      BOOLEAN NOT NULL,     -- cycle yang dipakai fact_product_lifecycle
    snapshot_utc           TIMESTAMPTZ,          -- dasar peningkatan ke SCD Type 2
    updated_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (eol_slug, cycle)                     -- kunci bisnis
);

-- 5. dim_attack_technique: satu baris = teknik x taktik (637 teknik -> 830 baris, TS-04)
CREATE TABLE IF NOT EXISTS dw.dim_attack_technique (
    technique_key        SERIAL PRIMARY KEY,
    technique_id         VARCHAR(20) NOT NULL,
    technique_name       VARCHAR(250) NOT NULL,
    tactic_id            VARCHAR(10),
    tactic_name          VARCHAR(100) NOT NULL,
    is_sub_technique     BOOLEAN,
    parent_technique_id  VARCHAR(20),
    platforms            TEXT,
    url                  VARCHAR(250),
    source_version       VARCHAR(10) NOT NULL,
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (technique_id, tactic_name)
);

-- 6. dim_software
CREATE TABLE IF NOT EXISTS dw.dim_software (
    software_key    SERIAL PRIMARY KEY,
    software_id     VARCHAR(10) NOT NULL UNIQUE,
    software_name   VARCHAR(200) NOT NULL,
    software_type   VARCHAR(20),                 -- malware / tool
    platforms       TEXT,
    url             VARCHAR(250),
    source_version  VARCHAR(10) NOT NULL,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 7. dim_threat_group
CREATE TABLE IF NOT EXISTS dw.dim_threat_group (
    threat_group_key   SERIAL PRIMARY KEY,
    group_id           VARCHAR(10) NOT NULL UNIQUE,
    group_name         VARCHAR(200) NOT NULL,
    associated_groups  TEXT,
    url                VARCHAR(250),
    source_version     VARCHAR(10) NOT NULL,
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- -----------------------------------------------------------------------------
-- FACT TABLE
-- -----------------------------------------------------------------------------

-- A. fact_vulnerability — grain: satu CVE pada KEV dalam periode
CREATE TABLE IF NOT EXISTS dw.fact_vulnerability (
    vulnerability_key    SERIAL PRIMARY KEY,
    cve_id               VARCHAR(20) NOT NULL UNIQUE,   -- degenerate dimension
    date_key             INT NOT NULL REFERENCES dw.dim_date(date_key),   -- tanggal masuk KEV
    due_date_key         INT REFERENCES dw.dim_date(date_key),            -- tenggat perbaikan
    vendor_key           INT NOT NULL REFERENCES dw.dim_vendor(vendor_key),
    product_key          INT NOT NULL REFERENCES dw.dim_product(product_key),
    vulnerability_name   TEXT,
    ransomware_use       VARCHAR(20),                   -- Known / Unknown
    forensic_triage      VARCHAR(10),                   -- Yes / No
    remediation_days     INT,                           -- measure: due_date - date_added
    vulnerability_count  SMALLINT NOT NULL DEFAULT 1,   -- measure
    load_run_id          INT,
    loaded_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- B. fact_product_lifecycle — grain: satu CVE yang produknya MATCHED ke satu cycle terpilih
CREATE TABLE IF NOT EXISTS dw.fact_product_lifecycle (
    product_lifecycle_key  SERIAL PRIMARY KEY,
    cve_id                 VARCHAR(20) NOT NULL,
    date_key               INT NOT NULL REFERENCES dw.dim_date(date_key),
    vendor_key             INT NOT NULL REFERENCES dw.dim_vendor(vendor_key),
    product_key            INT NOT NULL REFERENCES dw.dim_product(product_key),
    lifecycle_key          INT NOT NULL REFERENCES dw.dim_lifecycle(lifecycle_key),
    days_eol_after_added   INT,          -- measure: eol_date - date_added (negatif = produk sudah EOL saat CVE masuk KEV)
    vulnerability_count    SMALLINT NOT NULL DEFAULT 1,
    load_run_id            INT,
    loaded_at              TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (cve_id, lifecycle_key)
);

-- C. fact_cve_attack_mapping — grain: satu CVE x teknik-taktik x mapping_type,
--    ditambah baris software/grup yang memakai teknik tsb (relasi "uses", TB-05).
--    relation_type membedakan jenis baris:
--      CTID_MAPPING  -> baris pemetaan asli (software_key & threat_group_key NULL)
--      SOFTWARE_USES -> software yang memakai teknik tsb (threat_group_key NULL)
--      GROUP_USES    -> threat group yang memakai teknik tsb (software_key NULL)
CREATE TABLE IF NOT EXISTS dw.fact_cve_attack_mapping (
    mapping_key       SERIAL PRIMARY KEY,
    cve_id            VARCHAR(20) NOT NULL,
    product_key       INT NOT NULL REFERENCES dw.dim_product(product_key),
    technique_key     INT NOT NULL REFERENCES dw.dim_attack_technique(technique_key),
    software_key      INT REFERENCES dw.dim_software(software_key),
    threat_group_key  INT REFERENCES dw.dim_threat_group(threat_group_key),
    mapping_type      VARCHAR(30) NOT NULL,   -- exploitation_technique / primary_impact / secondary_impact
    relation_type     VARCHAR(20) NOT NULL,   -- CTID_MAPPING / SOFTWARE_USES / GROUP_USES
    mapping_source    VARCHAR(100) NOT NULL,  -- TB-04
    mapping_count     SMALLINT NOT NULL DEFAULT 1,
    load_run_id       INT,
    loaded_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Indeks untuk mempercepat query dashboard
CREATE INDEX IF NOT EXISTS ix_fv_date     ON dw.fact_vulnerability(date_key);
CREATE INDEX IF NOT EXISTS ix_fv_product  ON dw.fact_vulnerability(product_key);
CREATE INDEX IF NOT EXISTS ix_fpl_life    ON dw.fact_product_lifecycle(lifecycle_key);
CREATE INDEX IF NOT EXISTS ix_fcam_cve    ON dw.fact_cve_attack_mapping(cve_id);
CREATE INDEX IF NOT EXISTS ix_fcam_tech   ON dw.fact_cve_attack_mapping(technique_key);
CREATE INDEX IF NOT EXISTS ix_fcam_rel    ON dw.fact_cve_attack_mapping(relation_type);
