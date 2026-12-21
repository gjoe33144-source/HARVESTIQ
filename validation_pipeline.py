#!/usr/bin/env python3
"""
HarvestIQ Week 2 validation pipeline.
Usage:
    python validation_pipeline.py --zip input_data/BTT_turmeric_book_Dec25_Nov26.zip

Requires pandas. Raw source files are read only; no cleaning or overwriting occurs.
"""
import argparse
import zipfile
import re
from pathlib import Path
from dateutil import parser
import pandas as pd

EXPECTED_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME", "MOBILE",
    "VILLAGE", "VARIETY", "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "CROP_YEAR", "CURCUMIN"
]
ALLOWED = {
    "TYPE": {"PUR", "Purchase", "Kharid", "Desp", "SALE", "Sale"},
    "VARIETY": {"Viral", "Fngr", "FINGER", "Finger", "Root", "Bulb", "BULB", "Gatta", "Kizhangu"},
    "GRADE": {"Polished", "P", "Pol", "Raw", "UP", "Unpol", "Unpolished"},
    "UNIT": {"Bags", "Qtl", "Kg"},
    "CROP_YEAR": {"New", "Old", "2026", "25-26", "2025-26"},
}
OPTIONAL = {"PARTY_CODE", "MOBILE", "VILLAGE", "MARKET", "PAY_DATE", "REMARKS", "CROP_YEAR", "CURCUMIN"}

def parse_date(value):
    value = str(value).strip()
    if not value:
        return None
    try:
        return parser.parse(value, dayfirst=True, fuzzy=False).date()
    except (ValueError, TypeError, OverflowError):
        return None

