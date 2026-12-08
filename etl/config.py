"""
config.py
Semua pengaturan ETL ada di satu tempat: lokasi folder, daftar sumber data,
kolom wajib, dan periode analisis. Kalau ada yang berubah (misal nama file),
cukup ubah di sini, kode lain tidak perlu disentuh.
"""
from pathlib import Path
import os

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# 1. Lokasi folder (dihitung dari posisi file ini, jadi aman dijalankan dari mana saja)
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent      # folder cyber-dwh
RAW_DIR = BASE_DIR / "data" / "raw"                    # Bronze
CLEAN_DIR = BASE_DIR / "data" / "clean"                # Silver
REFERENCE_DIR = BASE_DIR / "data" / "reference"        # tabel acuan yang dikelola Data Steward
ALIAS_FILE = REFERENCE_DIR / "product_alias.csv"       # alias produk KEV -> slug endoflife
LOG_DIR = BASE_DIR / "logs"

ATTACK_VERSION = "15.1"
CTID_MAPPING_SOURCE = "CTID KEV mapping 2025-02-13"

load_dotenv(BASE_DIR / ".env")                         # baca password dari .env

# ---------------------------------------------------------------------------
# 2. Periode analisis (sesuai laporan UTS)
# ---------------------------------------------------------------------------
PERIOD_START = "2021-11-03"     # BOD 22-01 terbit, KEV dimulai
PERIOD_END = "2026-10-08"       # dateAdded terakhir pada snapshot 12 Okt 2026

# ---------------------------------------------------------------------------
# 3. Koneksi database (dipakai di tahap Load)
#    ETL berjalan di laptop -> host localhost, port 5433 (lihat docker-compose.yml)
# ---------------------------------------------------------------------------
#    Nama variabel mengikuti .env.example (DWH_DB, DWH_ADMIN_USER, DWH_ADMIN_PASSWORD);
#    nama versi dashboard (DWH_NAME, DWH_USER, DWH_PASSWORD) juga diterima.
DB_HOST = os.getenv("DWH_HOST", "localhost")
DB_PORT = os.getenv("DWH_PORT", "5433")
DB_NAME = os.getenv("DWH_DB") or os.getenv("DWH_NAME") or "cyber_dwh"
DB_USER = os.getenv("DWH_ADMIN_USER") or os.getenv("DWH_USER") or "dwh_admin"
DB_PASSWORD = os.getenv("DWH_ADMIN_PASSWORD") or os.getenv("DWH_PASSWORD") or ""


def db_url() -> str:
    return f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


# ---------------------------------------------------------------------------
# 4. Daftar sumber data
#    Setiap sumber: file, sheet yang dibaca, dan kolom WAJIB ada.
#    Kalau kolom wajib hilang -> batch dihentikan (error handling UTS Tabel 10).
# ---------------------------------------------------------------------------
SOURCES = {
    "kev": {
        "file": RAW_DIR / "kev" / "kev_snapshot_20261012.xlsx",
        "owner": "CISA",
        "sheets": {
            "KEV_Data": [
                "cveID", "vendorProject", "product", "vulnerabilityName",
                "dateAdded", "shortDescription", "requiredAction", "dueDate",
                "knownRansomwareCampaignUse", "notes",
            ],
        },
    },
    "endoflife": {
        "file": RAW_DIR / "endoflife" / "endoflife_lifecycle_snapshot_20261020.xlsx",
        "owner": "endoflife.date",
        "sheets": {
            # Data rilis hasil API (9.206 baris) -> sumber dim_lifecycle
            "Lifecycle_Rilis_API": [
                "slug", "cycle", "releaseDate", "support", "eol",
                "latest", "latestReleaseDate", "lts", "snapshot_utc",
            ],
            # Status pemanggilan API per slug -> bukti audit extract
            "Log_Setiap_Slug": ["slug", "status", "http_status", "release_rows"],
            # Katalog produk: HANYA kolom A-J. Kolom K dst. kosong (endpoint v1 tidak diambil)
            "Katalog_Produk": [
                "Slug", "Nama Produk", "Kategori", "Tag", "URL",
                "URL Kebijakan Rilis", "Nama Alternatif", "CPE",
                "Jumlah Rilis", "Dipakai di KEV x EOL",
            ],
        },
        "usecols": {"Katalog_Produk": "A:J"},
    },
    "attack": {
        "file": RAW_DIR / "attack" / "enterprise-attack-v15.1.xlsx",
        "owner": "MITRE",
        "sheets": {
            "techniques": ["ID", "name", "tactics", "platforms", "is sub-technique", "sub-technique of", "url"],
            "tactics": ["ID", "name"],
            "software": ["ID", "name", "type", "platforms", "url"],
            "groups": ["ID", "name", "url"],
            "relationships": ["source ID", "source type", "mapping type", "target ID", "target type"],
        },
    },
    "ctid": {
        "file": RAW_DIR / "ctid" / "kev-02.13.2025_attack-15.1-enterprise.xlsx",
        "owner": "Center for Threat-Informed Defense (MITRE Engenuity)",
        "sheets": {
            "Sheet1": [
                "capability_id", "mapping_type", "attack_object_id",
                "attack_object_name", "attack_version",
            ],
        },
    },
}
