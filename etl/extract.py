"""
extract.py  —  TAHAP EXTRACT
Membaca 4 sumber data dari data/raw (Bronze) TANPA mengubah isinya.

Yang dilakukan:
  1. Cek file ada                       -> kalau tidak ada: batch dihentikan
  2. Hitung sidik jari file (SHA-256)   -> data lineage: bukti file mana yang dipakai
  3. Baca sheet yang dibutuhkan saja
  4. Cek kolom wajib ada                -> kalau skema berubah: batch dihentikan
  5. Catat jumlah baris setiap sheet    -> dipakai di validasi Source -> DWH

Cara menjalankan (dari folder cyber-dwh, venv aktif):
    python etl/extract.py
"""
import hashlib
from datetime import datetime, timezone

import pandas as pd

from config import SOURCES
from logger import get_logger

log = get_logger("extract")


class ExtractError(Exception):
    """Error khusus Extract. Kalau muncul, seluruh batch dihentikan
    supaya tidak ada data setengah-setengah yang masuk ke DWH."""


def file_sha256(path) -> str:
    """Sidik jari file. Kalau isi file berubah sedikit saja, nilainya berubah."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_source(name: str, spec: dict) -> tuple[dict, list]:
    """Membaca satu sumber. Mengembalikan (dict nama_sheet -> DataFrame, daftar catatan lineage)."""
    path = spec["file"]

    # 1. File harus ada
    if not path.exists():
        raise ExtractError(f"[{name}] File tidak ditemukan: {path}")

    # 2. Sidik jari file
    sha = file_sha256(path)
    extracted_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # 3. Sheet yang dibutuhkan harus ada
    available = pd.ExcelFile(path).sheet_names
    frames, lineage = {}, []

    for sheet, required_cols in spec["sheets"].items():
        if sheet not in available:
            raise ExtractError(f"[{name}] Sheet '{sheet}' tidak ada. Sheet tersedia: {available}")

        usecols = spec.get("usecols", {}).get(sheet)
        df = pd.read_excel(path, sheet_name=sheet, usecols=usecols)

        # 4. Kolom wajib harus ada
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise ExtractError(f"[{name}.{sheet}] Kolom wajib hilang: {missing}")

        if df.empty:
            raise ExtractError(f"[{name}.{sheet}] Sheet kosong, tidak ada baris data")

        # 5. Catat hasil
        frames[sheet] = df
        lineage.append({
            "source_name": name,
            "data_owner": spec["owner"],
            "source_file": path.name,
            "sheet": sheet,
            "rows_extracted": len(df),
            "columns": len(df.columns),
            "file_sha256": sha,
            "extracted_at_utc": extracted_at,
        })
        log.info(f"[{name}.{sheet}] OK  -> {len(df):>6,} baris, {len(df.columns)} kolom")

    return frames, lineage


def extract_all() -> tuple[dict, pd.DataFrame]:
    """Menjalankan extract untuk semua sumber.
    Mengembalikan:
      data    -> {'kev': {'KEV_Data': df}, 'attack': {'techniques': df, ...}, ...}
      lineage -> tabel ringkasan (dipakai untuk meta.etl_log & validasi)
    """
    log.info("=" * 60)
    log.info("EXTRACT dimulai")
    data, lineage_rows = {}, []

    for name, spec in SOURCES.items():
        try:
            frames, lineage = extract_source(name, spec)
        except ExtractError as e:
            log.error(str(e))
            log.error("EXTRACT DIHENTIKAN. Perbaiki file/konfigurasi lalu jalankan ulang.")
            raise
        data[name] = frames
        lineage_rows.extend(lineage)

    lineage_df = pd.DataFrame(lineage_rows)
    log.info(f"EXTRACT selesai: {len(SOURCES)} sumber, {len(lineage_df)} sheet, "
             f"{lineage_df['rows_extracted'].sum():,} baris total")
    return data, lineage_df


if __name__ == "__main__":
    data, lineage = extract_all()
    print("\nRingkasan data lineage (Extract):")
    print(lineage[["source_name", "sheet", "rows_extracted", "columns", "file_sha256"]]
          .assign(file_sha256=lambda d: d["file_sha256"].str[:12] + "...")
          .to_string(index=False))
