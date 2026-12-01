-- =============================================================================
-- 02_stg.sql  —  Skema STG (Staging / Silver)
-- Diisi ulang penuh setiap batch (TRUNCATE + COPY) dari file data/clean/*.csv
-- Tidak ada foreign key di sini: staging hanya tempat singgah sebelum DWH.
-- =============================================================================
CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.kev (
    cve_id              VARCHAR(20),
    vendor_name         VARCHAR(150),
    product_name        VARCHAR(250),
    vulnerability_name  TEXT,
    date_added          DATE,
    due_date            DATE,
    remediation_days    INT,
    ransomware_use      VARCHAR(20),
    forensic_triage     VARCHAR(10),
    short_description   TEXT,
    required_action     TEXT,
    notes               TEXT,
    source_system       VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS stg.lifecycle (
    eol_slug               VARCHAR(100),
    product_name           VARCHAR(200),
    category               VARCHAR(50),
    cycle                  VARCHAR(100),
    release_date           DATE,
    support_end_date       DATE,
    eol_date               DATE,
    extended_support_date  DATE,
    lifecycle_status       VARCHAR(30),
    is_lts                 VARCHAR(10),
    latest_version         VARCHAR(100),
    latest_release_date    DATE,
    is_selected_cycle      BOOLEAN,
    snapshot_utc           TIMESTAMPTZ,
    source_system          VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS stg.product_match (
    vendor_name       VARCHAR(150),
    product_name      VARCHAR(250),
    eol_slug          VARCHAR(100),
    candidate_slug    VARCHAR(200),
    match_method      VARCHAR(20),
    eol_match_status  VARCHAR(20),
    match_note        TEXT,
    cve_count         INT
);

CREATE TABLE IF NOT EXISTS stg.attack_tactic (
    tactic_id       VARCHAR(10),
    tactic_name     VARCHAR(100),
    source_version  VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS stg.attack_technique (
    technique_id         VARCHAR(20),
    technique_name       VARCHAR(250),
    tactic_name          VARCHAR(100),
    tactic_id            VARCHAR(10),
    is_sub_technique     BOOLEAN,
    parent_technique_id  VARCHAR(20),
    platforms            TEXT,
    url                  VARCHAR(250),
    source_version       VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS stg.attack_software (
    software_id     VARCHAR(10),
    software_name   VARCHAR(200),
    software_type   VARCHAR(20),
    platforms       TEXT,
    url             VARCHAR(250),
    source_version  VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS stg.attack_group (
    group_id           VARCHAR(10),
    group_name         VARCHAR(200),
    associated_groups  TEXT,
    url                VARCHAR(250),
    source_version     VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS stg.attack_relationship (
    source_id          VARCHAR(20),
    source_type        VARCHAR(20),
    relationship_type  VARCHAR(20),
    target_id          VARCHAR(20),
    target_type        VARCHAR(20),
    source_version     VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS stg.mapping (
    cve_id            VARCHAR(20),
    technique_id      VARCHAR(20),
    technique_name    VARCHAR(250),
    mapping_type      VARCHAR(30),
    capability_group  VARCHAR(200),
    attack_version    VARCHAR(10),
    mapping_source    VARCHAR(100)
);
