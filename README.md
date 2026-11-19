# Cyber Security Data Warehouse & BI Dashboard

**Pengembangan Data Warehouse dan Dashboard Business Intelligence Analisis Keamanan Siber
Berbasis Data Kerentanan, Status Dukungan Produk, dan Teknik Serangan**

Amandha Citra Mustika — 2410817320004 — Bidang MTI
Studi kasus: PT Garda Aksara Siber (fiktif)
Metode MTI: System Usability Scale (SUS) + Nielsen Heuristic Evaluation

## Struktur folder

| Folder | Isi | Lapisan |
|---|---|---|
| `data/raw/` | File sumber asli, tidak pernah diubah | Bronze |
| `data/clean/` | Hasil transform + catatan validasi | Silver |
| `sql/init/` | Skrip pembuatan skema, tabel, dan role | – |
| `etl/` | Skrip Python Extract, Transform, Load | – |
| `logs/` | Log setiap kali ETL berjalan | – |
| `dashboard/` | File Power BI (.pbix) | – |
| `docs/` | Diagram, data dictionary, hasil SUS & Heuristic | – |
| `backup/` | Skrip backup & restore | – |

## Cara menjalankan (sementara: tahap 1)

1. Salin `.env.example` menjadi `.env`, lalu isi password.
2. Jalankan `docker compose up -d`.
3. Database bisa diakses di `localhost:5433` (pgAdmin / Power BI).

_README ini akan dilengkapi di setiap tahap._
