"""Compare the legacy and shared-engine workbooks cell by cell."""
import sys
from pathlib import Path
from openpyxl import load_workbook

PAIRS = [
    ("hybrid", Path("legacy/hybrid/mf_ranked_screener.xlsx"), Path("output/mf_ranked_hybrid.xlsx")),
    ("equity", Path("legacy/equity/mf_ranked_screener.xlsx"), Path("output/mf_ranked_Equity.xlsx")),
    ("other", Path("legacy/other/mf_ranked_screener.xlsx"), Path("output/mf_ranked_Other.xlsx")),
]

def norm(v):
    if isinstance(v, str) and any(x in v.casefold() for x in ("generated on", "generated at", "run timestamp")):
        return "<volatile-generation-metadata>"
    return v

def compare(label, old_path, new_path):
    if not old_path.is_file() or not new_path.is_file():
        raise RuntimeError(f"{label}: missing output file")
    old = load_workbook(old_path, data_only=False, read_only=True)
    new = load_workbook(new_path, data_only=False, read_only=True)
    errors = []
    if old.sheetnames != new.sheetnames:
        errors.append(f"sheet names differ: {old.sheetnames} != {new.sheetnames}")
    for name in sorted(set(old.sheetnames) & set(new.sheetnames)):
        a, b = old[name], new[name]
        if (a.max_row, a.max_column) != (b.max_row, b.max_column):
            errors.append(f"{name}: dimensions differ {(a.max_row,a.max_column)} != {(b.max_row,b.max_column)}")
            continue
        for row in range(1, a.max_row + 1):
            for col in range(1, a.max_column + 1):
                av, bv = norm(a.cell(row,col).value), norm(b.cell(row,col).value)
                if av != bv:
                    errors.append(f"{name}!R{row}C{col}: {av!r} != {bv!r}")
                    if len(errors) >= 25: break
            if len(errors) >= 25: break
        if len(errors) >= 25: break
    old.close(); new.close()
    if errors:
        print(f"FAIL {label}:")
        for e in errors: print(" - " + e)
        return False
    print(f"PASS {label}: sheet structure and cell values match")
    return True

def main():
    if not all(compare(*p) for p in PAIRS):
        sys.exit(1)
    print("All three legacy outputs match the shared engine.")

if __name__ == "__main__":
    main()
