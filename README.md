# HarvestIQ – Week 2: Load and Validate Files

## Task objective

Create a repeatable validation process for the 12 monthly transaction files. The process:
- Defines at least one written validation check for every column.
- Runs every column check on every monthly file.
- Prints a PASS, WARN, or FAIL result for each column on each load.
- Creates a separate register of duplicate, repeated-ID, and test/dummy rows, with a reason for every listed row.
- Reads the original data without modifying it.

## Package contents

```text
HarvestIQ_Week2_Validation/
├── README.md
├── requirements.txt
├── validation_rules.csv
├── validation_pipeline.py
├── input_data/
│   └── BTT_turmeric_book_Dec25_Nov26.zip
└── outputs/
    ├── validation_results.csv
    └── duplicate_and_test_rows.csv
```

## Run the pipeline

Use Python 3.9 or later.

1. Install the dependencies:

```bash
pip install -r requirements.txt
```

2. From this folder, run:

```bash
python validation_pipeline.py --zip input_data/BTT_turmeric_book_Dec25_Nov26.zip
```

3. The script prints a result for every column in every monthly file and writes two CSV files into `outputs/`.

To choose another output folder:

```bash
python validation_pipeline.py --zip input_data/BTT_turmeric_book_Dec25_Nov26.zip --output outputs
```

## Validation status meanings

- **PASS** – the column passed the programmed check.
- **WARN** – the check found a value or condition that needs review or client clarification. A warning does not automatically mean the row is wrong.
- **FAIL** – a required field or a controlled/numeric field failed its defined check.

Optional fields are not automatically rejected when blank. Their missing values are reported as warnings because the business meaning must be confirmed. Date values outside the month named in a source filename and payment dates earlier than transaction dates are also warnings, not automatic corrections.

## Initial run results

The supplied archive contains 12 CSV files and 2,476 transaction rows. Each file has the same 18 expected columns.

- **216 column checks** were executed (18 columns × 12 monthly files).
- **96 PASS** results.
- **120 WARN** results.
- **0 FAIL** results under the checks currently defined.
- **51 excess exact-duplicate rows** were found (101 rows are members of exact-duplicate groups).
- **71 transaction numbers** occur more than once, affecting 145 rows.
- **16 rows** contain a test/dummy marker.
- **172 transaction dates** fall outside the month indicated by their source filename.
- **167 payment dates** appear earlier than their transaction dates.

Duplicate and test categories overlap. Therefore, the duplicate/test register contains 145 distinct source rows, not the sum of all category counts. Each row includes its source filename, source row number, and reason(s) for review.

## Important handling notes

1. **Do not delete or overwrite raw records.** The pipeline only reads the ZIP and writes separate output files.
2. **Do not automatically remove duplicate transaction numbers.** A repeated transaction number may be an exact duplicate, a split transaction, or a conflicting record. Confirm the intended treatment with the client.
3. **Do not automatically exclude test rows from the source data.** They are listed separately with a reason so the team/client can confirm exclusion.
4. **Do not treat every warning as an error.** Blank mobile numbers, market values, remarks, crop years, and curcumin values may have different business meanings.
5. **Confirm date allocation.** Some transaction dates do not fall in the month named by their file. The pipeline reports this for review rather than changing the dates or moving records.
6. **Confirm date/payment logic.** Payment dates earlier than transaction dates are flagged for review; the script does not change them.
7. The allowed raw category values in `validation_pipeline.py` and the written checks in `validation_rules.csv` are based on the supplied files and project brief. Any newly encountered category should be reviewed and the rule updated with approval.

## Files to inspect

- `validation_rules.csv` – one written validation rule for each of the 18 columns.
- `outputs/validation_results.csv` – one result per column per monthly load.
- `outputs/duplicate_and_test_rows.csv` – row-level review register with source location and reason.
- `validation_pipeline.py` – repeatable validation script.

