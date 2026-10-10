from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import json
import uvicorn

from core import inspect_excel, split_excel_to_folder, split_excel_to_zip

app = FastAPI(
    title="Excel Splitter API",
    description="High-performance backend for splitting large Excel datasets by any column.",
    version="1.0.0",
)

# Enable CORS for Next.js development and production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "X-Total-Files", "X-Total-Rows"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "Excel Splitter Engine", "version": "1.0.0"}


@app.post("/api/inspect")
async def inspect_file_endpoint(
    file: UploadFile = File(...),
    sheet_name: str = Form(None),
):
    """
    Analyzes an uploaded Excel spreadsheet, returning available sheets,
    all column names, and a 5-row preview.
    """
    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        metadata = inspect_excel(content, sheet_name=sheet_name)
        return {"filename": file.filename, **metadata}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to inspect file: {str(e)}")


@app.post("/api/split-zip")
async def split_to_zip_endpoint(
    file: UploadFile = File(...),
    column_name: str = Form(...),
    sheet_name: str = Form(None),
    mode: str = Form("pincode"),
    drop_empty: bool = Form(False),
    file_prefix: str = Form("data"),
):
    """
    Splits the spreadsheet by the specified column and streams back
    an in-memory ZIP file containing all split Excel files.
    """
    try:
        content = await file.read()
        zip_buf, summary = split_excel_to_zip(
            file_bytes=content,
            sheet_name=sheet_name,
            column_name=column_name,
            mode=mode,
            drop_empty=drop_empty,
            file_prefix=file_prefix,
        )

        zip_filename = f"{file_prefix}_split_by_{column_name}.zip"

        headers = {
            "Content-Disposition": f'attachment; filename="{zip_filename}"',
            "X-Total-Files": str(summary["total_files_generated"]),
            "X-Total-Rows": str(summary["total_source_rows"]),
            "Access-Control-Expose-Headers": "Content-Disposition, X-Total-Files, X-Total-Rows",
        }

        return StreamingResponse(
            zip_buf,
            media_type="application/x-zip-compressed",
            headers=headers,
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Split error: {str(e)}")


@app.post("/api/split-local")
async def split_to_local_folder_endpoint(
    file: UploadFile = File(...),
    column_name: str = Form(...),
    output_dir: str = Form(...),
    sheet_name: str = Form(None),
    mode: str = Form("pincode"),
    drop_empty: bool = Form(False),
    file_prefix: str = Form("data"),
):
    """
    Splits the spreadsheet and writes individual Excel files directly
    into a local folder on the machine.
    """
    try:
        content = await file.read()
        summary = split_excel_to_folder(
            file_bytes_or_path=content,
            sheet_name=sheet_name,
            column_name=column_name,
            output_dir=output_dir,
            mode=mode,
            drop_empty=drop_empty,
            file_prefix=file_prefix,
        )
        return {"success": True, **summary}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Local export error: {str(e)}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
