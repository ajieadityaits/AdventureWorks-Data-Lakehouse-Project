# Data Contract

Dokumen ini menjelaskan format kolom yang disarankan agar pipeline berjalan lancar.

## PostgreSQL Online Sales dan Offline Sales

Query `online_sales` dan `offline_sales` di `config/source_tables.yml` sebaiknya menghasilkan kolom:

| Kolom | Keterangan |
|---|---|
| `sales_order_id` | ID transaksi/order |
| `order_date` | Tanggal order |
| `modified_date` | Tanggal update untuk watermark |
| `product_id` | ID produk |
| `product_name` | Nama produk |
| `customer_id` | ID customer |
| `customer_name` | Nama customer |
| `order_qty` | Jumlah produk |
| `unit_price` | Harga satuan |
| `line_total` | Total penjualan per baris |
| `sales_channel` | Isi `Online Retail` atau `Store/Salesperson` |
| `salesperson` | Wajib untuk offline sales, boleh kosong untuk online sales |

Offline sales utama diambil dari OLTP PostgreSQL dengan filter:

```sql
WHERE h.salespersonid IS NOT NULL
```

Karena database lokal bisa tidak memiliki nama salesperson di `person.person`, pipeline memberi fallback label `Salesperson <id>`.

## Excel/CSV Offline Sales Fallback

Bagian ini opsional jika dosen meminta file penjualan toko terpisah. Kolom minimal:

| Kolom | Keterangan |
|---|---|
| `sales_order_id` | ID transaksi toko |
| `order_date` | Tanggal order |
| `product_id` | ID produk |
| `product_name` | Nama produk |
| `customer_id` | ID customer jika ada |
| `customer_name` | Nama customer jika ada |
| `salesperson` | Nama salesperson |
| `order_qty` | Jumlah produk |
| `unit_price` | Harga satuan |
| `line_total` | Total penjualan |
| `sales_channel` | Isi `Store/Salesperson` |

Jika `line_total` tidak ada, pipeline akan menghitung dari `order_qty * unit_price`.

## Review Twitter/X JSON

File review utama diletakkan di:

```text
lake/ingest/raw_json/
```

Contoh struktur folder:

```text
lake/
  ingest/
    raw_json/
      twitter_reviews_2025-06-01.json
      twitter_reviews_2025-06-02.json
      twitter_reviews_2025-06-03.json
```

Kolom/field minimal pada item review:

| Kolom | Keterangan |
|---|---|
| `review_id` | ID review/tweet |
| `created_at` | Tanggal review |
| `product_id` | ID produk jika bisa dipetakan |
| `product_name` | Nama produk |
| `username` | Username reviewer jika tersedia |
| `review_text` | Isi review/tweet |
| `source_platform` | Isi `Twitter/X` |

Pipeline juga menerima alias `tweet`, `tweet_text`, atau `text` untuk isi review.

Pipeline menerima JSON berbentuk list langsung atau response API yang berisi key `data`, `reviews`, `results`, atau `items`.

Jika belum ada hasil REST API Marketplace asli, generator sample membuat file `twitter_reviews_YYYY-MM-DD.json` di `lake/ingest/raw_json`. File ini wajib dijelaskan sebagai data simulasi, bukan hasil API/crawling asli.
