-- HarvestIQ: documented DuckDB model
-- Input: harvestiq_clean_transactions.csv generated from the 12 standardized monthly sheets.
-- Run from the folder containing this CSV, or replace the path below.
-- Grain: one row per source transaction. Source identifiers are retained for audit.

CREATE OR REPLACE TABLE clean_transactions AS
SELECT * FROM read_csv_auto('harvestiq_clean_transactions.csv', header = true, all_varchar = false);

-- One row per external market observation. Load approved Agmarknet observations here.
-- Required columns: price_date DATE, variety_clean VARCHAR ('FINGER'/'BULB'), modal_price_per_qtl DOUBLE.
CREATE TABLE IF NOT EXISTS erode_price_benchmark (
  price_date DATE,
  variety_clean VARCHAR,
  modal_price_per_qtl DOUBLE,
  source VARCHAR DEFAULT 'Agmarknet'
);

-- Canonical transaction view. Quantity is already standardized to Qtl in the source workbook.
CREATE OR REPLACE VIEW v_transactions AS
SELECT
  *,
  TRY_CAST(TXN_DATE_CLEAN AS DATE) AS txn_date,
  TRY_CAST(PAY_DATE_CLEAN AS DATE) AS pay_date,
  TRY_CAST(QTY AS DOUBLE) AS quantity_qtl,
  TRY_CAST(RATE AS DOUBLE) AS transaction_rate_per_qtl,
  TRY_CAST(AMOUNT AS DOUBLE) AS transaction_amount
FROM clean_transactions;

-- Measure definition 1: payment delay = payment date minus transaction date.
-- Defined once here; only sale rows with both dates are measured. Negative values are retained for review.
CREATE OR REPLACE VIEW v_sales_payment_delay AS
SELECT *, date_diff('day', txn_date, pay_date) AS payment_delay_days
FROM v_transactions
WHERE TXN_TYPE_CLEAN = 'SALE' AND txn_date IS NOT NULL AND pay_date IS NOT NULL;

-- Measure definition 2: price gap per Qtl = transaction rate minus latest available
-- Agmarknet modal price on or before transaction date for the same canonical variety.
-- NULL means no eligible benchmark exists; do not substitute an invented price.
CREATE OR REPLACE VIEW v_price_gap AS
SELECT t.*, p.price_date AS benchmark_date, p.modal_price_per_qtl,
       CASE WHEN p.modal_price_per_qtl IS NOT NULL
            THEN t.transaction_rate_per_qtl - p.modal_price_per_qtl
            ELSE NULL END AS price_gap_per_qtl
FROM v_transactions t
LEFT JOIN LATERAL (
  SELECT price_date, modal_price_per_qtl
  FROM erode_price_benchmark b
  WHERE b.variety_clean = t.VARIETY_CLEAN
    AND b.price_date <= t.txn_date
  ORDER BY b.price_date DESC
  LIMIT 1
) p ON TRUE;

-- Clean monthly reporting table.
CREATE OR REPLACE VIEW monthly_summary AS
SELECT REPORT_MONTH, TXN_TYPE_CLEAN, COUNT(*) AS transaction_count,
       SUM(quantity_qtl) AS quantity_qtl, SUM(transaction_amount) AS amount_total
FROM v_transactions
GROUP BY REPORT_MONTH, TXN_TYPE_CLEAN
ORDER BY REPORT_MONTH, TXN_TYPE_CLEAN;

-- Payment-delay summary uses the single definition in v_sales_payment_delay.
CREATE OR REPLACE VIEW payment_delay_summary AS
SELECT COUNT(*) AS sales_with_payment_dates,
       AVG(payment_delay_days) AS average_delay_days,
       MEDIAN(payment_delay_days) AS median_delay_days,
       MIN(payment_delay_days) AS minimum_delay_days,
       MAX(payment_delay_days) AS maximum_delay_days,
       COUNT(*) FILTER (WHERE payment_delay_days < 0) AS negative_delay_rows
FROM v_sales_payment_delay;

-- Price-gap summary uses the single definition in v_price_gap.
CREATE OR REPLACE VIEW price_gap_summary AS
SELECT VARIETY_CLEAN, COUNT(*) AS transaction_rows,
       COUNT(price_gap_per_qtl) AS rows_with_benchmark,
       AVG(price_gap_per_qtl) AS average_price_gap_per_qtl
FROM v_price_gap
GROUP BY VARIETY_CLEAN;
