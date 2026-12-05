import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

RANSOM = "LOWER(COALESCE(f.ransomware_use, '')) = 'known'"

FV_FROM = """
FROM dw.fact_vulnerability f
JOIN dw.dim_date d ON d.date_key = f.date_key
LEFT JOIN dw.dim_vendor v ON v.vendor_key = f.vendor_key
LEFT JOIN dw.dim_product p ON p.product_key = f.product_key
"""

LC_FROM = FV_FROM + """
LEFT JOIN dw.fact_product_lifecycle fl ON fl.cve_id = f.cve_id
LEFT JOIN dw.dim_lifecycle l ON l.lifecycle_key = fl.lifecycle_key
"""

AT_FROM = """
FROM dw.fact_cve_attack_mapping m
JOIN dw.fact_vulnerability f ON f.cve_id = m.cve_id
JOIN dw.dim_date d ON d.date_key = f.date_key
LEFT JOIN dw.dim_vendor v ON v.vendor_key = f.vendor_key
LEFT JOIN dw.dim_attack_technique t ON t.technique_key = m.technique_key
LEFT JOIN dw.dim_software s ON s.software_key = m.software_key
LEFT JOIN dw.dim_threat_group g ON g.threat_group_key = m.threat_group_key
"""

cached = st.cache_data(ttl=600, show_spinner=False)


@st.cache_resource
def get_engine():
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DWH_USER"),
        password=os.getenv("DWH_PASSWORD"),
        host=os.getenv("DWH_HOST"),
        port=int(os.getenv("DWH_PORT")),
        database=os.getenv("DWH_NAME"),
    )
    return create_engine(url, pool_pre_ping=True)


def run(sql, params=None):
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def flt(y1, y2, vendors, ransom):
    cond = "d.year BETWEEN :y1 AND :y2"
    params = {"y1": int(y1), "y2": int(y2)}
    if vendors:
        cond += " AND v.vendor_name = ANY(:vendors)"
        params["vendors"] = list(vendors)
    if ransom == "Known":
        cond += f" AND {RANSOM}"
    elif ransom == "Unknown":
        cond += f" AND NOT ({RANSOM})"
    return cond, params


@cached
def filter_options():
    yrs = run(
        "SELECT MIN(d.year) AS a, MAX(d.year) AS b "
        "FROM dw.fact_vulnerability f JOIN dw.dim_date d ON d.date_key = f.date_key"
    )
    vend = run(
        "SELECT DISTINCT v.vendor_name FROM dw.fact_vulnerability f "
        "JOIN dw.dim_vendor v ON v.vendor_key = f.vendor_key ORDER BY 1"
    )
    return int(yrs.loc[0, "a"]), int(yrs.loc[0, "b"]), vend["vendor_name"].tolist()


@cached
def last_load():
    r = run("SELECT MAX(loaded_at) AS t, MAX(load_run_id) AS r FROM dw.fact_vulnerability").iloc[0]
    return r["t"], r["r"]


@cached
def kpi(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COUNT(DISTINCT f.cve_id) AS total_cve,
           COUNT(DISTINCT CASE WHEN {RANSOM} THEN f.cve_id END) AS ransom,
           AVG(f.remediation_days) AS avg_rem,
           PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.remediation_days) AS med_rem,
           COUNT(DISTINCT v.vendor_name) AS vendors,
           COUNT(DISTINCT p.product_key) AS products
    {FV_FROM}
    WHERE {cond}
    """
    return run(sql, params).iloc[0]


@cached
def yearly(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT d.year AS tahun,
           COUNT(DISTINCT f.cve_id) AS total,
           COUNT(DISTINCT CASE WHEN {RANSOM} THEN f.cve_id END) AS ransomware
    {FV_FROM}
    WHERE {cond}
    GROUP BY d.year
    ORDER BY d.year
    """
    return run(sql, params)


