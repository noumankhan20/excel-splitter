import csv
import io
import os
import re
import zipfile
from typing import Any, Dict, List, Optional, Tuple, Union
import pandas as pd

# CSV files have no sheets; this name stands in for the single "sheet" they contain.
CSV_SHEET_NAME = "CSV"


def _is_excel_workbook(raw: bytes) -> bool:
    """True for .xlsx (a ZIP archive) and .xls (an OLE2 compound document)."""
    return raw.startswith(b"PK\x03\x04") or raw.startswith(b"\xd0\xcf\x11\xe0")


def _read_csv(raw: bytes) -> pd.DataFrame:
    """Reads CSV bytes with every cell as text, detecting encoding and delimiter."""
    # Text files never contain NUL bytes; binary files (PDFs, images, ...) almost always do
    if b"\x00" in raw[:65536]:
        raise ValueError("This file is not an Excel workbook (.xlsx, .xls) or a CSV file.")

    # Excel's "Save as CSV" writes UTF-8 with a BOM or the Windows-1252 code page
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            sample = raw[:65536].decode(encoding)
            break
        except UnicodeDecodeError:
            continue

    try:
        delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","

    return pd.read_csv(io.BytesIO(raw), sep=delimiter, dtype=str, encoding=encoding)


def _read_sheet(
    file_source: Union[bytes, str], sheet_name: Optional[str]
) -> Tuple[pd.DataFrame, List[str], str]:
    """
    Reads one sheet of an Excel workbook, or a whole CSV file, with every cell as text.
    Returns the data, the available sheet names, and the name of the sheet actually read.
    """
    if isinstance(file_source, bytes):
        raw = file_source
    else:
        with open(file_source, "rb") as f:
            raw = f.read()

    if not _is_excel_workbook(raw):
        return _read_csv(raw), [CSV_SHEET_NAME], CSV_SHEET_NAME

    excel_file = pd.ExcelFile(io.BytesIO(raw))
    sheet_names = excel_file.sheet_names
    selected_sheet = sheet_name if (sheet_name and sheet_name in sheet_names) else sheet_names[0]
    df = pd.read_excel(excel_file, sheet_name=selected_sheet, dtype=str)
    return df, sheet_names, selected_sheet


def normalize_pincode(v: Any) -> Optional[str]:
    """Cleans and validates Indian postal codes (6 digits)."""
    if pd.isna(v):
        return None
    s = str(v).strip()
    s = re.sub(r"\D", "", s)  # keep only numeric digits
    return s if len(s) == 6 else None


def normalize_generic_key(v: Any) -> Optional[str]:
    """Trims a general column value; returns None when it is blank."""
    if pd.isna(v):
        return None
    s = str(v).strip()
    if not s or s.lower() in ("nan", "none", "null"):
        return None
    return s


def safe_filename_part(s: str) -> str:
    """Replaces characters that are not allowed in file names, including path separators."""
    return re.sub(r'[\/*?:"<>|\x00-\x1f]', "_", s).strip(" .") or "_"


def _assign_filenames(keys: List[Optional[str]], file_prefix: str) -> Dict[Optional[str], str]:
    """
    Gives each split key its own .xlsx filename. Blank/invalid rows (key None) always get
    <prefix>_UNKNOWN.xlsx; any other key whose name is already taken, ignoring case
    (Windows file names are case-insensitive), gets a numeric suffix.
    """
    prefix = safe_filename_part(file_prefix)
    used = set()
    names: Dict[Optional[str], str] = {}

    # Blanks are named first so a real value of "UNKNOWN" cannot take their filename
    for key in sorted(keys, key=lambda k: k is not None):
        base = f"{prefix}_UNKNOWN" if key is None else f"{prefix}_{safe_filename_part(key)}"
        name, n = f"{base}.xlsx", 2
        while name.lower() in used:
            name, n = f"{base}_{n}.xlsx", n + 1
        used.add(name.lower())
        names[key] = name
    return names


def _split_groups(
    file_source: Union[bytes, str],
    sheet_name: Optional[str],
    column_name: str,
    mode: str,
    drop_empty: bool,
    file_prefix: str,
) -> Tuple[List[Tuple[str, Optional[str], pd.DataFrame]], Dict[str, Any]]:
    """
    Reads the sheet and groups its rows by the cleaned value of the split column.
    Returns (filename, key, rows) per group, plus summary fields for the caller.
    """
    # Read the full dataset with string data type to preserve leading zeros
    df, _, selected_sheet = _read_sheet(file_source, sheet_name)

    # Find the target column safely (case-insensitive & whitespace-stripped)
    cols_map = {str(col).strip().lower(): col for col in df.columns}
    target_key = column_name.strip().lower()

    if target_key not in cols_map:
        raise ValueError(
            f"Column '{column_name}' not found. Available columns: {list(df.columns)}"
        )

    actual_col = cols_map[target_key]

    normalize = normalize_pincode if mode == "pincode" else normalize_generic_key
    keys = df[actual_col].map(normalize)
    if drop_empty:
        df, keys = df[keys.notna()], keys[keys.notna()]

    # Group on the cleaned value itself, so values that only differ after being made
    # filename-safe (e.g. "A/B" and "A_B") stay separate; blanks form one group
    grouped = [
        (None if pd.isna(key) else key, group)
        for key, group in df.groupby(keys, dropna=False, sort=True)
    ]
    filenames = _assign_filenames([key for key, _ in grouped], file_prefix)

    groups = [(filenames[key], key, group) for key, group in grouped]
    summary = {
        "total_source_rows": len(df),
        "total_files_generated": len(groups),
        "split_column": str(actual_col),
        "sheet_used": selected_sheet,
    }
    return groups, summary


def inspect_excel(
    file_source: Union[bytes, str], sheet_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Inspects an Excel or CSV file.
    Returns available sheets, columns, row count, and a 5-row preview.
    """
    df_full, sheet_names, selected_sheet = _read_sheet(file_source, sheet_name)
    total_rows = len(df_full)
    df = df_full.head(5)

    # Preview rows are keyed by the same trimmed names returned in "columns"
    columns = [str(c).strip() for c in df.columns]
    df.columns = columns
    preview_rows = df.fillna("").to_dict(orient="records")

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
    groups, summary = _split_groups(
        file_bytes, sheet_name, column_name, mode, drop_empty, file_prefix
    )

    # Package into an in-memory ZIP file
    zip_buffer = io.BytesIO()
    file_manifest: List[Dict[str, Any]] = []

    with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for filename, key, group in groups:
            # Write individual Excel to memory buffer
            out_excel_buf = io.BytesIO()
            group.to_excel(out_excel_buf, index=False, engine="openpyxl")
            zf.writestr(filename, out_excel_buf.getvalue())

            file_manifest.append({
                "filename": filename,
                "key": key,
                "record_count": len(group),
            })

    zip_buffer.seek(0)
    return zip_buffer, {**summary, "files": file_manifest}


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
    groups, summary = _split_groups(
        file_bytes_or_path, sheet_name, column_name, mode, drop_empty, file_prefix
    )

    os.makedirs(output_dir, exist_ok=True)
    file_manifest = []

    for filename, key, group in groups:
        full_path = os.path.join(output_dir, filename)
        group.to_excel(full_path, index=False, engine="openpyxl")

        file_manifest.append({
            "filename": filename,
            "filepath": full_path,
            "key": key,
            "record_count": len(group),
        })

    return {
        "output_directory": output_dir,
        **summary,
        "files": file_manifest,
    }
