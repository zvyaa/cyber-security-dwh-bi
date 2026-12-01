-- =============================================================================
-- validation_checks.sql  —  Validasi Source -> Staging -> DWH (quality gate)
-- Setiap baris: kode, nama pengecekan, nilai yang diharapkan, nilai aktual, lulus/tidak.
-- Dijalankan oleh etl/load.py setelah load; hasilnya disimpan di meta.validation_result.
-- Bisa juga dijalankan manual di pgAdmin (Query Tool) untuk demo ke dosen.
-- =============================================================================
WITH checks AS (
    -- SOURCE -> STAGING ------------------------------------------------------
    SELECT 'V01' AS check_code, 'Baris KEV: file sumber = stg.kev' AS check_name,
           (SELECT rows_extracted::TEXT FROM meta.data_lineage
             WHERE run_id = (SELECT MAX(run_id) FROM meta.data_lineage) AND sheet = 'KEV_Data') AS expected,
           (SELECT COUNT(*)::TEXT FROM stg.kev) AS actual
    UNION ALL
    SELECT 'V02', 'Baris lifecycle: file sumber = stg.lifecycle',
           (SELECT rows_extracted::TEXT FROM meta.data_lineage
             WHERE run_id = (SELECT MAX(run_id) FROM meta.data_lineage) AND sheet = 'Lifecycle_Rilis_API'),
           (SELECT COUNT(*)::TEXT FROM stg.lifecycle)
    UNION ALL
    SELECT 'V03', 'Baris mapping CTID: file sumber = stg.mapping',
           (SELECT rows_extracted::TEXT FROM meta.data_lineage
             WHERE run_id = (SELECT MAX(run_id) FROM meta.data_lineage) AND sheet = 'Sheet1'),
           (SELECT COUNT(*)::TEXT FROM stg.mapping)

    -- STAGING -> DWH ---------------------------------------------------------
    UNION ALL
    SELECT 'V04', 'CVE unik: stg.kev = fact_vulnerability',
           (SELECT COUNT(DISTINCT cve_id)::TEXT FROM stg.kev),
           (SELECT COUNT(DISTINCT cve_id)::TEXT FROM dw.fact_vulnerability)
    UNION ALL
    SELECT 'V05', 'CVE dengan produk MATCHED = fact_product_lifecycle',
           (SELECT COUNT(*)::TEXT FROM stg.kev k
              JOIN stg.product_match pm USING (vendor_name, product_name)
             WHERE pm.eol_match_status = 'MATCHED'),
           (SELECT COUNT(*)::TEXT FROM dw.fact_product_lifecycle)
    UNION ALL
    SELECT 'V06', 'Cycle lifecycle: stg = dim_lifecycle',
           (SELECT COUNT(*)::TEXT FROM stg.lifecycle),
           (SELECT COUNT(*)::TEXT FROM dw.dim_lifecycle)
    UNION ALL
    SELECT 'V07', 'Produk dengan cycle terpilih (1 per produk)',
           (SELECT COUNT(DISTINCT eol_slug)::TEXT FROM stg.lifecycle),
           (SELECT COUNT(*)::TEXT FROM dw.dim_lifecycle WHERE is_selected_cycle)
    UNION ALL
    SELECT 'V08', 'Teknik x taktik: stg = dim_attack_technique (830)',
           (SELECT COUNT(*)::TEXT FROM stg.attack_technique),
           (SELECT COUNT(*)::TEXT FROM dw.dim_attack_technique)
    UNION ALL
    SELECT 'V09', 'Software: stg = dim_software (677)',
           (SELECT COUNT(*)::TEXT FROM stg.attack_software),
           (SELECT COUNT(*)::TEXT FROM dw.dim_software)
    UNION ALL
    SELECT 'V10', 'Threat group: stg = dim_threat_group (148)',
           (SELECT COUNT(*)::TEXT FROM stg.attack_group),
           (SELECT COUNT(*)::TEXT FROM dw.dim_threat_group)
    UNION ALL
    SELECT 'V11', 'CVE yang punya mapping ATT&CK: stg = fact',
           (SELECT COUNT(DISTINCT cve_id)::TEXT FROM stg.mapping),
           (SELECT COUNT(DISTINCT cve_id)::TEXT FROM dw.fact_cve_attack_mapping)
    UNION ALL
    SELECT 'V12', 'Baris CTID_MAPPING = mapping x jumlah taktik teknik',
           (SELECT COUNT(*)::TEXT FROM stg.mapping m JOIN stg.attack_technique t USING (technique_id)),
           (SELECT COUNT(*)::TEXT FROM dw.fact_cve_attack_mapping WHERE relation_type = 'CTID_MAPPING')

    -- KONSISTENSI ANGKA BISNIS (angka yang tampil di dashboard) ---------------
    UNION ALL
    SELECT 'V13', 'Jumlah CVE per tahun: stg = DWH',
           (SELECT STRING_AGG(y || ':' || n, ', ' ORDER BY y) FROM
               (SELECT EXTRACT(YEAR FROM date_added)::INT y, COUNT(*) n FROM stg.kev GROUP BY 1) s),
           (SELECT STRING_AGG(y || ':' || n, ', ' ORDER BY y) FROM
               (SELECT d.year::INT y, COUNT(*) n FROM dw.fact_vulnerability f
                  JOIN dw.dim_date d ON d.date_key = f.date_key GROUP BY 1) s)
    UNION ALL
    SELECT 'V14', 'CVE dipakai ransomware (Known): stg = DWH',
           (SELECT COUNT(*)::TEXT FROM stg.kev WHERE ransomware_use = 'Known'),
           (SELECT COUNT(*)::TEXT FROM dw.fact_vulnerability WHERE ransomware_use = 'Known')
    UNION ALL
    SELECT 'V15', 'Jumlah baris dim_date (2021-2026)',
           '2191',
           (SELECT COUNT(*)::TEXT FROM dw.dim_date)
    UNION ALL
    SELECT 'V16', 'fact_vulnerability tanpa due_date_key (di luar dim_date)',
           '0',
           (SELECT COUNT(*)::TEXT FROM dw.fact_vulnerability WHERE due_date_key IS NULL)
)
SELECT check_code, check_name, expected, actual,
       (expected IS NOT DISTINCT FROM actual) AS passed
FROM checks
ORDER BY check_code;
