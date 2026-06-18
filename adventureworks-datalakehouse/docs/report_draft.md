# Laporan Final Project Data Lakehouse

## Halaman Judul

**Judul:** Implementasi Data Lakehouse AdventureWorks untuk Integrasi Penjualan Omnichannel dan Analisis Sentimen Review Pelanggan

**Mata Kuliah:** Data Lakehouse

**Dosen Pengampu:** Faizal Mahananto, S.Kom., M.Eng., Ph.D.

**Disusun oleh:**

| Nama | NRP |
|---|---|
| [Isi Nama Anggota 1] | [Isi NRP] |
| [Isi Nama Anggota 2] | [Isi NRP] |
| [Isi Nama Anggota 3] | [Isi NRP] |

**Departemen Sistem Informasi**  
**Fakultas Teknologi Elektro dan Informatika Cerdas**  
**Institut Teknologi Sepuluh Nopember**  
**2025/2026**

---

## BAB 1 Pendahuluan

### 1.1 Latar Belakang

Perusahaan modern tidak hanya membutuhkan data operasional untuk mencatat transaksi harian, tetapi juga membutuhkan data analitis untuk memahami performa bisnis secara menyeluruh. AdventureWorks merupakan perusahaan manufaktur dan distribusi sepeda yang memiliki aktivitas penjualan melalui lebih dari satu kanal. Dalam studi kasus ini, data penjualan online dan penjualan offline tersimpan pada database operasional PostgreSQL AdventureWorks. Penjualan online diidentifikasi melalui transaksi dengan `onlineorderflag = TRUE`, sedangkan penjualan offline atau store sales diidentifikasi melalui transaksi yang memiliki `salespersonid`.

Selain data transaksi, AdventureWorks juga membutuhkan informasi dari sisi pelanggan. Review pelanggan terhadap produk dapat digunakan untuk melihat persepsi pasar, mendeteksi keluhan, dan membantu tim produksi mengevaluasi kualitas produk. Pada project ini, data review pelanggan dimodelkan sebagai data semi-terstruktur berbentuk JSON dari REST API Marketplace/Twitter/X. Karena project menggunakan data simulasi, file review disimpan pada folder `lake/ingest/raw_json` dengan pola nama `twitter_reviews_YYYY-MM-DD.json`.

Permasalahan utama yang muncul adalah data tersebut berada pada bentuk dan lokasi yang berbeda. Data transaksi berada pada sistem OLTP PostgreSQL, sedangkan data review berada pada file JSON. Jika data dianalisis secara terpisah, manajemen akan sulit mendapatkan gambaran terpadu mengenai total penjualan, performa online dan offline, produktivitas salesperson, produk dengan revenue tertinggi, serta sentimen pelanggan terhadap produk. Kondisi ini menunjukkan perlunya arsitektur penyimpanan dan pemrosesan data yang mampu mengintegrasikan berbagai sumber data menjadi satu alur analitik.

Untuk menjawab kebutuhan tersebut, project ini membangun Data Lakehouse AdventureWorks menggunakan pendekatan Medallion Architecture. Data diproses melalui tiga layer utama, yaitu Bronze untuk data mentah, Silver untuk data bersih dan tervalidasi, serta Gold untuk data siap analisis dalam bentuk tabel fakta dan dimensi. Output Gold kemudian dimuat ke DuckDB sebagai local analytical warehouse dan digunakan sebagai sumber visualisasi Power BI.

### 1.2 Rumusan Masalah

Berdasarkan latar belakang tersebut, rumusan masalah pada project ini adalah sebagai berikut:

1. Bagaimana mengintegrasikan data penjualan online dan offline dari PostgreSQL AdventureWorks ke dalam arsitektur Data Lakehouse?
2. Bagaimana membangun pipeline batch yang mampu mengekstrak data dari PostgreSQL dan JSON review, lalu memprosesnya melalui layer Bronze, Silver, dan Gold?
3. Bagaimana membentuk skema dimensional berbasis star schema agar data penjualan dan review dapat dianalisis melalui DuckDB dan Power BI?
4. Bagaimana mengolah teks review pelanggan menjadi metrik sentimen positif, netral, dan negatif?
5. Bagaimana menyajikan hasil integrasi data dalam dashboard Power BI yang mendukung analisis penjualan omnichannel dan sentimen pelanggan?

### 1.3 Tujuan

Tujuan dari project ini adalah:

1. Membangun Data Lakehouse AdventureWorks dengan struktur penyimpanan `lake/ingest`, `lake/bronze`, `lake/silver`, dan `lake/gold`.
2. Mengintegrasikan data penjualan online dan offline dari PostgreSQL AdventureWorks.
3. Mengolah data review pelanggan dari JSON menjadi datamart review dengan skor dan label sentimen.
4. Membentuk tabel fakta dan dimensi pada Gold layer untuk mendukung analisis bisnis.
5. Memuat data Gold ke DuckDB sebagai data warehouse lokal.
6. Menyediakan dataset siap visualisasi untuk dashboard Power BI.
7. Mendokumentasikan proses pipeline, hasil validasi, dan dashboard sebagai bukti implementasi.

### 1.4 Batasan Project

Batasan implementasi project ini adalah:

1. Pipeline dijalankan secara batch menggunakan perintah `python -m etl.run_pipeline`.
2. Sumber data transaksi berasal dari database PostgreSQL AdventureWorks lokal.
3. Data review Twitter/X atau Marketplace pada project ini menggunakan data simulasi berbentuk JSON, bukan hasil crawling/API asli.
4. Format penyimpanan antar-layer menggunakan Parquet.
5. Data warehouse lokal menggunakan DuckDB.
6. Visualisasi dibuat menggunakan Power BI Desktop dengan sumber data dari folder `lake/gold`.

---

## BAB 2 Landasan Teori

### 2.1 Data Lakehouse

Data Lakehouse adalah arsitektur data yang menggabungkan fleksibilitas Data Lake dan keteraturan Data Warehouse. Data Lake dapat menyimpan data dalam berbagai format, baik terstruktur, semi-terstruktur, maupun tidak terstruktur. Sementara itu, Data Warehouse menyediakan struktur data yang lebih siap untuk query analitik, pelaporan, dan dashboard.

Dalam project ini, konsep Lakehouse diterapkan dengan menyimpan hasil pemrosesan pada folder data lake berformat Parquet, lalu memuat tabel analitik ke DuckDB. Dengan pendekatan ini, data mentah tetap dapat disimpan untuk kebutuhan audit, sedangkan data yang sudah terkurasi dapat langsung digunakan untuk analisis.

### 2.2 Medallion Architecture

Medallion Architecture merupakan pola pengolahan data bertahap yang membagi data menjadi beberapa tingkat kualitas. Pada project ini digunakan tiga layer utama:

1. **Bronze Layer**  
   Bronze layer menyimpan data hasil ekstraksi dari sumber dalam bentuk yang masih mendekati data mentah. Data dari PostgreSQL dan JSON review disimpan ke folder `lake/bronze`.

2. **Silver Layer**  
   Silver layer berisi data yang sudah dibersihkan dan distandarkan. Proses pada layer ini meliputi standardisasi nama kolom menjadi `snake_case`, penghapusan duplikasi, pembersihan string kosong, normalisasi tipe data tanggal, dan normalisasi kolom penjualan atau review.

3. **Gold Layer**  
   Gold layer berisi data yang sudah siap digunakan untuk kebutuhan analitik. Pada project ini, Gold layer dibentuk menjadi tabel fakta dan dimensi, seperti `fact_sales`, `fact_review`, `dim_product`, `dim_customer`, `dim_salesperson`, `dim_review_source`, dan `dim_time`.

Pemisahan layer ini penting karena setiap tahap memiliki fungsi yang berbeda. Bronze digunakan untuk mempertahankan data hasil ekstraksi agar proses dapat ditelusuri kembali. Silver digunakan untuk memastikan struktur data lebih konsisten sebelum digabungkan. Gold digunakan untuk menyajikan data yang sudah disesuaikan dengan kebutuhan analisis bisnis. Dengan pemisahan tersebut, kesalahan pada satu tahap dapat dilacak lebih mudah tanpa harus mengulang seluruh proses dari awal secara manual.

Dari sisi pengerjaan project, Medallion Architecture juga memudahkan dokumentasi. Setiap folder output dapat dijadikan bukti bahwa pipeline benar-benar memproses data secara bertahap. Screenshot folder Bronze, Silver, dan Gold menunjukkan perubahan data dari bentuk mentah menuju bentuk siap analisis.

### 2.3 OLTP dan OLAP

OLTP atau Online Transaction Processing digunakan untuk mendukung transaksi operasional harian. Contohnya adalah database PostgreSQL AdventureWorks yang menyimpan data order, detail order, customer, produk, dan salesperson. Sistem OLTP biasanya dioptimalkan untuk operasi insert, update, dan transaksi yang membutuhkan konsistensi tinggi.

OLAP atau Online Analytical Processing digunakan untuk analisis data historis. OLAP lebih berfokus pada query agregasi, perbandingan antar periode, dan visualisasi bisnis. Dalam project ini, DuckDB digunakan sebagai engine analitik lokal untuk membaca tabel Gold dan menyediakan view ringkasan seperti `vw_sales_summary` dan `vw_review_summary`.

### 2.4 Parquet

Parquet adalah format penyimpanan data berbasis kolom. Format ini cocok untuk workload analitik karena query hanya perlu membaca kolom yang dibutuhkan. Pada project ini, seluruh output Bronze, Silver, dan Gold disimpan sebagai file Parquet agar efisien untuk diproses ulang dan mudah dihubungkan ke Power BI.

Pemilihan Parquet juga sesuai dengan karakter data lakehouse karena file dapat disimpan pada folder biasa tanpa harus selalu berada di dalam database. Pipeline Python dapat menulis Parquet pada setiap layer, DuckDB dapat membaca dan memuat file Parquet, dan Power BI dapat mengimpor file Parquet dari Gold layer. Dengan demikian, Parquet menjadi format pertukaran data yang praktis antara pipeline, warehouse lokal, dan tools visualisasi.

### 2.5 Star Schema

Star schema adalah model dimensional yang terdiri dari tabel fakta dan tabel dimensi. Tabel fakta menyimpan metrik utama, seperti transaksi penjualan atau review pelanggan. Tabel dimensi menyimpan konteks analisis, seperti waktu, produk, customer, salesperson, dan sumber review.

Pada project ini, star schema digunakan agar Power BI dapat membuat relasi yang sederhana dan mudah dipahami. `fact_sales` berelasi dengan `dim_time`, `dim_product`, `dim_customer`, dan `dim_salesperson`. Sementara itu, `fact_review` berelasi dengan `dim_time`, `dim_product`, dan `dim_review_source`.

Keuntungan star schema pada project ini adalah pemisahan antara nilai numerik transaksi dan atribut deskriptif. Misalnya, `fact_sales` menyimpan `order_qty`, `unit_price`, dan `line_total`, sedangkan nama produk berada di `dim_product`. Dengan relasi tersebut, dashboard dapat menghitung total revenue dari tabel fakta dan menampilkannya berdasarkan nama produk dari tabel dimensi. Pola yang sama juga digunakan pada review, yaitu `fact_review` menyimpan skor sentimen, sedangkan konteks produk, tanggal, dan sumber review diambil dari tabel dimensi.

### 2.6 Analisis Sentimen

Analisis sentimen adalah proses mengubah teks opini menjadi informasi yang lebih terukur. Pada project ini, review pelanggan diproses menggunakan VADER sentiment analyzer. Output dari proses ini berupa `sentiment_score` dan `sentiment_label`. Label sentimen dikategorikan menjadi:

1. `Positive` jika skor compound lebih besar atau sama dengan 0,05.
2. `Negative` jika skor compound lebih kecil atau sama dengan -0,05.
3. `Neutral` jika skor berada di antara kedua batas tersebut.

Hasil sentimen kemudian disimpan pada `fact_review` dan digunakan untuk visualisasi distribusi sentimen serta review per produk.

---

## BAB 3 Metodologi dan Implementasi

### 3.1 Gambaran Umum Sistem

Project ini membangun pipeline batch untuk memproses data AdventureWorks dari sumber operasional menjadi data siap analisis. Secara umum, alur sistem adalah sebagai berikut:

```text
PostgreSQL AdventureWorks        JSON Review Twitter/X
        |                                |
        +---------- Extract ------------+
                     |
                  Bronze
              Raw parquet files
                     |
                  Silver
       Cleaned and standardized data
                     |
                   Gold
       Fact and dimension parquet tables
                     |
                  DuckDB
        Local analytical data warehouse
                     |
                 Power BI
              Dashboard analytics
```

Alur tersebut dimulai dari dua kelompok sumber data. Kelompok pertama adalah data transaksi dan master data dari PostgreSQL AdventureWorks. Data ini bersifat terstruktur karena berada di tabel relasional. Kelompok kedua adalah data review pelanggan berbentuk JSON. Data ini bersifat semi-terstruktur karena susunan field dapat dibaca oleh mesin, tetapi isi utamanya berupa teks review yang perlu diproses lebih lanjut.

Pipeline Python bertugas mengambil kedua sumber tersebut dan menempatkannya ke Bronze layer. Setelah itu, data diproses ke Silver layer untuk dibersihkan dan distandarkan. Data dari Silver kemudian dibentuk menjadi Gold layer dalam model star schema. Tabel Gold dimuat ke DuckDB agar dapat divalidasi menggunakan query SQL dan dapat dijadikan warehouse lokal. Tahap terakhir adalah Power BI, yang digunakan untuk membuat visualisasi berdasarkan file Parquet Gold atau tabel yang sudah dimuat ke DuckDB.

