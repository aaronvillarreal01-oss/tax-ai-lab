import pandas as pd
from pathlib import Path
from datetime import datetime

DATA_PATH = Path("data/invoices.csv")
OUTPUT_PATH = Path("outputs/flags.csv")

ALLOWED_TAX_CODES = {
    "DOMESTIC_STD",
    "IC_SUPPLY",
    "EXPORT",
    "REVERSE_CHARGE",
    "EXEMPT",
    "CREDIT_NOTE"
}

CONTROL_IDS = {
    "duplicate_invoice_id": "CTRL-001",
    "vat_amount_mismatch": "CTRL-002",
    "missing_supplier_vat_id": "CTRL-003",
    "missing_customer_vat_id": "CTRL-004",
    "unknown_tax_code": "CTRL-005",
    "future_invoice_date": "CTRL-006",
    "domestic_zero_vat_suspicious": "CTRL-007",
    "negative_amount_without_credit_note": "CTRL-008",
    "unusually_high_vat_rate": "CTRL-009",
    "missing_invoice_id": "CTRL-010",
    "vat_calculation_error": "CTRL-011",
    "invalid_invoice_date": "CTRL-012"
}

def safe_float(value):
    try:
        return float(value)
    except:
        return None

def clean_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()

def flag_row(row, duplicate_ids):
    flags = []

    invoice_id = clean_text(row.get("invoice_id", ""))
    invoice_date = clean_text(row.get("invoice_date", ""))
    supplier_country = clean_text(row.get("supplier_country", ""))
    customer_country = clean_text(row.get("customer_country", ""))
    tax_code = clean_text(row.get("tax_code", ""))
    invoice_type = clean_text(row.get("invoice_type", "")).lower()
    supplier_vat_id = clean_text(row.get("supplier_vat_id", ""))
    customer_vat_id = clean_text(row.get("customer_vat_id", ""))

    net_amount = safe_float(row.get("net_amount"))
    vat_amount = safe_float(row.get("vat_amount"))
    vat_rate = safe_float(row.get("vat_rate"))

    if invoice_id == "":
        flags.append("missing_invoice_id")

    if invoice_id in duplicate_ids and invoice_id != "":
        flags.append("duplicate_invoice_id")

    if supplier_vat_id == "":
        flags.append("missing_supplier_vat_id")

    if customer_vat_id == "":
        flags.append("missing_customer_vat_id")

    if tax_code not in ALLOWED_TAX_CODES:
        flags.append("unknown_tax_code")

    if net_amount is not None and net_amount < 0 and invoice_type != "credit_note":
        flags.append("negative_amount_without_credit_note")

    if net_amount is not None and vat_amount is not None and vat_rate is not None:
        expected_vat = round(net_amount * vat_rate / 100, 2)
        if abs(expected_vat - vat_amount) > 0.05:
            flags.append("vat_amount_mismatch")
    else:
        flags.append("vat_calculation_error")

    if vat_rate is not None and vat_rate > 30:
        flags.append("unusually_high_vat_rate")

    if supplier_country == customer_country and vat_rate == 0 and tax_code == "DOMESTIC_STD":
        flags.append("domestic_zero_vat_suspicious")

    try:
        parsed_date = datetime.strptime(invoice_date, "%Y-%m-%d").date()
        if parsed_date > datetime.today().date():
            flags.append("future_invoice_date")
    except:
        flags.append("invalid_invoice_date")

    return ";".join(flags)

def explain_flags(flag_string):
    explanations = {
        "missing_invoice_id": "invoice is missing an invoice id",
        "duplicate_invoice_id": "invoice id appears more than once in the dataset",
        "missing_supplier_vat_id": "supplier vat id is missing",
        "missing_customer_vat_id": "customer vat id is missing",
        "unknown_tax_code": "tax code is not in the approved list",
        "negative_amount_without_credit_note": "negative amount found but invoice type is not credit note",
        "vat_amount_mismatch": "vat amount does not match net amount multiplied by vat rate",
        "vat_calculation_error": "vat fields could not be parsed correctly",
        "unusually_high_vat_rate": "vat rate is unusually high",
        "domestic_zero_vat_suspicious": "domestic invoice has zero vat under domestic standard code",
        "future_invoice_date": "invoice date is in the future",
        "invalid_invoice_date": "invoice date could not be parsed"
    }

    if not flag_string:
        return ""

    flags = [f.strip() for f in flag_string.split(";") if f.strip()]
    return " | ".join(explanations.get(flag, f"unknown explanation for {flag}") for flag in flags)

def map_control_ids(flag_string):
    if not flag_string:
        return ""

    flags = [f.strip() for f in flag_string.split(";") if f.strip()]
    control_ids = [CONTROL_IDS.get(flag, "CTRL-UNKNOWN") for flag in flags]
    return ";".join(control_ids)

def main():
    df = pd.read_csv(DATA_PATH)

    duplicate_ids = set(
        df["invoice_id"][df["invoice_id"].duplicated()]
        .dropna()
        .astype(str)
        .str.strip()
    )

    df["flags"] = df.apply(lambda row: flag_row(row, duplicate_ids), axis=1)
    df["flag_explanations"] = df["flags"].apply(explain_flags)
    df["control_ids"] = df["flags"].apply(map_control_ids)

    flagged = df[df["flags"] != ""].copy()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    flagged.to_csv(OUTPUT_PATH, index=False)

    print(f"total rows: {len(df)}")
    print(f"flagged rows: {len(flagged)}")
    print(flagged[["invoice_id", "flags", "control_ids"]].to_string(index=False))

if __name__ == "__main__":
    
    main()