<div align="center">

# ⚡ ExcelSplitter

### *The 45-line Python script that turned 3 days of soul-crushing manual Excel work into 2.3 seconds of pure automation.*

<br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.2%2B-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Privacy: 100% Offline](https://img.shields.io/badge/Privacy-100%25%20Air--Gapped-059669?style=for-the-badge)](https://github.com)

<br/>

| 📊 Source Rows | 📁 Files Generated | ⏱️ Execution Time | 🛑 Manual Work Saved |
| :---: | :---: | :---: | :---: |
| **13,327+** | **488 Workbooks** | **2.3 Seconds** | **~24 Hours (3 Days)** |

</div>

---

## 💥 The Problem: The 488-Tab Nightmare

Imagine your college, company, or organization hands you an Excel spreadsheet containing **13,327 student records** across **488 different postal pincodes**.

Your assignment: **Send each region its own separate, clean Excel file.**

To do this manually inside Microsoft Excel:
1. Click the filter dropdown.
2. Select 1 pincode.
3. Highlight and copy the rows.
4. Open a brand-new Excel file.
5. Paste the data.
6. Save as `students_400001.xlsx`.
7. **Repeat this 488 times.** 😫

> That is **3 full work days** of mind-numbing clicking, typing, and copying — with guaranteed human error.

### Why not just use an online web converter?
Because uploading confidential student names, roll numbers, and personal addresses to random third-party cloud servers is an **unacceptable privacy violation and data security risk**.

---

## ⚡ The Solution: 45 Lines of Python

Instead of wasting 3 days, this 45-line Python script reads the master spreadsheet, cleans dirty or corrupted pincodes, groups all records by pincode, and writes **488 independent, clean Excel files in 2.3 seconds**.

### 🖥️ Live Terminal Output
```text
📖 Reading 'T.Y. B.Sc. (I.T.) _13327.xlsx'...
⚡ Splitting 13,327 rows by 'Pin' into 'BSC_IT_2025/'...
  ✅ Wrote: BSC_IT_2025/data_400001.xlsx (124 records)
  ✅ Wrote: BSC_IT_2025/data_400017.xlsx (84 records)
  ✅ Wrote: BSC_IT_2025/data_400067.xlsx (192 records)
  ... [485 more files generated] ...
  ✅ Wrote: BSC_IT_2025/data_UNKNOWN.xlsx (18 records)

🎉 Done! Generated 488 files in 'BSC_IT_2025/' in 2.3s.
```

---

## 💻 Where the Code Lives

No bloated frameworks. No external cloud dependencies. Just clean, robust Python:

- **`backend/core.py`** is the engine. It reads the sheet (`.xlsx`, `.xls` or `.csv`), cleans the split column, groups the rows, and writes one workbook per group.
- **`backend/cli.py`** runs that engine from the terminal.
- **`backend/main.py`** serves the same engine to the web app below.

---

## 📊 Benchmark: How Does It Compare?

| Feature | Manual Excel | Online Web Converters | Paid Excel Add-ins | **ExcelSplitter (This Script)** |
| :--- | :---: | :---: | :---: | :---: |
| **Speed (13,000 Rows)** | ~24 Hours | 30–60 Seconds | 5–10 Minutes | **⚡ 2.3 Seconds** |
| **Data Privacy** | 100% Local | ❌ **High Risk (Cloud)** | 100% Local | **🔒 100% Offline / Local** |
| **Cost** | Free (Slow) | $15–$30 / month | $40–$80 license | **🎁 100% Free & Open Source** |
| **Dirty Data Handling** | Manual Fixes | Crashes or Skips | Basic | **✨ Auto-cleans & routes to UNKNOWN** |
| **Corporate IT Restrictions** | None | ❌ Blocked by Firewall | ❌ Needs Admin Rights | **✅ Runs on standard Python** |

---

## 🚀 Quickstart: Run It in 10 Seconds

### 1. Install prerequisites
```bash
pip install -r backend/requirements.txt
```

### 2. Run the script on your file
```bash
# General syntax:
python backend/cli.py --file <your_file.xlsx> --column <column_name> --output <output_folder>

# Examples:
# Split by Pincode (Default)
python backend/cli.py --file students.xlsx --column Pin --output output_pincodes --prefix students

# Split by Department
python backend/cli.py --file company_roster.xlsx --column Department --output dept_files --mode generic

# Split by City / Region
python backend/cli.py --file sales_data.csv --column Region --output regional_reports --mode generic
```

Other options: `--sheet <name>` picks a worksheet, and `--drop-empty` skips rows whose value is blank or invalid instead of collecting them in `<prefix>_UNKNOWN.xlsx`.

---

## 🎨 Prefer a Visual UI? (Bonus Web App Included)

Need to hand this to a non-technical coworker who doesn't use the terminal? 

This repository also includes a **Full-Stack Drag-and-Drop Web Application**:
- **Backend (`/backend`):** FastAPI asynchronous engine with in-memory `.zip` generation.
- **Frontend (`/frontend`):** Next.js 14 + TypeScript dashboard with live 5-row preview and dynamic column selector.

```bash
# Terminal 1: Launch Backend
cd backend && pip install -r requirements.txt && python main.py

# Terminal 2: Launch Frontend
cd frontend && npm install && npm run dev
# Open http://localhost:3000 in your browser!
```

---

## 📢 Share the Story (LinkedIn / Twitter Post Template)

If this project helped you or your team, feel free to share the story:

```text
Last week, our team had a 15,000-row Excel file that needed to be split into 400+ separate files based on postal pincodes.

Doing this manually in Excel would take 3 full days of mind-numbing copy-pasting.
Online SaaS tools were out of the question due to data privacy.

So I wrote a 45-line Python script using Pandas.

Result:
488 separate, perfectly formatted Excel files in 2.3 seconds.

You don't need a 10,000-line codebase to create massive business value. Sometimes, 45 lines of clean Python is all it takes.

Code is open-source on GitHub: [Your GitHub Repo Link]
#python #datascience #automation #excel #productivity #opensource
```

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.

---

<div align="center">
  <b>⭐ If this saved you hours of manual Excel work, consider giving it a star on GitHub! ⭐</b>
</div>