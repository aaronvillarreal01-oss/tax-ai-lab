import pandas as pd
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

FLAGS_PATH = Path("outputs/flags.csv")
QUEUE_PATH = Path("outputs/review_queue.csv")
CASES_PATH = Path("outputs/review_cases.csv")
OUTPUT_PATH = Path("outputs/tax_review_pack.xlsx")

HEADER_FILL = PatternFill(fill_type="solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)

HIGH_FILL = PatternFill(fill_type="solid", fgColor="F4CCCC")
MEDIUM_FILL = PatternFill(fill_type="solid", fgColor="FCE5CD")
LOW_FILL = PatternFill(fill_type="solid", fgColor="D9EAD3")

def write_workbook():
    flags_df = pd.read_csv(FLAGS_PATH)
    queue_df = pd.read_csv(QUEUE_PATH)
    cases_df = pd.read_csv(CASES_PATH)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        flags_df.to_excel(writer, sheet_name="flags", index=False)
        queue_df.to_excel(writer, sheet_name="review_queue", index=False)
        cases_df.to_excel(writer, sheet_name="review_cases", index=False)

def style_sheet(ws):
    ws.freeze_panes = "A2"

    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    # auto-width with caps so columns don't become absurd
    for col_idx, column_cells in enumerate(ws.columns, start=1):
        max_length = 0
        for cell in column_cells:
            value = "" if cell.value is None else str(cell.value)
            if len(value) > max_length:
                max_length = len(value)

        adjusted_width = min(max(max_length + 2, 10), 35)
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = adjusted_width

    # slightly taller header
    ws.row_dimensions[1].height = 24

def color_severity(ws):
    header_map = {}
    for cell in ws[1]:
        header_map[cell.value] = cell.column

    if "severity" not in header_map:
        return

    severity_col = header_map["severity"]

    for row in range(2, ws.max_row + 1):
        cell = ws.cell(row=row, column=severity_col)
        value = str(cell.value).strip().lower()

        if value == "high":
            cell.fill = HIGH_FILL
        elif value == "medium":
            cell.fill = MEDIUM_FILL
        elif value == "low":
            cell.fill = LOW_FILL

def main():
    write_workbook()

    wb = load_workbook(OUTPUT_PATH)

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        style_sheet(ws)
        color_severity(ws)

    wb.save(OUTPUT_PATH)
    print(f"polished excel review pack saved to: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()