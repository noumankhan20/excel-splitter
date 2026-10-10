import pandas as pd
import os
import re

def normalize_pincode(v):
    if pd.isna(v):
        return None
    s = str(v).strip()
    s = re.sub(r'\D', '', s)  # remove non-digit characters
    return s if len(s) == 6 else None

# ========== CONFIG ========== #
input_excel = "T.Y. B.Sc. (I.T.) _13327.xlsx"    # Update with actual file name
sheet_name = "Sheet1"                # or specify, e.g., "Sheet1"
pincode_column = "Pin"        # Case-insensitive match
output_dir = "BSC_IT_2025"
drop_empty = False                # Set True if you want to skip blank/invalid pins
# ============================ #

df = pd.read_excel(input_excel, sheet_name=sheet_name, dtype={pincode_column: str})


# If reading multiple sheets (sheet=None), warn the user
if isinstance(df, dict):
    raise SystemExit(
        f"❌ Multiple sheets found. Please specify one using --sheet.\nAvailable sheets: {list(df.keys())}"
    )


# Match column ignoring case/extra spaces
cols = {col.strip().lower(): col for col in df.columns}
col_key = pincode_column.strip().lower()
if col_key not in cols:
    raise SystemExit(f"Could not find PINCODE column. Available columns: {list(df.columns)}")
actual_col = cols[col_key]

# Normalize and clean
df["_PIN"] = df[actual_col].apply(normalize_pincode)

if drop_empty:
    df = df[df["_PIN"].notna()]
else:
    df["_PIN"] = df["_PIN"].fillna("UNKNOWN")

# Group and export
os.makedirs(output_dir, exist_ok=True)
for pin, group in df.groupby("_PIN"):
    filename = f"{output_dir}/students_{pin}.xlsx"
    group.drop(columns=["_PIN"]).to_excel(filename, index=False)
    print(f"✅ Wrote: {filename} ({len(group)} records)")

print("🎉 Done!")