def check_column(df, col, source_name):
    s = df[col].astype(str).str.strip()
    blank = s.eq("")
    issues = []
    status = "PASS"

    if col in {"TXN_NO", "TXN_DATE", "TYPE", "PARTY_NAME", "VARIETY", "GRADE",
               "QTY", "UNIT", "RATE", "AMOUNT"}:
        n = int(blank.sum())
        if n:
            issues.append(f"{n} blank value(s)")
            status = "FAIL"
    elif col in OPTIONAL:
        n = int(blank.sum())
        if n:
            issues.append(f"{n} blank value(s) (allowed/needs business interpretation)")
            status = "WARN"

    if col in ALLOWED:
        invalid = (~blank) & (~s.isin(ALLOWED[col]))
        n = int(invalid.sum())
        if n:
            issues.append(f"{n} value(s) outside documented raw-value list")
            status = "FAIL" if col in {"TYPE", "VARIETY", "GRADE", "UNIT"} else "WARN"

    if col in {"QTY", "RATE", "AMOUNT"}:
        nums = pd.to_numeric(s, errors="coerce")
        invalid = (~blank) & (nums.isna() | (nums <= 0))
        n = int(invalid.sum())
        if n:
            issues.append(f"{n} non-numeric or non-positive value(s)")
            status = "FAIL"

    if col in {"TXN_DATE", "PAY_DATE"}:
        parsed = s.map(parse_date)
        invalid = (~blank) & parsed.isna()
        n = int(invalid.sum())
        if n:
            issues.append(f"{n} unparseable date(s)")
            status = "FAIL" if col == "TXN_DATE" else "WARN"
        if col == "TXN_DATE":
            match = re.search(r"(\d{4})_(\d{2})", source_name)
            if match:
                year, month = map(int, match.groups())
                outside = parsed.map(lambda d: d is not None and (d.year != year or d.month != month))
                n = int(outside.sum())
                if n:
                    issues.append(f"{n} date(s) outside the source file month (confirm expected allocation)")
                    if status == "PASS": status = "WARN"
        if col == "PAY_DATE" and "TXN_DATE" in df:
            tx = df["TXN_DATE"].map(parse_date)
            before = pd.Series([
                p is not None and t is not None and p < t
                for p, t in zip(parsed, tx)
            ])
            n = int(before.sum())
            if n:
                issues.append(f"{n} payment date(s) earlier than transaction date (review)")
                if status == "PASS": status = "WARN"

    if col == "MOBILE":
        populated = s[~blank]
        digits = populated.str.replace(r"\D", "", regex=True)
        invalid = digits.str.len().ne(10)
        n = int(invalid.sum())
        if n:
            issues.append(f"{n} populated value(s) not 10 digits after punctuation removal")
            if status == "PASS": status = "WARN"

    if col == "TXN_NO":
        repeated = s.duplicated(keep=False) & (~blank)
        n = int(repeated.sum())
        if n:
            issues.append(f"{n} row(s) have a repeated transaction number; inspect duplicate/test register")
            if status == "PASS": status = "WARN"

    if col == "CURCUMIN":
        numeric_like = s.str.replace("%", "", regex=False).str.fullmatch(r"\d+(\.\d+)?")
        descriptive = s.str.lower().isin({"high", "low", "medium"})
        unusual = (~blank) & (~numeric_like) & (~descriptive)
        n = int(unusual.sum())
        if n:
            issues.append(f"{n} non-numeric/non-standard descriptive value(s) for review")
            if status == "PASS": status = "WARN"

    if not issues:
        issues.append("No issue detected by this rule")
    return {
        "source_file": source_name, "column": col, "status": status,
        "rows_checked": len(df), "issues": "; ".join(issues)
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True, help="Path to the original monthly CSV ZIP")
    ap.add_argument("--output", default="outputs", help="Output directory")
    args = ap.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    results, exception_rows = [], []
    with zipfile.ZipFile(args.zip) as archive:
        csv_names = sorted(n for n in archive.namelist() if n.lower().endswith(".csv"))
        for name in csv_names:
            df = pd.read_csv(archive.open(name), dtype=str, keep_default_na=False)
            missing_cols = [c for c in EXPECTED_COLUMNS if c not in df.columns]
            extra_cols = [c for c in df.columns if c not in EXPECTED_COLUMNS]
            if missing_cols or extra_cols:
                print(f"SCHEMA WARNING | {name} | missing={missing_cols} | extra={extra_cols}")
            for col in EXPECTED_COLUMNS:
                if col in df.columns:
                    result = check_column(df, col, Path(name).name)
                    results.append(result)
                    print(f"{result['status']:4} | {name} | {col} | {result['issues']}")
            # Keep raw rows unchanged; add reasons to a separate review register.
            exact = df.duplicated(subset=EXPECTED_COLUMNS, keep=False)
            repeated_id = df["TXN_NO"].astype(str).str.strip().duplicated(keep=False)
            test = df.astype(str).apply(
                lambda c: c.str.contains("test|dummy|sample", case=False, regex=True)
            ).any(axis=1)
            for idx in df.index[exact | repeated_id | test]:
                reasons = []
                if exact.iloc[idx]: reasons.append("Exact duplicate row; verify before exclusion.")
                if repeated_id.iloc[idx]: reasons.append("Repeated TXN_NO; verify whether duplicate, split line, or conflicting record.")
                if test.iloc[idx]: reasons.append("Test/dummy/sample marker found; exclude from business analysis only after confirmation.")
                rec = df.loc[idx].to_dict()
                rec.update({"SOURCE_FILE": name, "SOURCE_ROW": int(idx) + 2, "REASON": " | ".join(reasons)})
                exception_rows.append(rec)

    pd.DataFrame(results).to_csv(out / "validation_results.csv", index=False)
    pd.DataFrame(exception_rows).to_csv(out / "duplicate_and_test_rows.csv", index=False)
    print("\nValidation summary:")
    print(pd.Series([r["status"] for r in results]).value_counts().to_string())
    print(f"Column checks written: {len(results)}")
    print(f"Duplicate/test review rows written: {len(exception_rows)}")
    print("Raw source data was not modified.")

if __name__ == "__main__":
    main()
