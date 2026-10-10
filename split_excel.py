import os
import re
import sys
import pandas as pd


def clean_key(val, is_pincode=True):
    """Normalizes postal pincode to 6 digits or cleans general text for file naming."""
    if pd.isna(val):
        return "UNKNOWN"
    s = str(val).strip()
    if is_pincode:
        digits = re.sub(r"\D", "", s)
        return digits if len(digits) == 6 else "UNKNOWN"
    return re.sub(r'[\\/*?:"<>|]', "_", s) or "UNKNOWN"


def split_excel(file_path, column_name, output_dir="output_split", sheet_name=0, is_pincode=True):
    """Splits a massive Excel sheet into separate workbooks based on unique column values."""
    print(f"📖 Reading '{file_path}'...")
    df = pd.read_excel(file_path, sheet_name=sheet_name, dtype=str)

    # Case-insensitive column matching
    cols = {str(col).strip().lower(): col for col in df.columns}
    target = column_name.strip().lower()
    if target not in cols:
        print(f"❌ Column '{column_name}' not found! Available columns: {list(df.columns)}")
        return

    actual_col = cols[target]
    df["_SPLIT_KEY"] = df[actual_col].apply(lambda v: clean_key(v, is_pincode=is_pincode))

    os.makedirs(output_dir, exist_ok=True)
    total_files = 0

    print(f"⚡ Splitting {len(df):,} rows by '{actual_col}' into '{output_dir}/'...")
    for key, group in df.groupby("_SPLIT_KEY"):
        out_file = os.path.join(output_dir, f"data_{key}.xlsx")
        group.drop(columns=["_SPLIT_KEY"]).to_excel(out_file, index=False)
        print(f"  ✅ Wrote: {out_file} ({len(group)} records)")
        total_files += 1

    print(f"\n🎉 Done! Generated {total_files} files in '{output_dir}/'.")


if __name__ == "__main__":
    # Usage: python split_excel.py <file.xlsx> <column_name> <output_folder>
    FILE = sys.argv[1] if len(sys.argv) > 1 else "input.xlsx"
    COLUMN = sys.argv[2] if len(sys.argv) > 2 else "Pin"
    OUTPUT = sys.argv[3] if len(sys.argv) > 3 else "output_split"

    if not os.path.exists(FILE):
        print(f"⚠️  Input file '{FILE}' not found.")
        print("👉 Usage: python split_excel.py <path_to_excel_file> <column_name> <output_folder>")
        print("   Example: python split_excel.py students.xlsx Pin output_split")
    else:
        split_excel(FILE, COLUMN, output_dir=OUTPUT, is_pincode=True)

