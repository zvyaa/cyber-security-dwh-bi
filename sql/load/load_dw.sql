-- =============================================================================
-- load_dw.sql  —  Memuat data dari STG (Silver) ke DW (Gold)
-- Dijalankan oleh etl/load.py di dalam SATU TRANSAKSI:
--   kalau ada satu perintah gagal -> semua dibatalkan (rollback), DWH tetap utuh.
-- run_id batch dibaca dari setting sesi 'etl.run_id' (diisi oleh load.py).
-- Urutan: dimensi dulu (supaya foreign key tersedia), lalu fact table (Tabel 16 UTS).
-- =============================================================================

-- 1. dim_date: 2021-01-01 s.d. 2026-12-31 (2.191 baris)
INSERT INTO dw.dim_date (date_key, full_date, day_of_month, day_name, week_of_year,
                         month_number, month_name, year_month, quarter, year, is_weekend)
SELECT  TO_CHAR(d, 'YYYYMMDD')::INT,
        d::DATE,
        EXTRACT(DAY FROM d),
        TRIM(TO_CHAR(d, 'Day')),
        EXTRACT(WEEK FROM d),
        EXTRACT(MONTH FROM d),
        TRIM(TO_CHAR(d, 'Month')),
        TO_CHAR(d, 'YYYY-MM'),
        EXTRACT(QUARTER FROM d),
        EXTRACT(YEAR FROM d),
        EXTRACT(ISODOW FROM d) IN (6, 7)
FROM generate_series(DATE '2021-01-01', DATE '2026-12-31', INTERVAL '1 day') AS d
ON CONFLICT (date_key) DO NOTHING;

-- 2. dim_vendor (SCD Type 1, upsert berdasarkan vendor_name)
INSERT INTO dw.dim_vendor (vendor_name)
SELECT DISTINCT vendor_name FROM stg.kev
ON CONFLICT (vendor_name) DO NOTHING;

-- 3. dim_product (hasil pencocokan produk ikut disimpan)
INSERT INTO dw.dim_product (vendor_key, product_name, eol_slug, candidate_slug,
                            eol_match_status, match_method, match_note)
SELECT v.vendor_key, pm.product_name, pm.eol_slug, pm.candidate_slug,
       pm.eol_match_status, pm.match_method, pm.match_note
FROM stg.product_match pm
JOIN dw.dim_vendor v ON v.vendor_name = pm.vendor_name
ON CONFLICT (vendor_key, product_name) DO UPDATE
   SET eol_slug         = EXCLUDED.eol_slug,
       candidate_slug   = EXCLUDED.candidate_slug,
       eol_match_status = EXCLUDED.eol_match_status,
       match_method     = EXCLUDED.match_method,
       match_note       = EXCLUDED.match_note,
       updated_at       = now();

-- 4. dim_lifecycle (semua cycle; days_to_eol dihitung terhadap cutoff 2026-10-08)
INSERT INTO dw.dim_lifecycle (eol_slug, product_name, category, cycle, release_date,
        support_end_date, eol_date, extended_support_date, lifecycle_status, days_to_eol,
        is_lts, latest_version, latest_release_date, is_selected_cycle, snapshot_utc)
SELECT eol_slug, product_name, category, cycle, release_date,
       support_end_date, eol_date, extended_support_date, lifecycle_status,
       eol_date - DATE '2026-10-08',
       is_lts, latest_version, latest_release_date, is_selected_cycle, snapshot_utc
FROM stg.lifecycle
ON CONFLICT (eol_slug, cycle) DO UPDATE
   SET product_name = EXCLUDED.product_name,       category = EXCLUDED.category,
       release_date = EXCLUDED.release_date,       support_end_date = EXCLUDED.support_end_date,
       eol_date = EXCLUDED.eol_date,               extended_support_date = EXCLUDED.extended_support_date,
       lifecycle_status = EXCLUDED.lifecycle_status, days_to_eol = EXCLUDED.days_to_eol,
       is_lts = EXCLUDED.is_lts,                   latest_version = EXCLUDED.latest_version,
       latest_release_date = EXCLUDED.latest_release_date,
       is_selected_cycle = EXCLUDED.is_selected_cycle,
       snapshot_utc = EXCLUDED.snapshot_utc,       updated_at = now();

-- 5. dim_attack_technique (teknik x taktik)
INSERT INTO dw.dim_attack_technique (technique_id, technique_name, tactic_id, tactic_name,
        is_sub_technique, parent_technique_id, platforms, url, source_version)
SELECT technique_id, technique_name, tactic_id, tactic_name,
       is_sub_technique, parent_technique_id, platforms, url, source_version
FROM stg.attack_technique
ON CONFLICT (technique_id, tactic_name) DO UPDATE
   SET technique_name = EXCLUDED.technique_name, tactic_id = EXCLUDED.tactic_id,
       is_sub_technique = EXCLUDED.is_sub_technique,
       parent_technique_id = EXCLUDED.parent_technique_id,
       platforms = EXCLUDED.platforms, url = EXCLUDED.url,
       source_version = EXCLUDED.source_version, updated_at = now();

