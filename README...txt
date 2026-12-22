HARVESTIQ DUCKDB MODEL

Files:
- harvestiq_duckdb_model.sql: documented DuckDB DDL/views and single-point measure definitions.
- harvestiq_clean_transactions.csv: standardized transaction staging file (2,476 rows; one row per source transaction).
- HarvestIQ_clean_tables_preview.xlsx: readable preview with clean transactions, monthly summary, transaction-type summary and metric dictionary.

Run:
1. Place all three files in the same folder.
2. Open DuckDB from that folder.
3. Run: .read harvestiq_duckdb_model.sql

Measure definitions:
- Payment delay (days) = PAY_DATE - TXN_DATE, for SALE rows with both dates present. Negative delays are retained for review.
- Price gap per Qtl = transaction RATE - latest available Agmarknet modal price on or before transaction date for the same canonical variety. It remains NULL until Agmarknet observations are loaded into erode_price_benchmark.

Data treatment:
- PUR, PURCHASE, KHARID -> PURCHASE.
- SALE, DESP -> SALE.
- Remarks identifying mixed finger/bulb -> canonical variety BULB.
- Existing standardized QTY remains in Qtl; source quantity and unit fields are retained.
- Original transaction references and pseudonymous PARTY_CODE are retained.

Important limitations:
- DuckDB was not available in the execution environment, so the SQL file is prepared but has not been executed here. The preview workbook and metrics were generated from the same source workbook using equivalent pandas transformations.
- No Agmarknet price-history file was included in the supplied spreadsheet. Price gaps therefore cannot yet be populated; load approved daily modal-price observations into erode_price_benchmark.
- This is a clean transaction layer, not a completed FIFO lot-allocation model. Do not interpret it as a verified current godown stock balance.
