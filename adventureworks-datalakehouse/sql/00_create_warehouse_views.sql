-- Optional DuckDB SQL reference.
-- The Python loader creates these views automatically after loading Gold parquet files.

CREATE OR REPLACE VIEW vw_sales_summary AS
SELECT
    fs.sales_channel,
    dt.year,
    dt.month,
    dp.product_name,
    SUM(fs.order_qty) AS total_qty,
    SUM(fs.line_total) AS total_sales
FROM fact_sales fs
LEFT JOIN dim_time dt ON fs.time_key = dt.time_key
LEFT JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY 1, 2, 3, 4;

CREATE OR REPLACE VIEW vw_review_summary AS
SELECT
    dt.year,
    dt.month,
    dp.product_name,
    fr.sentiment_label,
    COUNT(*) AS review_count,
    AVG(fr.sentiment_score) AS avg_sentiment_score
FROM fact_review fr
LEFT JOIN dim_time dt ON fr.time_key = dt.time_key
LEFT JOIN dim_product dp ON fr.product_id = dp.product_id
GROUP BY 1, 2, 3, 4;
