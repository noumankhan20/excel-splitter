import argparse
import sys
from core import split_excel_to_folder


def main():
    parser = argparse.ArgumentParser(
        description="Split large Excel spreadsheets into multiple files based on any column."
    )
    parser.add_argument(
        "--file", "-f", required=True, help="Path to the master Excel file (.xlsx / .xls)"
    )
    parser.add_argument(
        "--column", "-c", required=True, help="Column name to split by (e.g. Pin, Department, City)"
    )
    parser.add_argument(
        "--output", "-o", default="output_split", help="Output directory folder name (default: output_split)"
    )
    parser.add_argument(
        "--sheet", "-s", default=None, help="Name of the worksheet to read (default: first sheet)"
    )
    parser.add_argument(
        "--mode",
        "-m",
        choices=["pincode", "generic"],
        default="pincode",
        help="Cleaning mode: 'pincode' (validates 6 digits) or 'generic' (standard values)",
    )
    parser.add_argument(
        "--drop-empty",
        action="store_true",
        help="Skip rows where the split column value is empty or invalid (instead of grouping as UNKNOWN)",
    )
    parser.add_argument(
        "--prefix",
        default="data",
        help="Filename prefix for generated Excel files (e.g. 'students' -> 'students_400001.xlsx')",
    )

    args = parser.parse_args()

    # The messages below use emoji; Windows defaults to a code page that cannot
    # encode them when output is redirected to a file or pipe
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    print(f"\n📂 Reading: {args.file}...")
    print(f"🎯 Splitting by column: '{args.column}' (Mode: {args.mode})")

    try:
        summary = split_excel_to_folder(
            file_bytes_or_path=args.file,
            sheet_name=args.sheet,
            column_name=args.column,
            output_dir=args.output,
            mode=args.mode,
            drop_empty=args.drop_empty,
            file_prefix=args.prefix,
        )

        print(f"\n✅ Successfully processed {summary['total_source_rows']} rows!")
        print(f"📁 Created {summary['total_files_generated']} individual files in folder: '{args.output}/'")
        print("🎉 Done!\n")

    except Exception as e:
        print(f"\n❌ Error: {e}\n", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
