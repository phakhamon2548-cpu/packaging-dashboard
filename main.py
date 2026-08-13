from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import pandas as pd
import glob
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_index():
    return FileResponse("index.html")

def read_excel_safe(sheet_keyword):
    files = [f for f in glob.glob("*.xlsx") if not os.path.basename(f).startswith("~$")]
    if not files:
        return []
    
    try:
        excel_file = files[0]
        xl = pd.ExcelFile(excel_file)
        
        # ค้นหา Sheet ที่มีคำว่า box หรือ part
        matched_sheet = next((s for s in xl.sheet_names if sheet_keyword.lower() in s.lower()), xl.sheet_names[0])
        
        # skiprows=4 คือเริ่มอ่านแถวที่ 5 และ nrows=300 คืออ่านไม่เกิน 300 แถวเพื่อป้องกันการค้าง
        df = pd.read_excel(excel_file, sheet_name=matched_sheet, skiprows=4, nrows=300)
        
        result = []
        for _, row in df.iterrows():
            code = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else ""
            if not code or code.lower() in ["none", "nan", "code", "box_code", "par_code", "-", "0"]:
                continue
            
            def to_int(val):
                try:
                    return int(float(val)) if pd.notna(val) else 0
                except:
                    return 0

            supp = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else "-"
            result.append({
                "supp_name": supp if supp != "nan" else "-",
                "code": code,
                "forecast_aug": to_int(row.iloc[3] if len(row) > 3 else 0),
                "already_support": to_int(row.iloc[4] if len(row) > 4 else 0),
                "diff_stock": to_int(row.iloc[5] if len(row) > 5 else 0)
            })
        return result
    except Exception as e:
        print(f"Error reading {sheet_keyword}: {e}")
        return []

@app.get("/api/boxes")
def get_boxes():
    return read_excel_safe("box")

@app.get("/api/partitions")
def get_partitions():
    return read_excel_safe("part")