# Checklist Dokumentasi Output dan Capture

Gunakan checklist ini untuk memenuhi bagian dokumentasi output pada report.

## Capture Project dan Environment

- [ ] Struktur folder project.
- [ ] File `.env.example` atau konfigurasi tanpa password.
- [ ] File `config/source_tables.yml`.
- [ ] Folder input `lake/ingest/raw_json` berisi file `twitter_reviews_YYYY-MM-DD.json`.
- [ ] Query `offline_sales` pada `config/source_tables.yml` yang memakai `salespersonid`.

## Capture Pipeline

- [ ] Terminal saat menjalankan `python -m etl.run_pipeline`.
- [ ] Output log extract PostgreSQL.
- [ ] Output log extract PostgreSQL `offline_sales`.
- [ ] Output log review sentiment.
- [ ] Folder `lake/bronze`, `lake/silver`, dan `lake/gold`.

## Capture Data Warehouse

- [ ] File `warehouse/adventureworks_lakehouse.duckdb`.
- [ ] Hasil `SHOW TABLES` di DuckDB.
- [ ] Preview `fact_sales`.
- [ ] Preview `fact_review`.
- [ ] Preview `vw_sales_summary`.
- [ ] Preview `vw_review_summary`.

## Capture Dashboard Power BI

- [ ] Halaman sales overview.
- [ ] Halaman online vs offline channel.
- [ ] Halaman salesperson performance.
- [ ] Halaman review sentiment.
- [ ] Filter/slicer waktu dan produk.

## Penjelasan Capture

Untuk setiap screenshot, tulis:

1. Nama output.
2. Tujuan output.
3. Penjelasan singkat isi output.
4. Kesimpulan dari output tersebut.