@cached
def monthly(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT d.year_month AS bulan,
           COUNT(DISTINCT f.cve_id) AS total,
           COUNT(DISTINCT CASE WHEN {RANSOM} THEN f.cve_id END) AS ransomware
    {FV_FROM}
    WHERE {cond}
    GROUP BY d.year_month
    ORDER BY d.year_month
    """
    return run(sql, params)


@cached
def vendors_top(y1, y2, vendors, ransom, n=15):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COALESCE(v.vendor_name, 'Unknown') AS vendor,
           COUNT(DISTINCT f.cve_id) AS total,
           COUNT(DISTINCT CASE WHEN {RANSOM} THEN f.cve_id END) AS ransomware
    {FV_FROM}
    WHERE {cond}
    GROUP BY 1
    ORDER BY total DESC
    LIMIT {int(n)}
    """
    return run(sql, params)


@cached
def products_top(y1, y2, vendors, ransom, n=12):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COALESCE(v.vendor_name, 'Unknown') || ' - ' || COALESCE(p.product_name, 'Unknown') AS produk,
           COUNT(DISTINCT f.cve_id) AS total
    {FV_FROM}
    WHERE {cond}
    GROUP BY 1
    ORDER BY total DESC
    LIMIT {int(n)}
    """
    return run(sql, params)


@cached
def remediation(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT f.remediation_days AS hari
    {FV_FROM}
    WHERE {cond} AND f.remediation_days IS NOT NULL
    """
    return run(sql, params)


@cached
def cve_list(y1, y2, vendors, ransom, pick, qtext):
    cond, params = flt(y1, y2, vendors, ransom)
    if pick:
        cond += " AND v.vendor_name = ANY(:pick)"
        params["pick"] = list(pick)
    if qtext:
        cond += " AND (f.cve_id ILIKE :q OR f.vulnerability_name ILIKE :q OR p.product_name ILIKE :q)"
        params["q"] = f"%{qtext}%"
    sql = f"""
    SELECT f.cve_id AS "CVE",
           v.vendor_name AS "Vendor",
           p.product_name AS "Produk",
           f.vulnerability_name AS "Nama kerentanan",
           d.full_date AS "Masuk KEV",
           f.remediation_days AS "Batas remediasi (hari)",
           f.ransomware_use AS "Ransomware"
    {FV_FROM}
    WHERE {cond}
    ORDER BY d.full_date DESC, f.cve_id
    LIMIT 2000
    """
    return run(sql, params)


@cached
def lc_kpi(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COUNT(DISTINCT f.cve_id) AS total,
           COUNT(DISTINCT CASE WHEN fl.cve_id IS NOT NULL THEN f.cve_id END) AS matched,
           COUNT(DISTINCT CASE WHEN LOWER(COALESCE(l.lifecycle_status, '')) LIKE 'sudah%' THEN f.cve_id END) AS eol,
           COUNT(DISTINCT CASE WHEN LOWER(COALESCE(l.lifecycle_status, '')) LIKE 'belum%' THEN f.cve_id END) AS supported,
           COUNT(DISTINCT CASE WHEN LOWER(COALESCE(l.lifecycle_status, '')) LIKE 'tidak%' THEN f.cve_id END) AS unmarked
    {LC_FROM}
    WHERE {cond}
    """
    return run(sql, params).iloc[0]


@cached
def lc_status(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COALESCE(l.lifecycle_status, 'Tidak cocok ke lifecycle') AS status,
           COUNT(DISTINCT f.cve_id) AS cve
    {LC_FROM}
    WHERE {cond}
    GROUP BY 1
    ORDER BY 2 DESC
    """
    return run(sql, params)


@cached
def lc_vendor(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COALESCE(v.vendor_name, 'Unknown') AS vendor,
           COALESCE(l.lifecycle_status, 'Tidak cocok ke lifecycle') AS status,
           COUNT(DISTINCT f.cve_id) AS cve
    {LC_FROM}
    WHERE {cond}
    GROUP BY 1, 2
    """
    return run(sql, params)


@cached
def lc_eol_products(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT l.product_name AS "Produk",
           l.cycle AS "Cycle",
           l.eol_date AS "Tanggal EOL",
           COUNT(DISTINCT f.cve_id) AS "CVE di KEV"
    {LC_FROM}
    WHERE {cond} AND LOWER(COALESCE(l.lifecycle_status, '')) LIKE 'sudah%'
    GROUP BY 1, 2, 3
    ORDER BY 4 DESC
    LIMIT 30
    """
    return run(sql, params)


@cached
def at_kpi(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COUNT(DISTINCT m.cve_id) AS cve,
           COUNT(DISTINCT t.technique_id) AS teknik,
           COUNT(DISTINCT t.tactic_name) AS taktik,
           COUNT(DISTINCT g.group_name) AS grup,
           COUNT(DISTINCT s.software_name) AS software
    {AT_FROM}
    WHERE {cond}
    """
    return run(sql, params).iloc[0]


@cached
def at_tactic(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT t.tactic_name AS taktik, COUNT(DISTINCT m.cve_id) AS cve
    {AT_FROM}
    WHERE {cond} AND t.tactic_name IS NOT NULL
    GROUP BY 1
    ORDER BY 2 DESC
    """
    return run(sql, params)


@cached
def at_tech(y1, y2, vendors, ransom, tactic="", n=12):
    cond, params = flt(y1, y2, vendors, ransom)
    if tactic:
        cond += " AND t.tactic_name = :tactic"
        params["tactic"] = tactic
    sql = f"""
    SELECT t.technique_id AS id, t.technique_name AS nama, COUNT(DISTINCT m.cve_id) AS cve
    {AT_FROM}
    WHERE {cond} AND t.technique_id IS NOT NULL
    GROUP BY 1, 2
    ORDER BY 3 DESC
    LIMIT {int(n)}
    """
    return run(sql, params)


@cached
def at_groups(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT g.group_name AS grup, COUNT(DISTINCT m.cve_id) AS cve
    {AT_FROM}
    WHERE {cond} AND g.group_name IS NOT NULL
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 10
    """
    return run(sql, params)


@cached
def at_type(y1, y2, vendors, ransom):
    cond, params = flt(y1, y2, vendors, ransom)
    sql = f"""
    SELECT COALESCE(m.mapping_type, 'Tidak diketahui') AS jenis, COUNT(DISTINCT m.cve_id) AS cve
    {AT_FROM}
    WHERE {cond}
    GROUP BY 1
    ORDER BY 2 DESC
    """
    return run(sql, params)


@cached
def dq_checks():
    sql = """
    SELECT
    (SELECT COUNT(*) FROM dw.fact_vulnerability) AS fv_rows,
    (SELECT COUNT(DISTINCT cve_id) FROM dw.fact_vulnerability) AS fv_cve,
    (SELECT COUNT(*) FROM dw.fact_vulnerability WHERE vendor_key IS NULL) AS null_vendor,
    (SELECT COUNT(*) FROM dw.fact_vulnerability WHERE product_key IS NULL) AS null_product,
    (SELECT COUNT(*) FROM dw.fact_vulnerability f
        LEFT JOIN dw.dim_vendor v ON v.vendor_key = f.vendor_key
        WHERE f.vendor_key IS NOT NULL AND v.vendor_key IS NULL) AS orphan_vendor,
    (SELECT COUNT(*) FROM dw.fact_vulnerability f
        LEFT JOIN dw.dim_product p ON p.product_key = f.product_key
        WHERE f.product_key IS NOT NULL AND p.product_key IS NULL) AS orphan_product,
    (SELECT COUNT(*) FROM dw.fact_vulnerability f
        JOIN dw.dim_date d1 ON d1.date_key = f.date_key
        JOIN dw.dim_date d2 ON d2.date_key = f.due_date_key
        WHERE d2.full_date < d1.full_date) AS due_before_added,
    (SELECT COUNT(*) FROM dw.fact_vulnerability f
        JOIN dw.dim_date d ON d.date_key = f.date_key
        WHERE d.full_date < DATE '2021-11-03' OR d.full_date > DATE '2026-10-08') AS out_range,
    (SELECT COUNT(*) FROM dw.fact_cve_attack_mapping m
        LEFT JOIN dw.fact_vulnerability f ON f.cve_id = m.cve_id
        WHERE f.cve_id IS NULL) AS map_not_kev,
    (SELECT COUNT(*) FROM dw.fact_product_lifecycle fl
        LEFT JOIN dw.fact_vulnerability f ON f.cve_id = fl.cve_id
        WHERE f.cve_id IS NULL) AS lc_not_kev,
    (SELECT COUNT(DISTINCT cve_id) FROM dw.fact_product_lifecycle) AS lc_cve,
    (SELECT COUNT(DISTINCT cve_id) FROM dw.fact_cve_attack_mapping) AS map_cve
    """
    return run(sql).iloc[0]


@cached
def dq_tables():
    sql = """
    SELECT 'dim_date' AS tabel, COUNT(*) AS baris FROM dw.dim_date
    UNION ALL SELECT 'dim_vendor', COUNT(*) FROM dw.dim_vendor
    UNION ALL SELECT 'dim_product', COUNT(*) FROM dw.dim_product
    UNION ALL SELECT 'dim_lifecycle', COUNT(*) FROM dw.dim_lifecycle
    UNION ALL SELECT 'dim_attack_technique', COUNT(*) FROM dw.dim_attack_technique
    UNION ALL SELECT 'dim_software', COUNT(*) FROM dw.dim_software
    UNION ALL SELECT 'dim_threat_group', COUNT(*) FROM dw.dim_threat_group
    UNION ALL SELECT 'fact_vulnerability', COUNT(*) FROM dw.fact_vulnerability
    UNION ALL SELECT 'fact_product_lifecycle', COUNT(*) FROM dw.fact_product_lifecycle
    UNION ALL SELECT 'fact_cve_attack_mapping', COUNT(*) FROM dw.fact_cve_attack_mapping
    """
    return run(sql)