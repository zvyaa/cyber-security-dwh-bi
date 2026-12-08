# Cyber Security Data Warehouse & BI Dashboard

**Pengembangan Data Warehouse dan Dashboard Business Intelligence Analisis Keamanan Siber
Berbasis Data Kerentanan, Status Dukungan Produk, dan Teknik Serangan**

| | |
|---|---|
| Nama / NIM | Amandha Citra Mustika / 2410817320004 |
| Bidang | Manajemen Teknologi Informasi (MTI) |
| Studi kasus | PT Garda Aksara Siber |
| Metode MTI | System Usability Scale (SUS) sebagai metode utama, Nielsen Heuristic Evaluation sebagai pendukung |
| Dashboard v2 (final) | https://garda-cyber-risk-v2.streamlit.app |
| Dashboard v1 (sebelum evaluasi) | https://garda-cyber-risk.streamlit.app |

## Alur end-to-end

```
Sumber data (4 berkas XLSX)
  -> Extract (etl/extract.py)            data/raw      (bronze, tidak pernah diubah)
  -> Transform 27 aturan (etl/transform.py) data/clean (silver)
  -> Load staging (TRUNCATE + COPY)      skema stg
  -> Load DWH (upsert dimensi, refresh fakta, satu transaksi)  skema dw (gold, galaxy schema)
  -> Validasi 16 pemeriksaan (quality gate)                    skema meta
  -> Dashboard Streamlit (dashboard_v2) membaca skema dw
```

## Sumber data

| Sumber | Berkas di `data/raw/` | Isi |
|---|---|---|
| CISA Known Exploited Vulnerabilities | `kev/kev_snapshot_20261012.xlsx` | 1.739 CVE (3 Nov 2021 s.d. 8 Okt 2026) |
| endoflife.date API | `endoflife/endoflife_lifecycle_snapshot_20261020.xlsx` | 484 produk, 9.206 baris rilis |
| MITRE ATT&CK Enterprise v15.1 | `attack/enterprise-attack-v15.1.xlsx` | 637 teknik, 14 taktik, 677 software, 148 grup |
| CTID Mappings Explorer (KEV ke ATT&CK) | `ctid/kev-02.13.2025_attack-15.1-enterprise.xlsx` | 806 baris pemetaan |

Semua data nyata dari sumber publik, tidak ada data simulasi. `data/reference/product_alias.csv`
adalah tabel alias produk yang dikelola Data Steward untuk pencocokan nama produk KEV ke endoflife.date.

## Struktur folder

| Folder | Isi |
|---|---|
| `data/raw/` | Berkas sumber asli (bronze) |
| `data/clean/` | Hasil transform per tabel staging + `validation_issues.csv` (silver) |
| `data/reference/` | Tabel alias produk |
| `etl/` | `config.py`, `extract.py`, `transform.py`, `load.py`, `logger.py`, `run_etl.py` |
| `sql/init/` | Pembuatan skema stg, dw, meta (otomatis saat container pertama kali dibuat) |
| `sql/ddl/` | `01_meta.sql`, `02_stg.sql`, `03_dw.sql` (tabel fakta, dimensi, indeks) |
| `sql/load/` | `load_dw.sql` (staging ke DWH) |
| `sql/validation/` | `validation_checks.sql` (16 kueri rekonsiliasi sumber, staging, DWH) |
| `sql/security/` | `01_rbac.sql` (RBAC least privilege), `02_rbac_test.sql` (uji hak akses) |
| `scheduler/` | `run_job.ps1` (menjalankan job + retry), `register_tasks.ps1` (mendaftarkan task ke Windows Task Scheduler) |
| `backup/` | `backup_dwh.ps1` (pg_dump + SHA-256 + retensi), `restore_dwh.ps1` (restore + rekonsiliasi) |
| `scripts/` | `common.ps1`, `setup_rbac.ps1` |
| `dashboard/` | Dashboard v1 (sebelum evaluasi MTI) |
| `dashboard_v2/` | Dashboard v2 final: `app.py`, `db.py` (kueri ke skema dw), `style.py` |
| `logs/` | Log ETL, backup, restore, RBAC, dan job terjadwal (`*_YYYYMMDD.log`) |
| `docs/evaluasi/` | Rekap Heuristic Evaluation dan SUS |

## Cara menjalankan dari awal

Prasyarat: Docker Desktop, Python 3.12, Git.