Dengan rancangan ini, project tidak hanya menghasilkan dashboard, tetapi juga menunjukkan proses rekayasa data dari sumber mentah sampai data siap analisis. Hal ini penting karena final project Data Lakehouse biasanya tidak hanya menilai visualisasi akhir, tetapi juga menilai alur pipeline dan bukti transformasi data pada setiap layer.

**[PLACEHOLDER GAMBAR 1: Diagram arsitektur Data Lakehouse AdventureWorks. Letakkan screenshot/diagram alur dari PostgreSQL dan JSON menuju Bronze, Silver, Gold, DuckDB, lalu Power BI.]**

### 3.2 Struktur Folder Project

Struktur folder utama project adalah sebagai berikut:

```text
adventureworks-datalakehouse/
  config/
  docs/
  etl/
  lake/
    ingest/
      raw_json/
      source_excel/
      source_reviews/
    bronze/
    silver/
    gold/
  sql/
  templates/
  warehouse/
```

Folder `etl` berisi kode pipeline Python. Folder `config` berisi konfigurasi query PostgreSQL. Folder `lake` menjadi lokasi utama penyimpanan data lake. Folder `warehouse` menyimpan file DuckDB output. Folder `docs` berisi dokumentasi laporan, checklist capture, dan bahan presentasi.

Pembagian folder tersebut dibuat agar setiap komponen project memiliki tanggung jawab yang jelas. Query sumber data tidak dicampur dengan kode transformasi, data hasil pipeline tidak dicampur dengan dokumen, dan file warehouse ditempatkan terpisah dari file lake. Struktur ini membantu proses debugging karena ketika terjadi error, lokasi masalah dapat dipersempit berdasarkan tahap pipeline. Misalnya, jika file Bronze belum terbentuk, masalah kemungkinan berada pada proses extract. Jika file Bronze ada tetapi Gold tidak terbentuk, masalah kemungkinan berada pada proses transformasi.

**[PLACEHOLDER GAMBAR 2: Screenshot struktur folder project dan folder `lake` di VS Code/File Explorer.]**

### 3.3 Sumber Data

Sumber data yang digunakan pada project ini terdiri dari:

| Sumber Data | Format | Lokasi/Asal | Keterangan |
|---|---|---|---|
| Online Sales | PostgreSQL | Database AdventureWorks | Transaksi dengan `onlineorderflag = TRUE` |
| Offline Sales | PostgreSQL | Database AdventureWorks | Transaksi dengan `salespersonid IS NOT NULL` |
| Product Master | PostgreSQL | Database AdventureWorks | Data master produk |
| Customer Review | JSON | `lake/ingest/raw_json` | Review simulasi Twitter/X atau Marketplace |

Data online sales dan offline sales diambil dari tabel AdventureWorks melalui query pada `config/source_tables.yml`. Query online sales menghasilkan label `sales_channel = 'Online Retail'`, sedangkan query offline sales menghasilkan label `sales_channel = 'Store/Salesperson'`.

Pemisahan channel dilakukan sejak tahap extract agar analisis penjualan omnichannel dapat dilakukan dengan mudah pada tahap visualisasi. Dengan adanya kolom `sales_channel`, Power BI dapat langsung membandingkan kontribusi Online Retail dan Store/Salesperson tanpa harus membuat logika filter tambahan di dashboard. Sementara itu, data review disimpan terpisah karena memiliki karakter berbeda dari data transaksi. Review berisi teks, tanggal review, produk yang direview, dan sumber platform.

Field penting yang digunakan dari data penjualan adalah:

| Field | Fungsi |
|---|---|
| `sales_id` | Identitas unik baris transaksi |
| `order_date` | Dasar pembentukan `dim_time` dan analisis tren |
| `product_id` | Kunci relasi ke `dim_product` |
| `customer_id` | Kunci relasi ke `dim_customer` |
| `salesperson` | Dasar pembentukan `dim_salesperson` untuk offline sales |
| `sales_channel` | Pembeda kanal online dan offline |
| `order_qty` | Jumlah unit terjual |
| `line_total` | Nilai transaksi yang digunakan untuk revenue |

Field penting yang digunakan dari data review adalah:

| Field | Fungsi |
|---|---|
| `review_id` | Identitas unik review |
| `created_at` | Dasar pembentukan waktu review |
| `product_id` | Kunci relasi ke produk |
| `review_text` | Teks yang dianalisis sentimennya |
| `source_platform` | Sumber review, misalnya Twitter/X |

### 3.4 Proses Extract

Tahap extract dijalankan oleh modul pada folder `etl/extract`. Pipeline utama berada pada `etl/run_pipeline.py` dan menjalankan ekstraksi dalam satu batch.

Tahap extract terdiri dari:

1. Extract PostgreSQL OLTP ke Bronze.
2. Skip extract Excel/CSV offline sales jika `offline_sales` sudah tersedia di konfigurasi PostgreSQL.
3. Extract file review Twitter/X JSON ke Bronze.

Pada tahap PostgreSQL, pipeline membaca konfigurasi dari `config/source_tables.yml`. Konfigurasi tersebut berisi nama sumber, mode ekstraksi, kolom watermark, dan query SQL. Query `online_sales` mengambil transaksi yang berasal dari online retail, sedangkan query `offline_sales` mengambil transaksi yang memiliki salesperson. Query `product` mengambil data master produk untuk mendukung pembentukan dimensi produk.

Pada tahap review, pipeline membaca file JSON dari `lake/ingest/raw_json`. Pipeline dirancang menerima beberapa bentuk struktur JSON, misalnya list langsung atau response API yang memiliki key seperti `data`, `reviews`, `results`, atau `items`. Hal ini membuat pipeline lebih fleksibel jika format response API berbeda. Jika field teks review memiliki nama berbeda seperti `tweet`, `tweet_text`, atau `text`, pipeline tetap dapat menormalisasikannya menjadi `review_text` pada tahap Silver.

Pada project ini, offline sales utama berasal dari PostgreSQL. Karena itu, extractor Excel/CSV tidak dijalankan ketika konfigurasi `offline_sales` sudah tersedia. Fallback Excel/CSV tetap dipertahankan sebagai opsi jika dosen meminta sumber file terpisah untuk penjualan toko, tetapi bukan sumber utama pada implementasi akhir.

Perintah yang digunakan untuk menjalankan pipeline adalah:

```powershell
cd "D:\SI SEMESTER 4\DLH\AdventureWorks Data Lakehouse Project\adventureworks-datalakehouse"
.\.venv\Scripts\activate
python -m etl.run_pipeline
```

**[PLACEHOLDER GAMBAR 3: Screenshot terminal VS Code saat menjalankan `python -m etl.run_pipeline` sampai muncul pesan `=== Batch pipeline finished ===`.]**

