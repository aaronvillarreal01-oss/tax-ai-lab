import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

INPUT_PATH = Path("outputs/flags.csv")
OUTPUT_PATH = Path("outputs/review_queue.csv")

def build_prompt(row):
    return f"""
you are a senior tax analyst reviewing a flagged invoice.

invoice_id: {row.get('invoice_id', '')}
invoice_date: {row.get('invoice_date', '')}
supplier_country: {row.get('supplier_country', '')}
customer_country: {row.get('customer_country', '')}
currency: {row.get('currency', '')}
net_amount: {row.get('net_amount', '')}
vat_amount: {row.get('vat_amount', '')}
vat_rate: {row.get('vat_rate', '')}
tax_code: {row.get('tax_code', '')}
invoice_type: {row.get('invoice_type', '')}
customer_vat_id: {row.get('customer_vat_id', '')}
supplier_vat_id: {row.get('supplier_vat_id', '')}
description: {row.get('description', '')}

flags: {row.get('flags', '')}
flag_explanations: {row.get('flag_explanations', '')}

respond exactly in this format:

Analyst comment: <one short practical comment>
Recommended next step: <one specific action for reviewer>

be concise, practical, and do not invent tax law conclusions.
"""

def fallback_review_comment(row):
    flags = str(row.get("flags", ""))
    explanations = str(row.get("flag_explanations", ""))

    analyst_comment = f"invoice was flagged for: {explanations.lower()}."
    recommended_next_step = "review the flagged fields, validate source data, and confirm whether correction or escalation is needed."

    if "missing_supplier_vat_id" in flags or "missing_customer_vat_id" in flags:
        recommended_next_step = "verify vat registration details and update missing master data."
    elif "vat_amount_mismatch" in flags:
        recommended_next_step = "recalculate vat from net amount and rate, then check whether the invoice was entered incorrectly."
    elif "future_invoice_date" in flags:
        recommended_next_step = "confirm whether the invoice date is correct or was entered prematurely."
    elif "unknown_tax_code" in flags:
        recommended_next_step = "check the tax code against the approved mapping table and correct it if needed."
    elif "duplicate_invoice_id" in flags:
        recommended_next_step = "confirm whether this is a duplicate posting or a legitimate reuse of the invoice reference."

    return analyst_comment, recommended_next_step

def classify_issue(flags):
    flag_list = [f.strip() for f in str(flags).split(";") if f.strip()]

    categories = []
    severity = "low"

    if "duplicate_invoice_id" in flag_list:
        categories.append("duplicate_risk")
        severity = "high"

    if "vat_amount_mismatch" in flag_list:
        categories.append("tax_calculation")
        severity = "high"

    if "unknown_tax_code" in flag_list:
        categories.append("tax_code")
        severity = "high"

    if "future_invoice_date" in flag_list:
        categories.append("timing")
        if severity != "high":
            severity = "medium"

    if "domestic_zero_vat_suspicious" in flag_list:
        categories.append("tax_calculation")
        if severity != "high":
            severity = "medium"

    if "negative_amount_without_credit_note" in flag_list:
        categories.append("document_control")
        if severity != "high":
            severity = "medium"

    if "unusually_high_vat_rate" in flag_list:
        categories.append("tax_calculation")
        if severity != "high":
            severity = "medium"

    if "missing_supplier_vat_id" in flag_list or "missing_customer_vat_id" in flag_list:
        categories.append("master_data")

    if "missing_invoice_id" in flag_list:
        categories.append("document_control")

    categories = sorted(set(categories))
    return ", ".join(categories), severity

def get_review_comment(row):
    prompt = build_prompt(row)

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt
        )

        text = response.output_text.strip()

        analyst_comment = text
        recommended_next_step = ""

        if "Recommended next step:" in text:
            parts = text.split("Recommended next step:")
            analyst_comment = parts[0].replace("Analyst comment:", "").strip()
            recommended_next_step = parts[1].strip()

        return analyst_comment, recommended_next_step

    except Exception as e:
        print(f"api fallback used for invoice {row.get('invoice_id', '')}: {e}")
        return fallback_review_comment(row)

def main():
    df = pd.read_csv(INPUT_PATH)

    analyst_comments = []
    next_steps = []

    for _, row in df.iterrows():
        comment, next_step = get_review_comment(row)
        analyst_comments.append(comment)
        next_steps.append(next_step)

    df["analyst_comment"] = analyst_comments
    df["recommended_next_step"] = next_steps

    categories = []
    severities = []

    for flags in df["flags"]:
        category, severity = classify_issue(flags)
        categories.append(category)
        severities.append(severity)

    df["issue_category"] = categories
    df["severity"] = severities

    df["review_status"] = "open"
    df["owner"] = ""
    df["review_notes"] = ""
    df["review_due_date"] = ""

    severity_order = {"high": 1, "medium": 2, "low": 3}
    df["priority_rank"] = df["severity"].map(severity_order)

    df = df.sort_values(by=["priority_rank", "invoice_id"], ascending=[True, True])

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"review queue saved to {OUTPUT_PATH}")
    print(
        df[
            [
                "invoice_id",
                "severity",
                "issue_category",
                "flags",
                "analyst_comment",
                "recommended_next_step"
            ]
        ].head(10).to_string(index=False)
    )

if __name__ == "__main__":
    main()