```powershell
git clone https://github.com/zvyaa/cyber-security-dwh-bi.git
cd cyber-security-dwh-bi
copy .env.example .env                 # isi password database di .env
docker compose up -d                   # PostgreSQL 16 di localhost:5433, tunggu status healthy
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python etl\run_etl.py    # extract, transform, load, validasi (kode keluar 0 = sukses)
powershell -ExecutionPolicy Bypass -File scripts\setup_rbac.ps1   # role dan uji least privilege
```

Dashboard v2:

```powershell
copy dashboard_v2\.env.example dashboard_v2\.env    # isi koneksi database
.venv\Scripts\pip install -r dashboard_v2\requirements.txt
.venv\Scripts\streamlit run dashboard_v2\app.py
```

## Data Warehouse

Galaxy schema dengan 7 dimensi dan 3 tabel fakta di skema `dw`:

| Tabel fakta | Grain | Dimensi |
|---|---|---|
| `fact_vulnerability` | satu CVE di KEV | dim_date (tanggal masuk dan jatuh tempo, role-playing), dim_vendor, dim_product |
| `fact_product_lifecycle` | satu CVE yang produknya cocok ke satu cycle terpilih | dim_date, dim_vendor, dim_product, dim_lifecycle |
| `fact_cve_attack_mapping` | satu CVE x teknik (x software atau grup) per jenis relasi | dim_product, dim_attack_technique, dim_software, dim_threat_group |

Surrogate key SERIAL, `date_key` berformat YYYYMMDD, `cve_id` sebagai degenerate dimension, SCD Tipe 1.

## Kualitas data, logging, dan lineage

- `run_etl.py` mencatat setiap batch di `meta.etl_run` dan `meta.etl_step_log`, hash SHA-256 setiap berkas sumber di `meta.data_lineage`,
  baris bermasalah di `meta.validation_issue`, dan hasil 16 pemeriksaan di `meta.validation_result`.
- Load DWH berjalan dalam satu transaksi: bila ada error saat load, seluruh perubahan di-rollback dan isi DWH sebelumnya tetap utuh.
- Bila validasi tidak lulus, status run menjadi FAILED dan kode keluar 1; DWH dapat dikembalikan ke backup 00:30 (dibuat sebelum ETL 02:00)
  dengan `backup\restore_dwh.ps1 -TargetDb cyber_dwh -Force`.

## Keamanan (RBAC)

| Role | Hak akses | Pengguna |
|---|---|---|
| `dwh_admin` | pemilik skema, DDL, backup | DBA |
| `etl_writer` | baca-tulis stg, dw, meta (tanpa DDL) | Data Engineer / job ETL |
| `bi_reader` | SELECT skema dw saja | akun dashboard |
| `analyst` | SELECT dw + `meta.etl_run`, `meta.validation_result` | Data Analyst / SOC |
| `auditor` | SELECT seluruh skema meta | Auditor / Data Steward |

Role dibuat tanpa password; DBA memberi password secara terpisah (`ALTER ROLE ... PASSWORD`).
Credential hanya ada di `.env` dan Streamlit secrets, keduanya tidak di-upload (lihat `.gitignore`).

## Tata kelola data

| Peran | Tanggung jawab |
|---|---|
| Data Owner | Kepala divisi pemilik data; menyetujui pemakaian dan akses data |
| Data Steward | Mengelola `data/reference/product_alias.csv`, memeriksa `validation_issues.csv` dan snapshot sumber |
| Data Engineer | Memelihara ETL, skema stg/dw/meta, dan job terjadwal |
| Data Analyst | Membaca dashboard dan hasil validasi untuk analisis |
| DBA | Backup, restore, dan pemberian hak akses |
| Auditor | Membaca skema meta (riwayat run, lineage, hasil validasi) |

Lineage dan audit trail: setiap run tercatat di `meta.etl_run` beserta pemicunya (manual atau scheduler),
hash SHA-256 berkas sumber di `meta.data_lineage`, dan setiap baris fakta menyimpan `load_run_id` serta `loaded_at`.

## Penanganan error