### 3.5 Bronze Layer

Bronze layer menyimpan hasil ekstraksi awal. Output Bronze pada project ini berada pada:

```text
lake/bronze/
  online_sales/
  offline_sales/
  product/
  reviews/
```

Setiap data disimpan dalam partisi `batch_date=YYYY-MM-DD`. Layer ini berfungsi sebagai jejak awal data hasil ekstraksi sebelum dilakukan pembersihan.

Bronze layer tidak berfokus pada kualitas akhir data, melainkan pada keberhasilan menangkap data dari sumber. Oleh karena itu, data pada Bronze masih dapat memiliki nama kolom yang belum seragam, tipe data yang belum sepenuhnya sesuai, atau nilai kosong. Keberadaan Bronze penting karena jika hasil Silver atau Gold bermasalah, data mentah hasil ekstraksi masih tersedia untuk dibandingkan.

**[PLACEHOLDER GAMBAR 4: Screenshot isi folder `lake/bronze` yang menunjukkan folder `online_sales`, `offline_sales`, `product`, dan `reviews`.]**

### 3.6 Silver Layer

Silver layer dibuat oleh proses `transform_bronze_to_silver`. Transformasi yang dilakukan meliputi:

1. Mengubah nama kolom menjadi format `snake_case`.
2. Menghapus duplikasi data.
3. Membersihkan nilai string kosong seperti `""`, `"nan"`, dan `"None"`.
4. Mengubah kolom tanggal menjadi tipe datetime.
5. Menormalisasi kolom penjualan seperti `order_qty`, `unit_price`, dan `line_total`.
6. Menormalisasi kolom review seperti `review_id`, `review_text`, `created_at`, dan `source_platform`.

Output Silver berada pada:

```text
lake/silver/
  sales_online.parquet
  sales_offline.parquet
  product.parquet
  reviews.parquet
```

Silver layer menjadi tahap standardisasi. Pada tahap ini, data dari sumber yang berbeda dibuat lebih konsisten agar dapat digabungkan pada tahap Gold. Misalnya, nama kolom `orderqty`, `qty`, atau `quantity` dapat dinormalisasi menjadi `order_qty`. Nilai `line_total` juga dapat dihitung dari `order_qty * unit_price` jika belum tersedia. Untuk review, field seperti `tweet`, `tweet_text`, atau `text` dinormalisasi menjadi `review_text`.

Tahap Silver juga membantu mengurangi risiko error pada tahap Gold. Jika tipe tanggal tidak distandarkan, pembentukan `time_key` dapat gagal. Jika nama kolom produk atau transaksi tidak konsisten, pembuatan tabel fakta dan dimensi juga dapat terganggu. Karena itu, Silver layer berperan sebagai jembatan antara data mentah dan data analitik.

**[PLACEHOLDER GAMBAR 5: Screenshot folder `lake/silver` yang menunjukkan file parquet hasil transformasi.]**

### 3.7 Gold Layer

Gold layer dibuat oleh proses `transform_silver_to_gold`. Pada tahap ini, data Silver dimodelkan menjadi tabel fakta dan dimensi.

Output Gold pada project ini adalah:

| Tabel | Jenis | Keterangan |
|---|---|---|
| `fact_sales` | Fakta | Data transaksi penjualan online dan offline |
| `fact_review` | Fakta | Data review pelanggan dan hasil sentimen |
| `dim_time` | Dimensi | Data tanggal, tahun, kuartal, bulan, dan hari |
| `dim_product` | Dimensi | Data produk |
| `dim_customer` | Dimensi | Data customer |
| `dim_salesperson` | Dimensi | Data salesperson |
| `dim_review_source` | Dimensi | Data sumber review |

Folder output Gold berada pada:

```text
lake/gold/
```

Pada pembentukan Gold, data online dan offline digabung menjadi satu `fact_sales`. Penggabungan ini dilakukan karena keduanya sama-sama merepresentasikan transaksi penjualan, hanya berbeda channel. Kolom `sales_channel` digunakan untuk membedakan asal transaksi. Dengan desain ini, analisis total sales dapat dilakukan pada satu tabel fakta, sedangkan perbandingan online dan offline cukup menggunakan filter atau legend berdasarkan channel.

Data review dibentuk menjadi `fact_review`. Pada proses ini, teks review dianalisis menggunakan VADER untuk menghasilkan `sentiment_score` dan `sentiment_label`. Selain itu, review juga dihubungkan ke produk, waktu, dan sumber review. Relasi ke `dim_product` memungkinkan dashboard membandingkan produk berdasarkan performa penjualan dan sentimen pelanggan.

Dimensi waktu dibentuk dari gabungan tanggal transaksi dan tanggal review. Hal ini membuat `dim_time` dapat digunakan bersama oleh `fact_sales` dan `fact_review`. Desain ini disebut conformed dimension, yaitu dimensi yang dapat dipakai oleh lebih dari satu tabel fakta agar analisis lintas proses bisnis tetap konsisten.

**[PLACEHOLDER GAMBAR 6: Screenshot folder `lake/gold` berisi file `fact_sales.parquet`, `fact_review.parquet`, dan tabel dimensi.]**

### 3.8 Data Warehouse DuckDB

Setelah Gold layer terbentuk, pipeline menjalankan proses load ke DuckDB. File warehouse disimpan pada:

```text
warehouse/adventureworks_lakehouse.duckdb
```

Tabel Gold dimuat ke DuckDB dengan nama tabel sesuai nama file Parquet. Selain itu, loader juga membuat dua view ringkasan:

1. `vw_sales_summary`, berisi ringkasan penjualan berdasarkan channel, waktu, dan produk.
2. `vw_review_summary`, berisi ringkasan review berdasarkan waktu, produk, dan label sentimen.

DuckDB dipilih karena dapat digunakan sebagai analytical database lokal tanpa perlu server tambahan. File `adventureworks_lakehouse.duckdb` dapat dibuat langsung dari pipeline dan divalidasi melalui query SQL. Hal ini sesuai untuk kebutuhan final project karena proses pengujian dapat dilakukan di laptop lokal dan bukti hasilnya dapat ditampilkan melalui terminal.

View `vw_sales_summary` dan `vw_review_summary` dibuat untuk memudahkan eksplorasi data. Walaupun Power BI menggunakan tabel Gold, view summary tetap berguna sebagai bukti bahwa warehouse dapat menjalankan query agregasi dan menghasilkan informasi bisnis dari tabel fakta dan dimensi.

Validasi DuckDB dapat dilakukan dengan perintah Python berikut:

```python
import duckdb

con = duckdb.connect("warehouse/adventureworks_lakehouse.duckdb")
print(con.execute("SHOW TABLES").fetchdf())
```

**[PLACEHOLDER GAMBAR 7: Screenshot hasil `SHOW TABLES` DuckDB yang menampilkan tabel dimensi, tabel fakta, dan view summary.]**

