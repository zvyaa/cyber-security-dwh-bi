"""
run_etl.py  —  PIPELINE LENGKAP: Extract -> Transform -> Load STG -> Load DWH -> Validasi
Inilah satu-satunya skrip yang perlu dijalankan (manual, atau oleh Windows Task Scheduler lewat scheduler/run_job.ps1).

    python etl/run_etl.py                       # dijalankan manual
    python etl/run_etl.py --triggered-by scheduler

Kode keluar (exit code): 0 = SUKSES, 1 = GAGAL  -> dipakai scheduler untuk retry/notifikasi.
Setiap batch tercatat di meta.etl_run, meta.etl_step_log, meta.data_lineage,
meta.validation_issue, dan meta.validation_result.
"""
import argparse
import sys
import time

from extract import extract_all
from load import (connect, ensure_schema, finish_run, load_dw, load_staging, log_step,
                  save_issues, save_lineage, start_run, validate)
from logger import get_logger
from transform import summary, transform_all

log = get_logger("run_etl")


def main(triggered_by: str) -> int:
    t_start = time.time()
    log.info("#" * 60)
    log.info(f"PIPELINE ETL dimulai (triggered_by={triggered_by})")

    # Koneksi: 'conn' untuk data (transaksi), 'meta' untuk catatan (autocommit)
    try:
        conn = connect(autocommit=False)
        meta = connect(autocommit=True)
        ensure_schema(conn)
        run_id = start_run(meta, triggered_by)
    except Exception as e:
        log.error(f"Tidak bisa terhubung / menyiapkan database: {e}")
        log.error("Cek: Docker Desktop menyala? container cyber_dwh_db 'healthy'? isi .env benar?")
        return 1

    log.info(f"run_id = {run_id}")
    step = "EXTRACT"
    try:
        # 1. EXTRACT
        t0 = time.time()
        raw, lineage = extract_all()
        save_lineage(meta, run_id, lineage)
        log_step(meta, run_id, step, rows_out=int(lineage["rows_extracted"].sum()),
                 duration=time.time() - t0, message=f"{len(lineage)} sheet dari 4 sumber")

        # 2. TRANSFORM
        step = "TRANSFORM"
        t0 = time.time()
        tables = transform_all(raw)
        for s in summary:
            log_step(meta, run_id, step, s["table"], s["rows_in"], s["rows_out"])
        save_issues(meta, run_id, tables["validation_issues"])
        log_step(meta, run_id, step, duration=time.time() - t0,
                 message=f"{len(tables['validation_issues'])} catatan validasi")

        # 3. LOAD STAGING
        step = "LOAD_STG"
        load_staging(conn, meta, run_id)

        # 4. LOAD DWH
        step = "LOAD_DW"
        load_dw(conn, meta, run_id)

        # 5. VALIDASI (quality gate)
        step = "VALIDATE"
        passed = validate(conn, meta, run_id)
        log_step(meta, run_id, step, status="SUCCESS" if passed else "FAILED")

    except Exception as e:
        log.exception(f"GAGAL di langkah {step}: {e}")
        log_step(meta, run_id, step, status="FAILED", message=str(e)[:1000])
        finish_run(meta, run_id, "FAILED", f"Gagal di {step}: {str(e)[:500]}")
        conn.close(); meta.close()
        return 1

    duration = time.time() - t_start
    if passed:
        finish_run(meta, run_id, "SUCCESS", f"Selesai dalam {duration:.1f} detik")
        log.info(f"PIPELINE SUKSES (run_id={run_id}, {duration:.1f} detik). Dashboard boleh di-refresh.")
        code = 0
    else:
        finish_run(meta, run_id, "FAILED", "Validasi tidak lulus - dashboard JANGAN di-refresh")
        log.error(f"PIPELINE SELESAI TAPI VALIDASI GAGAL (run_id={run_id}). Cek meta.validation_result.")
        code = 1

    conn.close(); meta.close()
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pipeline ETL Cyber Security DWH")
    parser.add_argument("--triggered-by", default="manual", help="manual / scheduler")
    args = parser.parse_args()
    sys.exit(main(args.triggered_by))
