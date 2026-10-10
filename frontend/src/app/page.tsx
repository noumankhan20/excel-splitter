"use client";

import React, { useState, useRef } from "react";
import { 
  UploadCloud, 
  FileSpreadsheet, 
  CheckCircle2, 
  AlertCircle, 
  Download, 
  Sparkles, 
  RefreshCw, 
  ShieldCheck, 
  Zap, 
  SlidersHorizontal 
} from "lucide-react";

interface InspectResponse {
  filename: string;
  sheet_names: string[];
  selected_sheet: string;
  columns: string[];
  total_rows: number;
  preview: Record<string, string>[];
}

interface SplitResult {
  totalFiles: number;
  totalRows: number;
  downloadUrl: string;
  zipFilename: string;
}

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

export default function ExcelSplitterApp() {
  const [file, setFile] = useState<File | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const [isInspecting, setIsInspecting] = useState(false);
  const [inspectData, setInspectData] = useState<InspectResponse | null>(null);

  // Configuration options
  const [selectedSheet, setSelectedSheet] = useState<string>("");
  const [selectedColumn, setSelectedColumn] = useState<string>("");
  const [mode, setMode] = useState<"pincode" | "generic">("pincode");
  const [dropEmpty, setDropEmpty] = useState<boolean>(false);
  const [filePrefix, setFilePrefix] = useState<string>("data");

  // Execution states
  const [isSplitting, setIsSplitting] = useState(false);
  const [splitResult, setSplitResult] = useState<SplitResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = async (uploadedFile: File) => {
    if (!uploadedFile.name.match(/\.(xlsx|xls|csv)$/i)) {
      setError("Please upload a valid Excel file (.xlsx, .xls) or .csv");
      return;
    }

    setFile(uploadedFile);
    setError(null);
    setSplitResult(null);
    setIsInspecting(true);

    // Set a sensible default prefix based on filename
    const baseName = uploadedFile.name.replace(/\.[^/.]+$/, "").replace(/[^a-zA-Z0-9_-]/g, "_");
    setFilePrefix(baseName.substring(0, 15));

    try {
      const formData = new FormData();
      formData.append("file", uploadedFile);

      const res = await fetch(`${BACKEND_URL}/api/inspect`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errDetail = await res.json().catch(() => ({ detail: "Failed to inspect file" }));
        throw new Error(errDetail.detail || "Error inspecting spreadsheet");
      }

      const data: InspectResponse = await res.json();
      setInspectData(data);
      setSelectedSheet(data.selected_sheet);

      // Guess target column (e.g. looks for "pin", "pincode", "postal", "city", or picks the 1st)
      const pinCandidate = data.columns.find((c) =>
        /pin|postal|zip/i.test(c)
      );
      if (pinCandidate) {
        setSelectedColumn(pinCandidate);
        setMode("pincode");
      } else {
        setSelectedColumn(data.columns[0] || "");
        setMode("generic");
      }
    } catch (err: any) {
      setError(err.message || "Failed to connect to backend server. Make sure FastAPI is running on port 8000.");
    } finally {
      setIsInspecting(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  };

  const handleSplit = async () => {
    if (!file || !selectedColumn) {
      setError("Please select a file and a column to split by.");
      return;
    }

    setIsSplitting(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("column_name", selectedColumn);
      if (selectedSheet) formData.append("sheet_name", selectedSheet);
      formData.append("mode", mode);
      formData.append("drop_empty", String(dropEmpty));
      formData.append("file_prefix", filePrefix || "split");

      const res = await fetch(`${BACKEND_URL}/api/split-zip`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errDetail = await res.json().catch(() => ({ detail: "Splitting failed" }));
        throw new Error(errDetail.detail || "Failed to split Excel file.");
      }

      const totalFiles = parseInt(res.headers.get("X-Total-Files") || "0", 10);
      const totalRows = parseInt(res.headers.get("X-Total-Rows") || "0", 10);

      const blob = await res.blob();
      const downloadUrl = window.URL.createObjectURL(blob);
      const zipFilename = `${filePrefix}_split_by_${selectedColumn}.zip`;

      setSplitResult({
        totalFiles: totalFiles || 0,
        totalRows: totalRows || 0,
        downloadUrl,
        zipFilename,
      });

      // Auto trigger download
      const link = document.createElement("a");
      link.href = downloadUrl;
      link.setAttribute("download", zipFilename);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (err: any) {
      setError(err.message || "An unexpected error occurred during splitting.");
    } finally {
      setIsSplitting(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setInspectData(null);
    setSplitResult(null);
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  return (
    <main style={{ maxWidth: "1050px", margin: "0 auto", padding: "40px 20px" }}>
      {/* Top Header */}
      <header style={{ textAlign: "center", marginBottom: "40px" }}>
        <div style={{ display: "flex", justifyContent: "center", gap: "10px", marginBottom: "12px" }}>
          <span className="badge">
            <Zap size={14} /> Open-Source Engine
          </span>
          <span className="badge badge-success">
            <ShieldCheck size={14} /> 100% Offline & Private
          </span>
        </div>
        <h1 style={{ fontSize: "2.7rem", fontWeight: "800", letterSpacing: "-0.03em", marginBottom: "12px" }}>
          Excel <span style={{ background: "linear-gradient(135deg, #818cf8, #c084fc)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>Splitter</span>
        </h1>
        <p style={{ color: "var(--text-muted)", fontSize: "1.1rem", maxWidth: "600px", margin: "0 auto" }}>
          Partition multi-megabyte Excel files into individual spreadsheets by any column in seconds. Zero data leaves your computer.
        </p>
      </header>

      {/* Error Banner */}
      {error && (
        <div style={{ 
          background: "rgba(239, 68, 68, 0.15)", 
          border: "1px solid rgba(239, 68, 68, 0.4)", 
          color: "#fca5a5", 
          padding: "16px", 
          borderRadius: "12px", 
          marginBottom: "24px",
          display: "flex",
          alignItems: "center",
          gap: "12px"
        }}>
          <AlertCircle size={20} />
          <span>{error}</span>
        </div>
      )}

      {/* Section 1: Dropzone or File Info */}
      {!inspectData ? (
        <div 
          className={`glass-card dropzone ${isDragOver ? "active" : ""}`}
          onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
          onDragLeave={() => setIsDragOver(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input 
            type="file" 
            ref={fileInputRef} 
            style={{ display: "none" }} 
            accept=".xlsx, .xls, .csv" 
            onChange={(e) => e.target.files?.[0] && handleFileUpload(e.target.files[0])}
          />
          <div style={{ display: "flex", justifyContent: "center", marginBottom: "16px" }}>
            <div style={{ 
              width: "64px", 
              height: "64px", 
              borderRadius: "50%", 
              background: "rgba(99, 102, 241, 0.15)", 
              display: "flex", 
              alignItems: "center", 
              justifyContent: "center", 
              color: "var(--accent-primary)" 
            }}>
              {isInspecting ? <RefreshCw className="animate-spin" size={32} /> : <UploadCloud size={32} />}
            </div>
          </div>
          <h3 style={{ fontSize: "1.25rem", fontWeight: "600", marginBottom: "6px" }}>
            {isInspecting ? "Inspecting spreadsheet..." : "Drag & Drop your Excel file here"}
          </h3>
          <p style={{ color: "var(--text-muted)", fontSize: "0.95rem", marginBottom: "16px" }}>
            Supports .xlsx, .xls, and .csv files of any size
          </p>
          <button type="button" className="btn-secondary" onClick={(e) => { e.stopPropagation(); fileInputRef.current?.click(); }}>
            Browse Files
          </button>
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>
          {/* File Loaded Card */}
          <div className="glass-card" style={{ padding: "20px 24px", display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "16px" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "14px" }}>
              <div style={{ width: "44px", height: "44px", borderRadius: "10px", background: "rgba(16, 185, 129, 0.15)", display: "flex", alignItems: "center", justifyContent: "center", color: "var(--success)" }}>
                <FileSpreadsheet size={24} />
              </div>
              <div>
                <h4 style={{ fontSize: "1.05rem", fontWeight: "600" }}>{inspectData.filename}</h4>
                <p style={{ color: "var(--text-muted)", fontSize: "0.85rem" }}>
                  {inspectData.total_rows.toLocaleString()} records • {inspectData.columns.length} columns found
                </p>
              </div>
            </div>
            <button className="btn-secondary" onClick={handleReset}>
              <RefreshCw size={15} /> Upload Different File
            </button>
          </div>

          {/* Configuration Card */}
          <div className="glass-card" style={{ padding: "28px" }}>
            <h3 style={{ fontSize: "1.2rem", fontWeight: "700", marginBottom: "20px", display: "flex", alignItems: "center", gap: "8px" }}>
              <SlidersHorizontal size={20} color="var(--accent-primary)" /> Configure Splitting Rules
            </h3>

            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: "20px", marginBottom: "24px" }}>
              {/* Select Column */}
              <div>
                <label style={{ display: "block", fontSize: "0.85rem", fontWeight: "600", color: "var(--text-muted)", marginBottom: "8px" }}>
                  1. SELECT COLUMN TO SPLIT BY *
                </label>
                <select 
                  className="custom-select" 
                  value={selectedColumn} 
                  onChange={(e) => setSelectedColumn(e.target.value)}
                >
                  {inspectData.columns.map((col) => (
                    <option key={col} value={col}>
                      {col}
                    </option>
                  ))}
                </select>
              </div>

              {/* Cleaning Mode */}
              <div>
                <label style={{ display: "block", fontSize: "0.85rem", fontWeight: "600", color: "var(--text-muted)", marginBottom: "8px" }}>
                  2. CLEANING / NORMALIZATION MODE
                </label>
                <select 
                  className="custom-select" 
                  value={mode} 
                  onChange={(e) => setMode(e.target.value as "pincode" | "generic")}
                >
                  <option value="pincode">Postal / PIN Code (Standardizes 6 digits, removes non-numbers)</option>
                  <option value="generic">Generic Column (Splits by exact text / Department / City)</option>
                </select>
              </div>

              {/* Output File Prefix */}
              <div>
                <label style={{ display: "block", fontSize: "0.85rem", fontWeight: "600", color: "var(--text-muted)", marginBottom: "8px" }}>
                  3. OUTPUT FILENAME PREFIX
                </label>
                <input 
                  type="text" 
                  className="custom-input" 
                  value={filePrefix} 
                  onChange={(e) => setFilePrefix(e.target.value)} 
                  placeholder="e.g. students or sales"
                />
                <span style={{ fontSize: "0.75rem", color: "var(--text-muted)", marginTop: "4px", display: "block" }}>
                  Resulting files: {filePrefix || "data"}_&lt;value&gt;.xlsx
                </span>
              </div>
            </div>

            {/* Drop empty checkbox */}
            <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "28px" }}>
              <input 
                type="checkbox" 
                id="dropEmpty" 
                checked={dropEmpty} 
                onChange={(e) => setDropEmpty(e.target.checked)} 
                style={{ width: "18px", height: "18px", accentColor: "var(--accent-primary)", cursor: "pointer" }}
              />
              <label htmlFor="dropEmpty" style={{ fontSize: "0.9rem", color: "var(--text-main)", cursor: "pointer" }}>
                Skip blank/invalid records (Default: keep them in a dedicated <code>_UNKNOWN.xlsx</code> file)
              </label>
            </div>

            {/* Action Button */}
            <button 
              className="btn-primary" 
              style={{ width: "100%", padding: "16px", fontSize: "1.05rem" }}
              disabled={isSplitting} 
              onClick={handleSplit}
            >
              {isSplitting ? (
                <>
                  <RefreshCw className="animate-spin" size={20} /> Splitting & Archiving Datasets...
                </>
              ) : (
                <>
                  <Sparkles size={20} /> Split Excel & Download .ZIP
                </>
              )}
            </button>
          </div>

          {/* Success Banner */}
          {splitResult && (
            <div className="glass-card" style={{ padding: "24px", background: "rgba(16, 185, 129, 0.1)", borderColor: "rgba(16, 185, 129, 0.3)" }}>
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "16px" }}>
                <div style={{ display: "flex", alignItems: "center", gap: "14px" }}>
                  <CheckCircle2 size={32} color="var(--success)" />
                  <div>
                    <h3 style={{ fontSize: "1.15rem", fontWeight: "700", color: "#6ee7b7" }}>
                      Splitting Complete!
                    </h3>
                    <p style={{ color: "var(--text-muted)", fontSize: "0.9rem" }}>
                      Created {splitResult.totalFiles.toLocaleString()} files from {splitResult.totalRows.toLocaleString()} rows.
                    </p>
                  </div>
                </div>
                <a 
                  href={splitResult.downloadUrl} 
                  download={splitResult.zipFilename} 
                  className="btn-primary" 
                  style={{ background: "var(--success)" }}
                >
                  <Download size={18} /> Download {splitResult.zipFilename}
                </a>
              </div>
            </div>
          )}

          {/* Preview Table */}
          {inspectData.preview.length > 0 && (
            <div className="glass-card" style={{ padding: "24px" }}>
              <h4 style={{ fontSize: "0.95rem", fontWeight: "700", color: "var(--text-muted)", marginBottom: "14px", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                Spreadsheet Preview (First 5 Rows)
              </h4>
              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      {inspectData.columns.map((col) => (
                        <th key={col} style={{ background: col === selectedColumn ? "rgba(99, 102, 241, 0.15)" : undefined, color: col === selectedColumn ? "#a5b4fc" : undefined }}>
                          {col} {col === selectedColumn ? "★ (Target)" : ""}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {inspectData.preview.map((row, idx) => (
                      <tr key={idx}>
                        {inspectData.columns.map((col) => (
                          <td key={col} style={{ background: col === selectedColumn ? "rgba(99, 102, 241, 0.05)" : undefined }}>
                            {String(row[col] ?? "")}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </main>
  );
}