### 3.9 Skema Relasi Power BI

Relasi model Power BI menggunakan pola star schema. Relasi utama yang digunakan adalah:

```text
fact_sales.product_id -> dim_product.product_id
fact_sales.customer_id -> dim_customer.customer_id
fact_sales.salesperson_key -> dim_salesperson.salesperson_key
fact_sales.time_key -> dim_time.time_key

fact_review.product_id -> dim_product.product_id
fact_review.review_source_key -> dim_review_source.review_source_key
fact_review.time_key -> dim_time.time_key
```

Tabel dimensi berada pada sisi `1`, sedangkan tabel fakta berada pada sisi `*`. Cross filter direction sebaiknya menggunakan `Single` agar model tetap stabil dan tidak membentuk relasi ambigu.

Relasi `fact_sales` ke `dim_product` digunakan untuk menganalisis penjualan berdasarkan nama produk. Relasi `fact_sales` ke `dim_customer` digunakan untuk melihat jumlah customer atau distribusi transaksi berdasarkan customer. Relasi `fact_sales` ke `dim_salesperson` digunakan untuk menganalisis performa salesperson pada channel offline. Relasi `fact_sales` ke `dim_time` digunakan untuk membuat tren penjualan berdasarkan tanggal, bulan, kuartal, atau tahun.

Pada datamart review, `fact_review` terhubung ke `dim_product` agar sentimen dapat dianalisis per produk. Relasi ke `dim_review_source` menunjukkan sumber review. Relasi ke `dim_time` memungkinkan review dianalisis berdasarkan waktu. Karena `dim_product` dan `dim_time` dipakai bersama oleh `fact_sales` dan `fact_review`, dashboard dapat membandingkan performa penjualan dan persepsi pelanggan dalam model yang sama.

**[PLACEHOLDER GAMBAR 8: Screenshot Model View Power BI yang menunjukkan relasi fact dan dimension.]**

### 3.10 Measure Power BI

Measure yang digunakan untuk dashboard adalah:

```DAX
Total Sales = SUM(fact_sales[line_total])
```

```DAX
Total Orders = DISTINCTCOUNT(fact_sales[sales_id])
```

```DAX
Total Customers = DISTINCTCOUNT(fact_sales[customer_id])
```

```DAX
Total Reviews = COUNTROWS(fact_review)
```

```DAX
Average Sentiment Score = AVERAGE(fact_review[sentiment_score])
```

Measure penjualan diletakkan pada tabel `fact_sales`, sedangkan measure review diletakkan pada tabel `fact_review`.

Measure `Total Sales` digunakan sebagai indikator revenue utama. Measure `Total Orders` digunakan untuk menghitung jumlah transaksi unik berdasarkan `sales_id`. Measure `Total Customers` digunakan untuk melihat jumlah customer unik yang muncul pada transaksi. Measure `Total Reviews` digunakan untuk menghitung jumlah review yang dianalisis. Measure `Average Sentiment Score` digunakan untuk melihat kecenderungan sentimen rata-rata pada review pelanggan.

Penggunaan measure membuat dashboard lebih mudah dikelola karena perhitungan utama tidak perlu diulang pada setiap visual. Selain itu, measure akan mengikuti filter dan slicer yang dipilih pengguna, misalnya filter tahun, produk, atau sales channel.

### 3.11 Rancangan Dashboard

Dashboard Power BI dibuat untuk menampilkan analisis utama berikut:

1. Total sales.
2. Total orders.
3. Total customers.
4. Total reviews.
5. Slicer tahun.
6. Monthly sales trend.
7. Sales by channel.
8. Top product by revenue.
9. Review sentiment distribution.
10. Review sentiment by product.

Layout dashboard yang disarankan:

```text
[Total Sales] [Total Orders] [Total Customers] [Total Reviews]

[Year Slicer] [Monthly Sales Trend                 ] [Sales by Channel]

[Top Products by Revenue] [Review Sentiment by Product] [Review Sentiment Distribution]
```

Dashboard final menggunakan satu slicer tahun agar pengguna dapat melihat perubahan metrik berdasarkan periode tertentu. Empat card KPI diletakkan pada bagian atas agar pembaca langsung melihat ringkasan performa utama. Visual tren bulanan digunakan untuk melihat pola penjualan dari bulan ke bulan. Donut chart sales channel digunakan untuk membandingkan kontribusi Online Retail dan Store/Salesperson. Bar chart produk digunakan untuk mengidentifikasi produk dengan kontribusi penjualan terbesar. Pada sisi review, donut chart digunakan untuk melihat distribusi sentimen secara keseluruhan, sedangkan stacked bar chart digunakan untuk melihat komposisi sentimen pada produk tertentu.

Visual salesperson tidak ditampilkan pada dashboard final agar halaman tidak terlalu padat. Analisis salesperson tetap dapat dikembangkan sebagai halaman tambahan apabila dibutuhkan, terutama untuk evaluasi performa channel offline.

**[PLACEHOLDER GAMBAR 9: Screenshot dashboard Power BI final yang menampilkan KPI, slicer tahun, tren penjualan, sales channel, top product, review by product, dan distribusi sentimen.]**

### 3.12 Alur Program Pipeline

Pipeline dijalankan dari file `etl/run_pipeline.py`. File ini berperan sebagai orchestrator sederhana yang memanggil setiap tahap secara berurutan. Urutan program adalah:

1. `ensure_directories()` membuat folder output yang dibutuhkan.
2. `extract_postgres_sources()` mengambil data dari PostgreSQL ke Bronze.
3. `extract_excel_sources()` hanya dijalankan jika offline sales tidak tersedia dari PostgreSQL.
4. `extract_review_sources()` mengambil file review JSON ke Bronze.
5. `transform_bronze_to_silver()` membersihkan dan menstandarkan data Bronze.
6. `transform_silver_to_gold()` membentuk tabel fakta dan dimensi.
7. `load_gold_to_duckdb()` memuat file Gold ke DuckDB.

Alur tersebut memastikan pengguna tidak perlu menjalankan file satu per satu. Semua proses cukup dijalankan melalui satu perintah utama sehingga lebih sesuai dengan prinsip pipeline batch.

### 3.13 Strategi Validasi

Validasi dilakukan pada beberapa titik agar hasil pipeline dapat dipercaya. Validasi pertama adalah memastikan pipeline selesai tanpa error pada terminal. Validasi kedua adalah memastikan folder Bronze, Silver, dan Gold berisi file output yang sesuai. Validasi ketiga adalah melakukan query DuckDB untuk mengecek daftar tabel dan jumlah baris. Validasi keempat adalah memastikan relasi Power BI terbentuk dengan benar pada Model View.

Validasi ini penting karena keberhasilan dashboard tidak cukup menjadi satu-satunya bukti. Dashboard bisa saja tampil meskipun relasi salah atau data tidak lengkap. Dengan adanya bukti terminal, folder output, query DuckDB, dan Model View, proses implementasi dapat dijelaskan secara lebih kuat pada laporan.

