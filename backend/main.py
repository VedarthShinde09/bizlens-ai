import io
import pandas as pd
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from analysis_engine import analyze
from ai_insights import generate_insights

app = FastAPI(title="AI Business Data Analyzer")

# Allow the React frontend (running on a different port/domain) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your deployed frontend URL later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def read_file_to_dataframe(file: UploadFile) -> pd.DataFrame:
    content = file.file.read()
    filename = file.filename.lower()

    if filename.endswith(".csv"):
        return pd.read_csv(io.BytesIO(content))
    elif filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(content))
    else:
        raise HTTPException(status_code=400, detail="Only .csv or .xlsx files are supported")


@app.get("/")
def health_check():
    return {"status": "ok", "message": "AI Business Analyzer API is running"}


@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...), question: str = Form("")):
    """
    Upload a CSV/Excel file (+ optional question) -> returns cleaned stats,
    trends, correlations, anomalies, AND AI-generated pros/cons/recommendations.
    """
    try:
        df = read_file_to_dataframe(file)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not read file: {str(e)}")

    if df.empty:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    analysis_result = analyze(df)

    try:
        ai_result = generate_insights(analysis_result, question)
    except Exception as e:
        # If AI call fails (e.g. no API key set), still return the raw analysis
        ai_result = {
            "summary": f"AI insights unavailable: {str(e)}",
            "pros": [],
            "cons": [],
            "recommendations": []
        }

    return {
        "analysis": analysis_result,
        "insights": ai_result
    }