| Kejadian | Penanganan |
|---|---|
| Database tidak dapat dihubungi | Pipeline berhenti dengan kode keluar 1; `run_job.ps1` mengulang 2 kali dengan jeda 10 menit |
| Berkas sumber hilang atau kolom berubah | Langkah EXTRACT berstatus FAILED; tidak ada data yang dimuat sebagian |
| Error SQL atau foreign key saat load | Seluruh transaksi load di-rollback; isi DWH sebelumnya tetap utuh |
| Produk tidak cocok atau ambigu | Diberi status UNMATCHED/AMBIGUOUS dan dicatat di `meta.validation_issue` |
| Validasi tidak lulus | Run berstatus FAILED; pemeriksaan yang gagal tampil di halaman Kualitas Data |
| Backup gagal atau berkas rusak | Kode keluar 1 dan pesan di `logs/backup_*.log`; restore dibatalkan bila SHA-256 tidak cocok |

## Penjadwalan, backup, dan pemulihan

Penjadwalan memakai Windows Task Scheduler. Kedua task ada di folder `\CyberDWH\` dan menjalankan `scheduler\run_job.ps1`.

| Task | Jadwal (WITA) | Isi job |
|---|---|---|
| `CyberDWH_Backup` | setiap hari 00:30, retensi 30 hari | `backup\backup_dwh.ps1`: pg_dump, verifikasi, SHA-256 |
| `CyberDWH_ETL` | setiap Senin 02:00 | `etl\run_etl.py --triggered-by scheduler`: ETL + 16 validasi |

Bila gagal (kode keluar 1), `run_job.ps1` mengulang job paling banyak 2 kali dengan jeda 10 menit.
Setiap percobaan dicatat di `logs\scheduler_YYYYMMDD.log`. Task memakai opsi StartWhenAvailable,
jadi job yang terlewat saat laptop mati dijalankan begitu laptop menyala.

```powershell
powershell -ExecutionPolicy Bypass -File scheduler\register_tasks.ps1          # daftarkan kedua task
powershell -ExecutionPolicy Bypass -File scheduler\register_tasks.ps1 -List    # cek jadwal dan hasil terakhir
powershell -ExecutionPolicy Bypass -File backup\backup_dwh.ps1                     # backup manual
powershell -ExecutionPolicy Bypass -File backup\restore_dwh.ps1                    # uji restore ke cyber_dwh_restore
powershell -ExecutionPolicy Bypass -File backup\restore_dwh.ps1 -TargetDb cyber_dwh -Force   # pemulihan sungguhan
```

Target pemulihan: RPO 24 jam (backup harian), RTO 2 jam. Uji restore menghasilkan jumlah baris
yang sama untuk seluruh tabel DWH (lihat `logs/restore_*.log`).

## Dashboard BI

Dashboard v2 (`dashboard_v2/`) membaca langsung skema `dw` melalui `db.py`, dengan cache 10 menit.

| Halaman | Isi utama |
|---|---|
| Ringkasan | KPI total CVE, CVE dipakai ransomware, median batas waktu perbaikan, CVE di produk EOL, persentase terpetakan ke ATT&CK |
| Celah Keamanan | Vendor dan produk teratas, sebaran batas waktu perbaikan, daftar CVE yang dapat dicari dan diunduh |
| Produk & EOL | CVE pada produk yang sudah, belum, atau tanpa tanggal EOL |
| Teknik Serangan | Teknik dan taktik ATT&CK yang paling sering dipakai |
| Kualitas Data | Pemeriksaan langsung terhadap skema dw dan hasil validasi run terakhir |
| Panduan | Definisi KPI, istilah, dan legenda warna |

Filter di bar atas berlaku untuk semua halaman: rentang tahun, vendor, dan status ransomware.
Grafik dapat diklik untuk menyaring tabel rincian di bawahnya.

## Validasi sumber, DWH, dan dashboard

`sql/validation/validation_checks.sql` berisi 16 pemeriksaan (V01 sampai V16) yang membandingkan
jumlah baris berkas sumber, staging, dan DWH. Hasilnya disimpan di `meta.validation_result` setiap run
dan ditampilkan di halaman Kualitas Data, sehingga angka dashboard dapat ditelusuri kembali ke sumbernya.

## Metode MTI

- **Nielsen Heuristic Evaluation** pada dashboard v1 oleh 7 evaluator (E1 sampai E7): 15 masalah ditemukan,
  5 di antaranya bernilai severity 2 ke atas dan diperbaiki di dashboard v2.
- **System Usability Scale (SUS)** oleh responden yang sama pada dashboard v1 (sesi 1) dan v2 (sesi 2),
  dianalisis dengan uji t berpasangan dan Wilcoxon. Skor naik dari kategori marginal ke acceptable.
- Rekap dan skrip Google Form ada di `docs/evaluasi/`. Hasil lengkap ada di laporan UAS.