---

## BAB 4 Hasil dan Pembahasan

### 4.1 Hasil Eksekusi Pipeline

Pipeline berhasil dijalankan sebagai satu proses batch melalui `python -m etl.run_pipeline`. Tahapan pipeline terdiri dari extract PostgreSQL, extract review JSON, transform Bronze to Silver, transform Silver to Gold, dan load Gold ke DuckDB.

Output utama yang dihasilkan adalah:

1. Folder `lake/bronze` untuk raw ingestion output.
2. Folder `lake/silver` untuk cleaned and standardized data.
3. Folder `lake/gold` untuk tabel fakta dan dimensi.
4. File `warehouse/adventureworks_lakehouse.duckdb` sebagai data warehouse lokal.

Keberhasilan eksekusi pipeline menunjukkan bahwa seluruh komponen utama project sudah terhubung. Proses extract membuktikan bahwa pipeline dapat mengambil data dari sumber. Proses transform membuktikan bahwa data dapat dibersihkan dan dimodelkan. Proses load membuktikan bahwa output Gold dapat dimasukkan ke warehouse analitik. Dengan demikian, output project tidak hanya berupa file data, tetapi sebuah alur pemrosesan data yang dapat dijalankan ulang.

Pada saat melakukan screenshot, bagian terminal yang paling penting adalah urutan tahap `[1/6]` sampai `[6/6]` dan pesan akhir `=== Batch pipeline finished ===`. Bagian tersebut menjadi bukti bahwa pipeline dijalankan sebagai satu batch, bukan dengan menjalankan file secara manual satu per satu.

**[PLACEHOLDER GAMBAR 10: Screenshot output terminal pipeline yang menunjukkan semua tahap berhasil.]**

### 4.2 Hasil Gold Layer

Berdasarkan hasil validasi DuckDB, jumlah baris pada tabel Gold adalah sebagai berikut:

| Tabel | Jumlah Baris |
|---|---:|
| `fact_sales` | 121.317 |
| `fact_review` | 160 |
| `dim_customer` | 19.119 |
| `dim_product` | 504 |
| `dim_salesperson` | 17 |
| `dim_review_source` | 1 |
| `dim_time` | 1.124 |

Jumlah baris tersebut menunjukkan bahwa pipeline berhasil menggabungkan data penjualan online dan offline ke dalam `fact_sales`, serta berhasil membentuk datamart review pada `fact_review`.

Tabel `fact_sales` memiliki jumlah baris paling besar karena setiap baris merepresentasikan detail transaksi penjualan. Tabel `fact_review` memiliki jumlah baris lebih kecil karena data review pada project ini menggunakan data simulasi. Tabel dimensi memiliki jumlah baris sesuai jumlah entitas unik. Misalnya, `dim_product` berisi 504 produk, sedangkan `dim_salesperson` berisi 17 salesperson yang muncul pada transaksi offline.

Keberadaan `dim_time` dengan 1.124 baris menunjukkan bahwa tanggal dari transaksi dan review berhasil dikonversi menjadi dimensi waktu. Dimensi ini penting untuk analisis tren, karena Power BI dapat menggunakan kolom seperti `year`, `month`, `month_name`, dan `date`.

**[PLACEHOLDER GAMBAR 11: Screenshot validasi jumlah baris tabel Gold atau hasil query DuckDB.]**

### 4.3 Analisis KPI Dashboard Final

Berdasarkan dashboard final Power BI, ringkasan performa bisnis pada konteks filter yang aktif adalah sebagai berikut:

| KPI | Nilai pada Dashboard |
|---|---:|
| Total Sales | 20,01M |
| Total Orders | 37K |
| Total Customers | 10K |
| Total Reviews | 160 |

KPI tersebut menunjukkan bahwa dashboard mampu menyajikan informasi utama dari dua sisi data, yaitu transaksi penjualan dan review pelanggan. `Total Sales`, `Total Orders`, dan `Total Customers` berasal dari `fact_sales`, sedangkan `Total Reviews` berasal dari `fact_review`. Dengan demikian, satu halaman dashboard sudah dapat memberikan gambaran awal mengenai performa revenue, volume transaksi, jangkauan customer, dan jumlah opini pelanggan yang dianalisis.

Nilai KPI pada dashboard bersifat dinamis karena mengikuti slicer tahun dan filter lain yang aktif di Power BI. Hal ini penting untuk dijelaskan pada laporan karena angka pada dashboard dapat berbeda dari hasil validasi seluruh tabel Gold apabila pengguna memilih periode tertentu. Dalam konteks bisnis, slicer tahun membantu manajemen membandingkan performa antar periode tanpa perlu membuat dashboard terpisah.

### 4.4 Analisis Tren Penjualan Bulanan

Visual line chart `Total Sales by month` menunjukkan pola perubahan penjualan dari bulan ke bulan. Pada dashboard final, penjualan terlihat meningkat sampai sekitar bulan ke-4, kemudian mengalami penurunan pada bulan ke-5 dan bulan ke-6. Puncak penjualan berada di sekitar bulan ke-4 dengan nilai mendekati 5M.

Dari sisi bisnis, tren ini dapat digunakan untuk melihat periode dengan performa penjualan paling kuat. Kenaikan pada awal periode menunjukkan adanya momentum penjualan yang baik, sedangkan penurunan setelah bulan ke-4 perlu ditelusuri lebih lanjut. Penurunan tersebut dapat disebabkan oleh faktor musiman, perubahan permintaan, ketersediaan stok, atau data pada bulan terakhir yang belum lengkap.

Karena itu, line chart tidak hanya menunjukkan angka penjualan, tetapi juga membantu manajemen menentukan bulan mana yang perlu dianalisis lebih detail. Jika bulan ke-4 merupakan periode terbaik, strategi promosi, stok, atau channel penjualan pada periode tersebut dapat dijadikan referensi untuk periode berikutnya.

**[PLACEHOLDER GAMBAR 12: Screenshot visual Power BI `Total Sales by month`.]**

### 4.5 Analisis Penjualan Berdasarkan Channel

Pada dashboard final, kontribusi penjualan berdasarkan `sales_channel` adalah sebagai berikut:

| Sales Channel | Total Sales | Proporsi |
|---|---:|---:|
| Store/Salesperson | 11,69M | 58,4% |
| Online Retail | 8,32M | 41,6% |

Berdasarkan visual donut chart, channel Store/Salesperson menyumbang sekitar 58,4% dari total sales, sedangkan Online Retail menyumbang sekitar 41,6%. Hal ini menunjukkan bahwa penjualan melalui store atau salesperson masih menjadi kontributor revenue terbesar pada konteks dashboard final.

