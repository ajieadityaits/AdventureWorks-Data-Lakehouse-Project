# Naskah Video Presentation Maksimum 10 Menit

## 0:00-0:45 Pembukaan

Perkenalkan kelompok, judul project, dan skenario AdventureWorks. Jelaskan bahwa project mengintegrasikan PostgreSQL OLTP untuk penjualan online/offline dan JSON REST API Marketplace untuk review Twitter/X.

## 0:45-2:00 Masalah dan Tujuan

Jelaskan masalah data silo:

- Online sales ada di PostgreSQL.
- Offline/store sales diidentifikasi dari kolom `salespersonid` pada PostgreSQL.
- Review pelanggan ada di JSON REST API Marketplace/Twitter/X.

Tujuannya adalah membangun Data Lakehouse dan datamart review agar manajemen bisa melihat performa penjualan serta sentimen produk.

## 2:00-3:30 Arsitektur

Tunjukkan diagram/struktur:

```text
PostgreSQL + JSON REST API Marketplace -> Bronze -> Silver -> Gold -> DuckDB -> Power BI
```

Jelaskan fungsi Bronze, Silver, dan Gold.

## 3:30-5:30 Demo Pipeline

Tampilkan terminal menjalankan:

```bash
python -m etl.run_pipeline
```

Jelaskan bahwa pipeline dijalankan secara batch, bukan file satu per satu.

## 5:30-6:45 Data Warehouse

Tampilkan DuckDB atau hasil query:

- `fact_sales`
- `fact_review`
- `dim_product`
- `dim_time`
- `vw_sales_summary`
- `vw_review_summary`

## 6:45-8:45 Dashboard

Tampilkan dashboard Power BI:

- Total sales.
- Online vs offline sales.
- Top product.
- Salesperson performance.
- Review sentiment.
- Sentiment by product.

## 8:45-9:30 Insight

Sampaikan insight berdasarkan hasil aktual data. Contoh pola pembahasan:

- Produk dengan penjualan tertinggi adalah ...
- Kanal dengan kontribusi terbesar adalah ...
- Produk dengan sentimen negatif perlu dievaluasi ...

Jangan menyebut angka sebelum hasil dashboard tersedia.

## 9:30-10:00 Penutup

Simpulkan bahwa Data Lakehouse membantu AdventureWorks menyatukan data operasional dan review pelanggan untuk mendukung keputusan produksi dan penjualan.
