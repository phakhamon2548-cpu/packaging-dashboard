import pandas as pd

SHEETS_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRlMCYCfeD_Z0AxOzU2_iwM2KPhPU_Au7XCCl5mrhe8kCCHrhMOO28ujOLIzpW1Ee3_WOJu911lb2hO/pub?output=csv"

# เปลี่ยนจาก pd.read_excel(...) เป็น pd.read_csv(...)
df = pd.read_csv(SHEETS_URL)