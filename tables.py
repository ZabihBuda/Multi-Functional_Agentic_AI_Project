"""Find markdown tables in an answer and turn them into an Excel file."""

import io
import re

import pandas as pd

_SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
_NUM = re.compile(r"^[($€£]?-?[\d,]*\.?\d+%?\)?$")


def _cells(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip().replace("**", "") for c in line.split("|")]


def _value(cell: str):
    """Numbers stay numbers in Excel ('$1,234.50' -> 1234.5); the rest is text."""
    raw = cell.replace(" ", "")
    if not _NUM.match(raw):
        return cell
    neg = raw.startswith("(") and raw.endswith(")")
    num = re.sub(r"[()$€£,%]", "", raw)
    try:
        v = float(num)
    except ValueError:
        return cell
    v = -v if neg else v
    if raw.endswith("%") or raw.endswith("%)"):
        return v / 100
    return int(v) if v.is_integer() and "." not in num else v


def find_tables(markdown: str) -> list[pd.DataFrame]:
    lines = markdown.splitlines()
    tables, i = [], 0
    while i < len(lines) - 1:
        if "|" in lines[i] and _SEP.match(lines[i + 1]):
            header = _cells(lines[i])
            rows, j = [], i + 2
            while j < len(lines) and "|" in lines[j] and lines[j].strip():
                cells = _cells(lines[j])
                cells = (cells + [""] * len(header))[: len(header)]
                rows.append([_value(c) for c in cells])
                j += 1
            if rows:
                cols, seen = [], {}
                for h in header:  # unique, non-empty column names
                    h = h or "column"
                    seen[h] = seen.get(h, 0) + 1
                    cols.append(h if seen[h] == 1 else f"{h} ({seen[h]})")
                tables.append(pd.DataFrame(rows, columns=cols))
            i = j
        else:
            i += 1
    return tables


def to_xlsx(tables: list[pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        for n, df in enumerate(tables, 1):
            df.to_excel(xw, sheet_name=f"Table {n}", index=False)
            ws = xw.sheets[f"Table {n}"]
            for col in ws.columns:  # rough auto-width
                width = max(len(str(c.value or "")) for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(width + 2, 8), 60)
    return buf.getvalue()
