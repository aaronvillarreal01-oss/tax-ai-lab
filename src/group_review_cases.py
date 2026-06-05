import pandas as pd
from pathlib import Path

INPUT_PATH = Path("outputs/review_queue.csv")
OUTPUT_PATH = Path("outputs/review_cases.csv")

def summarize_case(group):
    invoice_id = group.name
    row_count = len(group)

    severities = list(group["severity"].dropna().unique())
    categories = sorted(set(
        cat.strip()
        for value in group["issue_category"].dropna()
        for cat in str(value).split(",")
        if cat.strip()
    ))

    flags = sorted(set(
        flag.strip()
        for value in group["flags"].dropna()
        for flag in str(value).split(";")
        if flag.strip()
    ))

    control_ids = sorted(set(
        control_id.strip()
        for value in group["control_ids"].dropna()
        for control_id in str(value).split(";")
        if control_id.strip()
    ))

    comments = " | ".join(group["analyst_comment"].dropna().astype(str).unique())
    next_steps = " | ".join(group["recommended_next_step"].dropna().astype(str).unique())

    highest_severity = "low"
    if "high" in severities:
        highest_severity = "high"
    elif "medium" in severities:
        highest_severity = "medium"

    invoice_id_str = str(invoice_id).strip().lower()
    display_invoice_id = "[blank]" if pd.isna(invoice_id) or invoice_id_str in ["", "nan"] else str(invoice_id).strip()

    case_summary = (
        f"invoice id {display_invoice_id} appears in {row_count} flagged row(s). "
        f"main risks: {', '.join(flags)}."
    )

    return pd.Series({
        "invoice_id": invoice_id,
        "row_count": row_count,
        "highest_severity": highest_severity,
        "issue_categories": ", ".join(categories),
        "combined_flags": ";".join(flags),
        "combined_control_ids": ";".join(control_ids),
        "case_summary": case_summary,
        "combined_comments": comments,
        "combined_next_steps": next_steps
    })

def main():
    df = pd.read_csv(INPUT_PATH)

    grouped = df.groupby("invoice_id", dropna=False).apply(summarize_case).reset_index(drop=True)

    severity_order = {"high": 1, "medium": 2, "low": 3}
    grouped["priority_rank"] = grouped["highest_severity"].map(severity_order)

    grouped = grouped.sort_values(by=["priority_rank", "invoice_id"], ascending=[True, True])

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    grouped.to_csv(OUTPUT_PATH, index=False)

    print(f"review cases saved to {OUTPUT_PATH}")
    print(grouped.head(10).to_string(index=False))

if __name__ == "__main__":
    main()