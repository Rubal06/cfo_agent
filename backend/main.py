from fastapi import FastAPI
from pydantic import BaseModel
from agents.cfo_agent import analyze_excel

class ExcelRequest(BaseModel):
    file_path: str

app = FastAPI()

@app.post("/analyze_excel")
def analyze_excel_endpoint(req: ExcelRequest):
    result = analyze_excel(req.file_path)
    return result
