"""Readers for data-driven tests (Excel and JSON files in /testdata)."""
import json
from pathlib import Path

from openpyxl import load_workbook

DATA_DIR = Path(__file__).resolve().parent.parent / "testdata"


def read_excel(file_name: str, sheet_name: str) -> list[dict]:
    """Return every non-empty row of a sheet as a dict keyed by the header row."""
    workbook = load_workbook(DATA_DIR / file_name, read_only=True, data_only=True)
    rows = list(workbook[sheet_name].iter_rows(values_only=True))
    workbook.close()
    header = [str(cell).strip() for cell in rows[0]]
    return [dict(zip(header, row)) for row in rows[1:] if any(cell is not None for cell in row)]


def read_json(file_name: str):
    with open(DATA_DIR / file_name, encoding="utf-8") as handle:
        return json.load(handle)