Temuan ini memberikan insight bahwa channel offline tetap memiliki peran penting dalam menghasilkan pendapatan. Namun, kontribusi Online Retail yang mencapai lebih dari 40% juga menunjukkan bahwa kanal digital tidak dapat diabaikan. Strategi bisnis yang lebih tepat adalah mempertahankan kekuatan channel Store/Salesperson sambil tetap mengembangkan Online Retail agar kontribusi penjualan lebih seimbang.

Donut chart cocok digunakan pada dashboard ini karena jumlah channel hanya dua kategori. Visual tersebut memudahkan pembaca melihat proporsi kontribusi secara cepat tanpa membutuhkan tabel tambahan.

**[PLACEHOLDER GAMBAR 13: Screenshot visual Power BI `Total Sales by sales_channel`.]**

### 4.6 Analisis Produk dengan Revenue Tertinggi

Visual `Total Sales by product_name` digunakan untuk melihat produk dengan kontribusi revenue terbesar. Pada dashboard final, produk seri Mountain-200 terlihat mendominasi daftar produk teratas. Hal ini menunjukkan bahwa kelompok produk sepeda gunung menjadi salah satu lini produk yang paling kuat dari sisi penjualan.

Informasi top product penting bagi bisnis karena dapat digunakan sebagai dasar pengambilan keputusan stok, promosi, dan prioritas produksi. Produk dengan revenue tinggi perlu dijaga ketersediaannya agar tidak terjadi kehilangan potensi penjualan. Selain itu, produk-produk teratas dapat menjadi fokus kampanye pemasaran karena sudah terbukti memiliki kontribusi besar terhadap pendapatan.

Dominasi seri Mountain-200 juga dapat dibandingkan dengan visual review by product. Jika produk dengan penjualan tinggi memiliki sentimen positif, maka produk tersebut dapat dipertahankan sebagai produk unggulan. Sebaliknya, jika produk dengan revenue tinggi memiliki review negatif, perusahaan perlu melakukan evaluasi kualitas karena dampaknya terhadap pendapatan akan lebih besar.

Visual yang sesuai adalah clustered bar chart dengan filter Top N. Filter Top 10 membantu dashboard tetap terbaca karena jumlah produk cukup banyak. Tanpa filter, visual akan terlalu padat dan sulit dianalisis.

**[PLACEHOLDER GAMBAR 14: Screenshot visual Power BI `Total Sales by product_name`.]**

### 4.7 Analisis Sentimen Review Pelanggan

Hasil klasifikasi sentimen pada `fact_review` dan dashboard Power BI adalah:

| Sentiment Label | Jumlah Review | Rata-rata Skor |
|---|---:|---:|
| Positive | 119 | 0,6642 |
| Neutral | 23 | 0,0000 |
| Negative | 18 | -0,4717 |

Mayoritas review berada pada kategori positif. Pada dashboard final, review positif berjumlah 119 atau sekitar 74,38% dari total review. Review netral berjumlah 23 atau sekitar 14,38%, sedangkan review negatif berjumlah 18 atau sekitar 11,25%. Hal ini menunjukkan bahwa data review simulasi yang digunakan cenderung memberikan persepsi baik terhadap produk.

Meskipun proporsi review positif dominan, review negatif tetap penting diperhatikan. Review negatif dapat menjadi indikator awal adanya masalah pada kualitas produk, pengalaman pelanggan, harga, atau ekspektasi yang tidak terpenuhi. Dalam konteks bisnis, analisis sentimen dapat digunakan sebagai early warning agar tim produk atau customer service dapat memeriksa produk yang mendapat keluhan.

Perlu dicatat bahwa data review pada project ini hanya berjumlah 160 dan berasal dari data simulasi. Oleh karena itu, hasil sentimen tidak dapat dianggap sebagai kondisi pasar aktual, tetapi tetap dapat menunjukkan bagaimana pipeline dan dashboard dapat digunakan untuk mengubah teks review menjadi insight bisnis.

**[PLACEHOLDER GAMBAR 15: Screenshot visual Power BI `Review Sentiment Distribution`.]**

### 4.8 Analisis Review Berdasarkan Produk

Visual `Total Reviews by product_name and sentiment_label` digunakan untuk melihat distribusi sentimen pada masing-masing produk. Berbeda dengan donut chart yang menampilkan sentimen secara keseluruhan, stacked bar chart ini membantu melihat produk mana yang memiliki kombinasi review positif, netral, dan negatif.

Pada dashboard final, beberapa produk memiliki review positif yang lebih dominan, sedangkan sebagian produk masih memiliki review negatif atau netral. Insight ini penting karena perusahaan tidak cukup hanya mengetahui bahwa mayoritas review bersifat positif. Manajemen juga perlu mengetahui produk mana yang perlu dipertahankan dan produk mana yang perlu dievaluasi.

Dari sisi bisnis, visual ini dapat digunakan untuk menentukan prioritas tindak lanjut. Produk dengan review positif dapat dijadikan contoh produk yang diterima baik oleh pelanggan. Produk dengan review negatif perlu dianalisis lebih lanjut, misalnya dengan membaca isi review, mengecek kualitas produk, atau membandingkan dengan performa penjualannya.

**[PLACEHOLDER GAMBAR 16: Screenshot visual Power BI `Total Reviews by product_name and sentiment_label`.]**

### 4.9 Pembahasan Dashboard Power BI

Dashboard Power BI berfungsi sebagai lapisan presentasi dari Data Lakehouse. Visualisasi KPI memberikan ringkasan cepat mengenai total sales, total order, jumlah customer, dan total review. Line chart monthly sales trend membantu melihat perubahan penjualan dari waktu ke waktu. Donut chart sales channel memperlihatkan perbandingan kontribusi penjualan online dan offline. Bar chart top product membantu mengidentifikasi produk dengan kontribusi revenue terbesar.

Pada sisi review, visual sentiment distribution menunjukkan proporsi sentimen positif, netral, dan negatif. Visual review by product digunakan untuk melihat produk mana yang memiliki banyak review dan bagaimana komposisi sentimennya. Dengan menghubungkan `fact_sales` dan `fact_review` melalui `dim_product`, dashboard dapat digunakan untuk membandingkan performa penjualan dan persepsi pelanggan dalam satu model analitik.

Slicer tahun membuat dashboard menjadi interaktif. Pengguna dapat memilih periode tertentu untuk melihat perubahan metrik tanpa membuat visual baru. Jika slicer tahun diubah, KPI dan visual penjualan akan mengikuti konteks filter tersebut. Untuk data review, perlu diperhatikan bahwa review pada dataset final berada pada tahun 2025, sehingga analisis review lebih tepat difokuskan pada distribusi sentimen dan produk, bukan perbandingan antar tahun.

Secara keseluruhan, dashboard final sudah menjawab kebutuhan utama project, yaitu menampilkan performa penjualan omnichannel dan sentimen review pelanggan dalam satu halaman. Dashboard tidak hanya menampilkan angka, tetapi juga memberi arah analisis bisnis: channel mana yang paling berkontribusi, produk mana yang paling kuat, kapan penjualan meningkat atau menurun, dan bagaimana persepsi pelanggan terhadap produk.

