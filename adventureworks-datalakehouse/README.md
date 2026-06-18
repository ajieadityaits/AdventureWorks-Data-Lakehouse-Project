# AdventureWorks Data Lakehouse Project

Project ini membangun Data Lakehouse untuk skenario AdventureWorks:

- OLTP online retail dari PostgreSQL.
- Penjualan toko/offline dari PostgreSQL berdasarkan kolom `salespersonid`.
- Review pelanggan dari JSON REST API Marketplace/Twitter/X sebagai sumber data semi/tidak terstruktur.
- Data lake dengan arsitektur Bronze, Silver, Gold.
- Data warehouse lokal menggunakan DuckDB.
- Dashboard dapat dibuat di Power BI dari DuckDB/Gold parquet.

## Struktur Folder

```text
adventureworks-datalakehouse/
  config/                 Konfigurasi query sumber data
  lake/
    ingest/
      raw_json/           Letakkan JSON review REST API Marketplace di sini
      source_excel/       Fallback opsional jika offline sales memakai file
      source_reviews/     Fallback opsional untuk file review lama
    bronze/               Raw ingestion output
    silver/               Cleaned/validated output
    gold/                 Star schema parquet output
  docs/                   Bahan laporan, capture, dan presentasi
  etl/                    Kode pipeline batch
  sql/                    Referensi SQL warehouse
  templates/              Template format input data
  warehouse/              File DuckDB output
```

## Alur Project

1. Extract data PostgreSQL dan JSON review ke Bronze.
2. Bersihkan nama kolom, tipe data, duplikasi, dan format tanggal ke Silver.
3. Bentuk tabel dimensi dan fakta ke Gold.
4. Load Gold ke DuckDB sebagai data warehouse.
5. Hubungkan Power BI ke DuckDB/parquet untuk dashboard.

## Setup

```powershell
cd "D:\SI SEMESTER 4\DLH\AdventureWorks Data Lakehouse Project\adventureworks-datalakehouse"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Isi `.env` sesuai koneksi PostgreSQL lokal yang juga dipakai DBeaver.

Contoh isi `.env`:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DATABASE=adventureworks
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password_kamu
```

## Konfigurasi PostgreSQL

Edit [config/source_tables.yml](/mnt/d/SI SEMESTER 4/DLH/AdventureWorks Data Lakehouse Project/adventureworks-datalakehouse/config/source_tables.yml) agar query sesuai nama tabel AdventureWorks di PostgreSQL kamu.

Untuk melihat tabel dan kolom PostgreSQL dari `.env`, jalankan:

```powershell
python -m etl.utils.inspect_postgres
```

Kolom alias penting untuk `online_sales` dan `offline_sales`:

- `sales_order_id`
- `order_date`
- `modified_date`
- `product_id`
- `product_name`
- `customer_id`
- `customer_name`
- `order_qty`
- `unit_price`
- `line_total`
- `sales_channel`
- `salesperson` khusus offline sales

Jika dosen meminta incremental extraction, ubah `mode: full` menjadi `mode: incremental` dan pastikan `watermark_column` tersedia di hasil query.

## Input Penjualan Offline

Konfigurasi utama project mengambil offline sales dari PostgreSQL OLTP pada query `offline_sales` di:

```text
config/source_tables.yml
```

Query tersebut memakai:

```sql
WHERE h.salespersonid IS NOT NULL
```

Kolom `salesperson` dibuat dari nama salesperson jika tersedia. Karena tabel `person.person` pada database lokal bisa kosong, pipeline memakai fallback label seperti `Salesperson 274`.

Jika dosen tetap meminta file eksternal, extractor Excel/CSV masih tersedia sebagai fallback. Letakkan file `.xlsx`, `.xls`, atau `.csv` di:

```text
lake/ingest/source_excel/
```

Contoh kolom ada di [templates/offline_sales_template.csv](/mnt/d/SI SEMESTER 4/DLH/AdventureWorks Data Lakehouse Project/adventureworks-datalakehouse/templates/offline_sales_template.csv).

## Input Review Twitter/X JSON

Letakkan file `.json` hasil REST API Marketplace/Twitter/X di:

```text
lake/ingest/raw_json/
```

Contoh nama file:

```text
twitter_reviews_2025-06-01.json
twitter_reviews_2025-06-02.json
twitter_reviews_2025-06-03.json
```

Pipeline menerima JSON berbentuk list langsung atau response berbungkus key `data`, `reviews`, `results`, atau `items`. Jika `lake/ingest/raw_json` kosong, pipeline masih bisa membaca fallback lama dari `lake/ingest/source_reviews/`.

## Menjalankan Batch

Catatan dosen: jangan eksekusi file satu per satu. Karena itu jalankan satu batch berikut:

```powershell
cd "D:\SI SEMESTER 4\DLH\AdventureWorks Data Lakehouse Project\adventureworks-datalakehouse"
.\.venv\Scripts\activate
python -m etl.run_pipeline
```

Output utama:

- `lake/bronze/`
- `lake/silver/`
- `lake/gold/`
- `warehouse/adventureworks_lakehouse.duckdb`

## Query Cek Hasil DuckDB

```powershell
python
```

Lalu jalankan kode Python berikut:

```python
import duckdb
con = duckdb.connect("warehouse/adventureworks_lakehouse.duckdb")
print(con.execute("SHOW TABLES").fetchdf())
print(con.execute("SELECT * FROM vw_sales_summary LIMIT 10").fetchdf())
```

## Dashboard Power BI

Pilihan koneksi:

- Import file parquet dari `lake/gold/`.
- Atau gunakan DuckDB connector/ODBC jika tersedia di laptop.

Visual yang disarankan:

- Total sales per bulan.
- Total quantity per channel online vs store.
- Top product by revenue.
- Salesperson performance.
- Review sentiment distribution.
- Average sentiment score by product.
- Perbandingan revenue dan sentimen produk.

## Output Tugas

- Report PDF: gunakan draft di `docs/report_draft.md`.
- Data Lake Project Description: gunakan `docs/project_description.md`.
- Scenario tambahan: sudah ada di draft, boleh disesuaikan.
- Kontribusi anggota tim: isi `docs/team_contribution.md`.
- Dokumentasi output/capture: ikuti `docs/capture_checklist.md`.
- Video presentation maksimum 10 menit: ikuti `docs/video_script.md`.
