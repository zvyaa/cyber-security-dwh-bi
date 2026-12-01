"""
load.py  —  TAHAP LOAD (Silver -> Gold)
  1. Siapkan skema & tabel (DDL di sql/ddl/, aman dijalankan berulang)
  2. Load STAGING : TRUNCATE + COPY dari data/clean/*.csv   (satu transaksi)
  3. Load DWH     : jalankan sql/load/load_dw.sql            (satu transaksi)
  4. Validasi     : jalankan sql/validation/validation_checks.sql -> meta.validation_result

Semua catatan (run, langkah, lineage, issue, hasil validasi) ditulis ke skema META
lewat koneksi TERPISAH (autocommit), supaya log tetap tersimpan walaupun load gagal
dan di-rollback.
"""
import time

import psycopg2
from psycopg2.extras import execute_values

from config import BASE_DIR, CLEAN_DIR, DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER
from logger import get_logger

log = get_logger("load")

SQL_DIR = BASE_DIR / "sql"
DDL_FILES = ["ddl/01_meta.sql", "ddl/02_stg.sql", "ddl/03_dw.sql"]

# urutan tabel staging: nama file CSV di data/clean -> tabel stg
STAGING_TABLES = {
    "stg_kev": "stg.kev",
    "stg_lifecycle": "stg.lifecycle",
    "stg_product_match": "stg.product_match",
    "stg_attack_tactic": "stg.attack_tactic",
    "stg_attack_technique": "stg.attack_technique",
    "stg_attack_software": "stg.attack_software",
    "stg_attack_group": "stg.attack_group",
    "stg_attack_relationship": "stg.attack_relationship",
    "stg_mapping": "stg.mapping",
}

DW_TABLES = ["dim_date", "dim_vendor", "dim_product", "dim_lifecycle", "dim_attack_technique",
             "dim_software", "dim_threat_group", "fact_vulnerability",
             "fact_product_lifecycle", "fact_cve_attack_mapping"]


# -----------------------------------------------------------------------------
# Koneksi
# -----------------------------------------------------------------------------
def connect(autocommit: bool = False):
    if not DB_PASSWORD:
        raise RuntimeError("Password database kosong. Cek file .env (DWH_ADMIN_PASSWORD).")
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
                            user=DB_USER, password=DB_PASSWORD, connect_timeout=10)
    conn.autocommit = autocommit
    return conn


def read_sql(relative_path: str) -> str:
    return (SQL_DIR / relative_path).read_text(encoding="utf-8")


# -----------------------------------------------------------------------------
# Catatan ke skema META (koneksi autocommit)
# -----------------------------------------------------------------------------
def start_run(meta, triggered_by: str) -> int:
    with meta.cursor() as cur:
        cur.execute("INSERT INTO meta.etl_run (status, triggered_by) VALUES ('RUNNING', %s) RETURNING run_id",
                    (triggered_by,))
        return cur.fetchone()[0]


def finish_run(meta, run_id: int, status: str, message: str = None):
    with meta.cursor() as cur:
        cur.execute("UPDATE meta.etl_run SET status = %s, finished_at = now(), message = %s WHERE run_id = %s",
                    (status, message, run_id))


def log_step(meta, run_id, step, table=None, rows_in=None, rows_out=None,
             status="SUCCESS", duration=None, message=None):
    with meta.cursor() as cur:
        cur.execute("""INSERT INTO meta.etl_step_log
                       (run_id, step, table_name, rows_in, rows_out, status, duration_sec, message)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (run_id, step, table,
                     None if rows_in is None else int(rows_in),
                     None if rows_out is None else int(rows_out),
                     status, None if duration is None else round(duration, 2), message))


def save_lineage(meta, run_id, lineage_df):
    rows = [(run_id, r.source_name, r.data_owner, r.source_file, r.sheet,
             int(r.rows_extracted), r.file_sha256, r.extracted_at_utc)
            for r in lineage_df.itertuples()]
    with meta.cursor() as cur:
        execute_values(cur, """INSERT INTO meta.data_lineage (run_id, source_name, data_owner, source_file,
                               sheet, rows_extracted, file_sha256, extracted_at_utc) VALUES %s""", rows)


def save_issues(meta, run_id, issues_df):
    if issues_df is None or issues_df.empty:
        return
    rows = [(run_id, r.rule_code, r.source, str(r.record_key), r.message) for r in issues_df.itertuples()]
    with meta.cursor() as cur:
        execute_values(cur, """INSERT INTO meta.validation_issue (run_id, rule_code, source, record_key, message)
                               VALUES %s""", rows)


# -----------------------------------------------------------------------------
# Langkah LOAD
# -----------------------------------------------------------------------------
def ensure_schema(conn):
    """Membuat skema & tabel jika belum ada (idempotent)."""
    with conn.cursor() as cur:
        for f in DDL_FILES:
            cur.execute(read_sql(f))
    conn.commit()
    log.info("Skema meta, stg, dw siap")


def load_staging(conn, meta, run_id):
    """TRUNCATE + COPY setiap tabel staging dalam SATU transaksi."""
    t0 = time.time()
    try:
        with conn.cursor() as cur:
            for csv_name, table in STAGING_TABLES.items():
                path = CLEAN_DIR / f"{csv_name}.csv"
                if not path.exists():
                    raise FileNotFoundError(f"{path} tidak ada. Jalankan transform dulu.")
                cur.execute(f"TRUNCATE {table}")
                with open(path, "r", encoding="utf-8") as f:
                    cur.copy_expert(f"COPY {table} FROM STDIN WITH (FORMAT csv, HEADER true)", f)
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                n = cur.fetchone()[0]
                log.info(f"{table:<26} {n:>7,} baris")
                log_step(meta, run_id, "LOAD_STG", table, rows_out=n)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    log.info(f"LOAD STAGING selesai ({time.time() - t0:.1f} detik)")


def load_dw(conn, meta, run_id):
    """Menjalankan load_dw.sql dalam SATU transaksi. Gagal -> rollback, DWH lama tetap utuh."""
    t0 = time.time()
    # run_id disisipkan sebagai setting transaksi supaya tercatat di kolom load_run_id
    sql = f"SELECT set_config('etl.run_id', '{int(run_id)}', true);\n" + read_sql("load/load_dw.sql")
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            counts = {}
            for t in DW_TABLES:
                cur.execute(f"SELECT COUNT(*) FROM dw.{t}")
                counts[t] = cur.fetchone()[0]
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    duration = time.time() - t0
    for t, n in counts.items():
        log.info(f"dw.{t:<26} {n:>7,} baris")
        log_step(meta, run_id, "LOAD_DW", f"dw.{t}", rows_out=n)
    log.info(f"LOAD DWH selesai ({duration:.1f} detik)")


def validate(conn, meta, run_id) -> bool:
    """Quality gate: semua pengecekan harus lulus."""
    with conn.cursor() as cur:
        cur.execute(read_sql("validation/validation_checks.sql"))
        results = cur.fetchall()
    conn.commit()

    rows = [(run_id, code, name, expected, actual, passed) for code, name, expected, actual, passed in results]
    with meta.cursor() as cur:
        execute_values(cur, """INSERT INTO meta.validation_result
                               (run_id, check_code, check_name, expected, actual, passed) VALUES %s""", rows)

    failed = [r for r in results if not r[4]]
    for code, name, expected, actual, passed in results:
        mark = "LULUS" if passed else "GAGAL"
        (log.info if passed else log.error)(f"[{mark}] {code} {name}: expected={expected} actual={actual}")
    log.info(f"VALIDASI: {len(results) - len(failed)}/{len(results)} lulus")
    return not failed