**[PLACEHOLDER GAMBAR 17: Screenshot dashboard Power BI final setelah semua visual selesai dan diformat.]**

### 4.10 Hubungan Penjualan dan Review

Nilai tambah utama dari project ini adalah adanya dua sudut pandang analisis dalam satu model, yaitu transaksi penjualan dan review pelanggan. `fact_sales` memberikan informasi performa bisnis secara kuantitatif, sedangkan `fact_review` memberikan informasi persepsi pelanggan terhadap produk. Keduanya dihubungkan melalui `dim_product` dan `dim_time`.

Dengan model tersebut, pertanyaan analitik yang dapat dijawab antara lain:

1. Produk mana yang menghasilkan revenue tertinggi?
2. Apakah produk dengan revenue tinggi juga memiliki sentimen positif?
3. Produk mana yang memiliki review negatif dan perlu dievaluasi?
4. Bagaimana perubahan penjualan dari waktu ke waktu?
5. Channel mana yang memberikan kontribusi revenue terbesar?
6. Produk mana yang perlu diprioritaskan untuk evaluasi berdasarkan kombinasi revenue dan sentimen?

Pertanyaan-pertanyaan tersebut menunjukkan bahwa Data Lakehouse tidak hanya menyimpan data, tetapi juga membantu pengambilan keputusan berbasis data. Manajemen dapat melihat performa penjualan dari sisi transaksi sekaligus memahami persepsi pelanggan dari sisi review.

### 4.11 Penjelasan Bukti Screenshot

Screenshot yang dimasukkan ke laporan sebaiknya tidak hanya ditempel, tetapi juga diberi penjelasan singkat. Setiap gambar dapat dijelaskan dengan pola berikut:

1. **Nama output:** Menjelaskan gambar apa yang ditampilkan.
2. **Tujuan output:** Menjelaskan mengapa gambar tersebut penting.
3. **Isi output:** Menjelaskan elemen penting pada gambar.
4. **Kesimpulan:** Menjelaskan makna dari gambar tersebut.

Contoh penjelasan untuk screenshot pipeline:

```text
Gambar ini menunjukkan proses eksekusi batch pipeline melalui terminal VS Code.
Pipeline berjalan dari tahap extract PostgreSQL, extract review JSON, transform Bronze
to Silver, transform Silver to Gold, hingga load Gold ke DuckDB. Pesan akhir
Batch pipeline finished menunjukkan bahwa seluruh tahap berhasil dijalankan.
```

Contoh penjelasan untuk screenshot Model View Power BI:

```text
Gambar ini menunjukkan model relasi Power BI yang menggunakan star schema.
Tabel fact_sales dan fact_review berada sebagai tabel fakta, sedangkan dim_time,
dim_product, dim_customer, dim_salesperson, dan dim_review_source berperan sebagai
tabel dimensi. Relasi many-to-one digunakan agar agregasi dashboard berjalan stabil.
```

### 4.12 Keterbatasan Implementasi

Project ini memiliki beberapa keterbatasan:

1. Data review masih berupa data simulasi, sehingga belum merepresentasikan kondisi pasar aktual.
2. Pipeline dijalankan dalam mode full load, walaupun konfigurasi watermark sudah tersedia untuk pengembangan incremental load.
3. Dashboard Power BI dibuat dari file Parquet Gold, sehingga refresh bergantung pada hasil pipeline batch terakhir.
4. Nama salesperson sebagian menggunakan fallback ID karena data nama lengkap tidak selalu tersedia pada database lokal.

---

## BAB 5 Kesimpulan dan Saran

### 5.1 Kesimpulan

Berdasarkan implementasi yang telah dilakukan, dapat disimpulkan bahwa:

1. Project berhasil membangun Data Lakehouse AdventureWorks dengan struktur layer `ingest`, `bronze`, `silver`, dan `gold`.
2. Data penjualan online dan offline berhasil diintegrasikan dari PostgreSQL AdventureWorks ke dalam `fact_sales`.
3. Data review JSON berhasil diolah menjadi `fact_review` dengan tambahan `sentiment_score` dan `sentiment_label`.
4. Gold layer berhasil membentuk star schema yang terdiri dari dua tabel fakta dan lima tabel dimensi.
5. Data Gold berhasil dimuat ke DuckDB sebagai warehouse lokal dan dapat divalidasi melalui query.
6. Output Gold dapat digunakan sebagai sumber dashboard Power BI untuk menganalisis KPI penjualan, sales channel, produk, tren waktu, dan sentimen review.

### 5.2 Saran

Pengembangan selanjutnya dapat dilakukan dengan:

1. Menghubungkan pipeline ke REST API review yang benar-benar aktif agar data review tidak lagi berupa simulasi.
2. Mengaktifkan incremental load berbasis watermark untuk mengurangi beban ekstraksi data dari PostgreSQL.
3. Menambahkan validasi kualitas data, seperti pengecekan null, duplikasi primary key, dan outlier nilai transaksi.
4. Menambahkan halaman dashboard khusus yang membandingkan revenue dan sentimen per produk.
5. Menambahkan orchestration scheduler agar pipeline dapat berjalan otomatis secara periodik.

---

## Daftar Pustaka

Begoli, E., Bhattacharya, T., & Kusnezov, D. (2021). *The Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics*. CIDR. https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf

Databricks. (n.d.). *What is Medallion Architecture?* https://www.databricks.com/glossary/medallion-architecture

Apache Parquet. (n.d.). *Apache Parquet Documentation*. https://parquet.apache.org/docs/

DuckDB. (n.d.). *DuckDB Documentation*. https://duckdb.org/docs/

Hutto, C. J., & Gilbert, E. (2014). *VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text*. Proceedings of the International AAAI Conference on Web and Social Media. https://ojs.aaai.org/index.php/ICWSM/article/view/14550

Microsoft. (n.d.). *Power BI Documentation*. https://learn.microsoft.com/power-bi/

---

## Lampiran: Checklist Screenshot

Gunakan checklist berikut agar bukti implementasi pada laporan lengkap:

| No | Screenshot | Status |
|---:|---|---|
| 1 | Struktur folder project dan folder `lake` | [ ] |
| 2 | Isi folder `lake/ingest/raw_json` | [ ] |
| 3 | Terminal saat menjalankan `python -m etl.run_pipeline` | [ ] |
| 4 | Isi folder `lake/bronze` | [ ] |
| 5 | Isi folder `lake/silver` | [ ] |
| 6 | Isi folder `lake/gold` | [ ] |
| 7 | Validasi DuckDB `SHOW TABLES` | [ ] |
| 8 | Validasi jumlah baris tabel Gold | [ ] |
| 9 | Model View Power BI | [ ] |
| 10 | Dashboard Power BI final | [ ] |
