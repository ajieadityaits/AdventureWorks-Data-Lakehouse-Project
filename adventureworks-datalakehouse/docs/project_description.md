# Data Lake Project Description

## Nama Project

AdventureWorks Omnichannel Sales and Customer Review Data Lakehouse.

## Latar Skenario

AdventureWorks merupakan perusahaan perakitan sepeda, online retail, dan distributor utama sepeda beserta aksesorinya. Perusahaan memiliki data operasional penjualan online retail dan penjualan toko/offline di database OLTP PostgreSQL. Penjualan offline diidentifikasi dari transaksi yang memiliki `salespersonid`, sedangkan review pelanggan berasal dari JSON REST API Marketplace/Twitter/X.

Permasalahan utama yang diangkat adalah data masih tersebar pada beberapa sumber sehingga manajemen sulit mendapatkan gambaran terpadu mengenai performa penjualan lintas kanal dan persepsi pelanggan terhadap produk. Oleh karena itu, project ini membangun Data Lakehouse dengan tambahan datamart review agar data transaksi dan data review dapat dianalisis secara terintegrasi.

## Tujuan Project

1. Mengintegrasikan data penjualan online dan offline dari PostgreSQL OLTP.
2. Mengolah review Twitter/X menjadi metrik sentimen positif, netral, dan negatif.
3. Membangun Data Lake dengan lapisan Bronze, Silver, dan Gold.
4. Membangun Data Warehouse berbasis DuckDB dengan star schema.
5. Menyediakan data siap visualisasi untuk Power BI.

## Sumber Data

| Sumber | Format | Peran |
|---|---|---|
| AdventureWorks OLTP | PostgreSQL | Transaksi online retail, transaksi offline melalui salesperson, dan master produk/customer |
| Review pelanggan | JSON REST API Marketplace/Twitter/X | Analisis sentimen pelanggan |

## Arsitektur

```text
PostgreSQL OLTP           REST API Marketplace JSON
    |                              |
    +------- Extract Batch Pipeline -------+
                          |
                       Bronze
                  Raw parquet files
                          |
                       Silver
          Cleaned, standardized, validated data
                          |
                        Gold
       Star schema: dimensions and fact tables
                          |
                       DuckDB
               Local analytical warehouse
                          |
                       Power BI
```

## Medallion Layer

| Layer | Isi | Tujuan |
|---|---|---|
| Bronze | Data mentah dari PostgreSQL dan JSON review | Audit trail dan penyimpanan awal |
| Silver | Data bersih dengan kolom standar dan tipe data seragam | Validasi dan persiapan pemodelan |
| Gold | Tabel fakta dan dimensi | Konsumsi analitik dan dashboard |

## Data Warehouse

Skema Gold dirancang sebagai star schema:

- `fact_sales`: transaksi penjualan online dan offline.
- `fact_review`: review pelanggan beserta skor sentimen.
- `dim_time`: dimensi tanggal.
- `dim_product`: dimensi produk.
- `dim_customer`: dimensi pelanggan.
- `dim_salesperson`: dimensi salesperson untuk kanal toko.
- `dim_review_source`: dimensi sumber review.

## Scenario Tambahan

Selain menganalisis penjualan, AdventureWorks ingin mengetahui apakah produk dengan penjualan tinggi juga memiliki sentimen pelanggan yang positif. Jika suatu produk memiliki revenue besar namun sentimen negatif meningkat, tim produksi dapat melakukan evaluasi kualitas lebih awal. Sebaliknya, produk dengan sentimen positif dan penjualan meningkat dapat diprioritaskan untuk produksi dan promosi.

## Catatan Implementasi

Pipeline dijalankan sebagai satu batch menggunakan:

```bash
python -m etl.run_pipeline
```

Hal ini mengikuti catatan penugasan agar file tidak dieksekusi satu per satu.
