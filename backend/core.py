import io
import os
import re
import zipfile
from typing import Any, Dict, List, Optional, Tuple, Union
import pandas as pd


def normalize_pincode(v: Any) -> Optional[str]:
    """Cleans and validates Indian postal codes (6 digits)."""
    if pd.isna(v):
        return None
    s = str(v).strip()
    s = re.sub(r"\D", "", s)  # keep only numeric digits
    return s if len(s) == 6 else None


def normalize_generic_key(v: Any) -> str:
    """Normalizes any general column value into a safe filename-compatible string."""
    if pd.isna(v):
        return "UNKNOWN"
    s = str(v).strip()
    if not s or s.lower() in ("nan", "none", "null"):
        return "UNKNOWN"
    # Replace characters not allowed in file names
    safe_name = re.sub(r'[\\/*?:"<>|]', "_", s)
    return safe_name


def inspect_excel(
    file_source: Union[bytes, str], sheet_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Inspects an Excel or CSV file without loading everything into memory unnecessarily.
    Returns available sheets, columns, row count, and a 5-row preview.
    """
    buffer = io.BytesIO(file_source) if isinstance(file_source, bytes) else file_source

    excel_file = pd.ExcelFile(buffer)
    sheet_names = excel_file.sheet_names

    selected_sheet = sheet_name if (sheet_name and sheet_name in sheet_names) else sheet_names[0]

    # Read top rows and metadata for the selected sheet
    df = pd.read_excel(excel_file, sheet_name=selected_sheet, nrows=5, dtype=str)
    
    # Read full sheet to get total row count
    df_full = pd.read_excel(excel_file, sheet_name=selected_sheet, usecols=[0], dtype=str)
    total_rows = len(df_full)

    # Sanitize preview for JSON serialization
    preview_rows = df.fillna("").to_dict(orient="records")
    columns = [str(c).strip() for c in df.columns]

    return {
        "sheet_names": sheet_names,
        "selected_sheet": selected_sheet,
        "columns": columns,
        "total_rows": total_rows,
        "preview": preview_rows,
    }


def split_excel_to_zip(
    file_bytes: bytes,
    sheet_name: Optional[str],
    column_name: str,
    mode: str = "pincode",
    drop_empty: bool = False,
    file_prefix: str = "data",
) -> Tuple[io.BytesIO, Dict[str, Any]]:
    """
    Splits an Excel sheet into multiple Excel files and packages them directly into
    an in-memory ZIP file for seamless browser download.
    """
    buffer = io.BytesIO(file_bytes)
    excel_file = pd.ExcelFile(buffer)
    selected_sheet = sheet_name if (sheet_name and sheet_name in excel_file.sheet_names) else excel_file.sheet_names[0]

    # Read the full dataset with string data type to preserve leading zeros
    df = pd.read_excel(excel_file, sheet_name=selected_sheet, dtype=str)

    # Find the target column safely (case-insensitive & whitespace-stripped)
    cols_map = {str(col).strip().lower(): col for col in df.columns}
    target_key = column_name.strip().lower()

    if target_key not in cols_map:
        raise ValueError(
            f"Column '{column_name}' not found. Available columns: {list(df.columns)}"
        )

    actual_col = cols_map[target_key]

    # Apply appropriate normalization
    if mode == "pincode":
        df["_SPLIT_KEY"] = df[actual_col].apply(normalize_pincode)
        if drop_empty:
            df = df[df["_SPLIT_KEY"].notna()]
        else:
            df["_SPLIT_KEY"] = df["_SPLIT_KEY"].fillna("UNKNOWN")
    else:
        df["_SPLIT_KEY"] = df[actual_col].apply(normalize_generic_key)
        if drop_empty:
            df = df[df["_SPLIT_KEY"] != "UNKNOWN"]

    # Package into an in-memory ZIP file
    zip_buffer = io.BytesIO()
    file_manifest: List[Dict[str, Any]] = []

    with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for split_value, group in df.groupby("_SPLIT_KEY"):
            # Clean export dataframe
            clean_df = group.drop(columns=["_SPLIT_KEY"])
            
            # Write individual Excel to memory buffer
            out_excel_buf = io.BytesIO()
            clean_df.to_excel(out_excel_buf, index=False, engine="openpyxl")
            out_excel_buf.seek(0)

            clean_filename = f"{file_prefix}_{split_value}.xlsx"
            zf.writestr(clean_filename, out_excel_buf.read())

            file_manifest.append({
                "filename": clean_filename,
                "key": str(split_value),
                "record_count": len(group),
            })

    zip_buffer.seek(0)

    summary = {
        "total_source_rows": len(df),
        "total_files_generated": len(file_manifest),
        "split_column": str(actual_col),
        "sheet_used": selected_sheet,
        "files": file_manifest,
    }

    return zip_buffer, summary


def split_excel_to_folder(
    file_bytes_or_path: Union[bytes, str],
    sheet_name: Optional[str],
    column_name: str,
    output_dir: str,
    mode: str = "pincode",
    drop_empty: bool = False,
    file_prefix: str = "data",
) -> Dict[str, Any]:
    """
    Splits an Excel workbook directly into a local target directory on the computer.
    """
    buffer = io.BytesIO(file_bytes_or_path) if isinstance(file_bytes_or_path, bytes) else file_bytes_or_path
    excel_file = pd.ExcelFile(buffer)
    selected_sheet = sheet_name if (sheet_name and sheet_name in excel_file.sheet_names) else excel_file.sheet_names[0]

    df = pd.read_excel(excel_file, sheet_name=selected_sheet, dtype=str)

    cols_map = {str(col).strip().lower(): col for col in df.columns}
    target_key = column_name.strip().lower()

    if target_key not in cols_map:
        raise ValueError(f"Column '{column_name}' not found. Available: {list(df.columns)}")

    actual_col = cols_map[target_key]

    if mode == "pincode":
        df["_SPLIT_KEY"] = df[actual_col].apply(normalize_pincode)
        if drop_empty:
            df = df[df["_SPLIT_KEY"].notna()]
        else:
            df["_SPLIT_KEY"] = df["_SPLIT_KEY"].fillna("UNKNOWN")
    else:
        df["_SPLIT_KEY"] = df[actual_col].apply(normalize_generic_key)
        if drop_empty:
            df = df[df["_SPLIT_KEY"] != "UNKNOWN"]

    os.makedirs(output_dir, exist_ok=True)
    file_manifest = []

    for split_value, group in df.groupby("_SPLIT_KEY"):
        clean_df = group.drop(columns=["_SPLIT_KEY"])
        filename = f"{file_prefix}_{split_value}.xlsx"
        full_path = os.path.join(output_dir, filename)
        clean_df.to_excel(full_path, index=False, engine="openpyxl")

        file_manifest.append({
            "filename": filename,
            "filepath": full_path,
            "key": str(split_value),
            "record_count": len(group),
        })

    return {
        "output_directory": output_dir,
        "total_source_rows": len(df),
        "total_files_generated": len(file_manifest),
        "split_column": str(actual_col),
        "files": file_manifest,
    }
