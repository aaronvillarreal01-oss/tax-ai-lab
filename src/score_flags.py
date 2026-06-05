import pandas as pd
from pathlib import Path

EXPECTED_PATH = Path("golden_cases/expected_flags.csv")
ACTUAL_PATH = Path("outputs/flags.csv")

def normalize_flags(flag_string):
    if pd.isna(flag_string) or str(flag_string).strip() == "":
        return set()
    return set(flag.strip() for flag in str(flag_string).split(";") if flag.strip())

def main():
    expected = pd.read_csv(EXPECTED_PATH)
    actual = pd.read_csv(ACTUAL_PATH)

    expected["invoice_id"] = expected["invoice_id"].fillna("").astype(str).str.strip()
    actual["invoice_id"] = actual["invoice_id"].fillna("").astype(str).str.strip()

    merged = expected.merge(
        actual[["invoice_id", "flags"]],
        on="invoice_id",
        how="left"
    )

    merged["flags"] = merged["flags"].fillna("")
    merged["expected_set"] = merged["expected_flags"].apply(normalize_flags)
    merged["actual_set"] = merged["flags"].apply(normalize_flags)

    merged["match"] = merged["expected_set"] == merged["actual_set"]

    total = len(merged)
    correct = merged["match"].sum()
    accuracy = round((correct / total) * 100, 2) if total > 0 else 0

    print(f"total cases: {total}")
    print(f"exact matches: {correct}")
    print(f"accuracy: {accuracy}%")
    print("\ncase comparison:\n")

    for _, row in merged.iterrows():
        print(f"invoice_id: {row['invoice_id']}")
        print(f"expected: {sorted(row['expected_set'])}")
        print(f"actual:   {sorted(row['actual_set'])}")
        print(f"match:    {row['match']}")
        print("-" * 40)

if __name__ == "__main__":
    main()