-- 6. dim_software
INSERT INTO dw.dim_software (software_id, software_name, software_type, platforms, url, source_version)
SELECT software_id, software_name, software_type, platforms, url, source_version
FROM stg.attack_software
ON CONFLICT (software_id) DO UPDATE
   SET software_name = EXCLUDED.software_name, software_type = EXCLUDED.software_type,
       platforms = EXCLUDED.platforms, url = EXCLUDED.url,
       source_version = EXCLUDED.source_version, updated_at = now();

-- 7. dim_threat_group
INSERT INTO dw.dim_threat_group (group_id, group_name, associated_groups, url, source_version)
SELECT group_id, group_name, associated_groups, url, source_version
FROM stg.attack_group
ON CONFLICT (group_id) DO UPDATE
   SET group_name = EXCLUDED.group_name, associated_groups = EXCLUDED.associated_groups,
       url = EXCLUDED.url, source_version = EXCLUDED.source_version, updated_at = now();

-- -----------------------------------------------------------------------------
-- FACT TABLE: dimuat ulang penuh setiap batch (idempotent: hasil sama jika diulang)
-- -----------------------------------------------------------------------------
TRUNCATE dw.fact_cve_attack_mapping, dw.fact_product_lifecycle, dw.fact_vulnerability RESTART IDENTITY;

-- 8. fact_vulnerability (1 baris per CVE; produk UNMATCHED tetap dimuat, TB-02)
INSERT INTO dw.fact_vulnerability (cve_id, date_key, due_date_key, vendor_key, product_key,
        vulnerability_name, ransomware_use, forensic_triage, remediation_days, load_run_id)
SELECT k.cve_id,
       TO_CHAR(k.date_added, 'YYYYMMDD')::INT,
       dd.date_key,                                   -- NULL jika di luar rentang dim_date
       v.vendor_key,
       p.product_key,
       k.vulnerability_name, k.ransomware_use, k.forensic_triage, k.remediation_days,
       NULLIF(current_setting('etl.run_id', true), '')::INT
FROM stg.kev k
JOIN dw.dim_vendor  v ON v.vendor_name = k.vendor_name
JOIN dw.dim_product p ON p.vendor_key = v.vendor_key AND p.product_name = k.product_name
LEFT JOIN dw.dim_date dd ON dd.full_date = k.due_date;

-- 9. fact_product_lifecycle (hanya produk MATCHED, ke cycle terpilih)
INSERT INTO dw.fact_product_lifecycle (cve_id, date_key, vendor_key, product_key,
        lifecycle_key, days_eol_after_added, load_run_id)
SELECT f.cve_id, f.date_key, f.vendor_key, f.product_key, l.lifecycle_key,
       l.eol_date - k.date_added,
       NULLIF(current_setting('etl.run_id', true), '')::INT
FROM dw.fact_vulnerability f
JOIN stg.kev k           ON k.cve_id = f.cve_id
JOIN dw.dim_product p    ON p.product_key = f.product_key AND p.eol_match_status = 'MATCHED'
JOIN dw.dim_lifecycle l  ON l.eol_slug = p.eol_slug AND l.is_selected_cycle;

-- 10. fact_cve_attack_mapping
-- 10a. baris pemetaan asli CTID (software & group NULL)
INSERT INTO dw.fact_cve_attack_mapping (cve_id, product_key, technique_key, mapping_type,
        relation_type, mapping_source, load_run_id)
SELECT m.cve_id, f.product_key, t.technique_key, m.mapping_type,
       'CTID_MAPPING', m.mapping_source,
       NULLIF(current_setting('etl.run_id', true), '')::INT
FROM stg.mapping m
JOIN dw.fact_vulnerability   f ON f.cve_id = m.cve_id
JOIN dw.dim_attack_technique t ON t.technique_id = m.technique_id;

-- 10b. software yang memakai teknik tersebut (relasi "uses" ATT&CK)
INSERT INTO dw.fact_cve_attack_mapping (cve_id, product_key, technique_key, software_key,
        mapping_type, relation_type, mapping_source, load_run_id)
SELECT b.cve_id, b.product_key, b.technique_key, s.software_key,
       b.mapping_type, 'SOFTWARE_USES', 'MITRE ATT&CK v15.1 relationships',
       b.load_run_id
FROM dw.fact_cve_attack_mapping b
JOIN dw.dim_attack_technique t ON t.technique_key = b.technique_key
JOIN stg.attack_relationship r ON r.target_id = t.technique_id
                              AND r.source_type = 'software' AND r.target_type = 'technique'
JOIN dw.dim_software s         ON s.software_id = r.source_id
WHERE b.relation_type = 'CTID_MAPPING';

-- 10c. threat group yang memakai teknik tersebut (relasi "uses" ATT&CK)
INSERT INTO dw.fact_cve_attack_mapping (cve_id, product_key, technique_key, threat_group_key,
        mapping_type, relation_type, mapping_source, load_run_id)
SELECT b.cve_id, b.product_key, b.technique_key, g.threat_group_key,
       b.mapping_type, 'GROUP_USES', 'MITRE ATT&CK v15.1 relationships',
       b.load_run_id
FROM dw.fact_cve_attack_mapping b
JOIN dw.dim_attack_technique t ON t.technique_key = b.technique_key
JOIN stg.attack_relationship r ON r.target_id = t.technique_id
                              AND r.source_type = 'group' AND r.target_type = 'technique'
JOIN dw.dim_threat_group g     ON g.group_id = r.source_id
WHERE b.relation_type = 'CTID_MAPPING';
