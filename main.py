from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import pandas as pd

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================================================
# 1. นำลิงก์ CSV จาก Google Sheets มาวางในอัญประกาศ (") ด้านล่างนี้
# =============================================================
URL_BOX = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRlMCYCfeD_Z0AxOzU2_iWM2KPhPU_Au7XCCl5mrhe8kCCHrhMO028ujOLIzpW1Ee3_W0Ju911lb2hO/pub?gid=1500781159&single=true&output=csv"
URL_PARTITION = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRlMCYCfeD_Z0AxOzU2_iWM2KPhPU_Au7XCCl5mrhe8kCCHrhMO028ujOLIzpW1Ee3_W0Ju911lb2hO/pub?gid=287641314&single=true&output=csv"

@app.get("/")
def read_index():
    return FileResponse("index.html")

def read_csv_safe(csv_url):
    if not csv_url or "http" not in csv_url:
        return []
    
    try:
        # อ่านข้อมูลโดยตรงจาก Google Sheets CSV (ข้าม 4 แถวแรกตามโครงสร้างเดิม)
        df = pd.read_csv(csv_url, skiprows=4, nrows=300)
        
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
        print(f"Error reading CSV: {e}")
        return []

@app.get("/api/boxes")
def get_boxes():
    return read_csv_safe(URL_BOX)

@app.get("/api/partitions")
def get_partitions():
    return read_csv_safe(URL_PARTITION)