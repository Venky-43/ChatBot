import os
import time
import sqlite3
import logging
import re
import requests
from typing import Optional

import pandas as pd
import plotly.express as px
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, validator
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

app = FastAPI(title="NL2SQL Chatbot (TinyLlama - Final)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.getenv("DB_PATH", "clinic.db")
_query_cache = {}

# ───────────────────── MODELS ───────────────────── #

class ChatRequest(BaseModel):
    question: str

    @validator("question")
    def clean(cls, v):
        return v.strip()


class ChatResponse(BaseModel):
    message: str
    sql_query: Optional[str] = None
    columns: Optional[list] = None
    rows: Optional[list] = None
    row_count: Optional[int] = None
    chart: Optional[dict] = None
    chart_type: Optional[str] = None
    error: Optional[str] = None
    cached: bool = False
    time_taken: Optional[float] = None


# ───────────────────── SQL EXTRACTION ───────────────────── #

def extract_sql(text: str):
    # remove markdown
    text = text.replace("```sql", "").replace("```", "")

    # find SELECT query
    match = re.search(r"(SELECT\s+.*)", text, re.I | re.S)
    if not match:
        return None

    sql = match.group(1).strip()

    # stop at first newline (avoid explanation)
    sql = sql.split("\n")[0]

    # ensure semicolon
    if not sql.endswith(";"):
        sql += ";"

    return sql


# ───────────────────── TABLE VALIDATION ───────────────────── #

def validate_tables(sql: str):
    allowed = ["patients", "doctors", "appointments", "invoices"]

    matches = re.findall(r"\bFROM\s+(\w+)|\bJOIN\s+(\w+)", sql, re.I)
    tables = [t for pair in matches for t in pair if t]

    for table in tables:
        if table.lower() not in allowed:
            return False, table

    return True, None


# ───────────────────── CHART ───────────────────── #

def try_generate_chart(df):
    if df is None or df.empty or len(df.columns) < 2:
        return None, None
    try:
        fig = px.bar(df, x=df.columns[0], y=df.columns[1])
        return fig.to_dict(), "bar"
    except:
        return None, None


# ───────────────────── CORE LOGIC ───────────────────── #

async def process_question(question: str):

    key = question.lower()

    # cache
    if key in _query_cache:
        res = _query_cache[key].copy()
        res["cached"] = True
        return res

    start = time.time()

    # 🔥 STRONG PROMPT
    prompt = f"""
You are a SQL generator.

Return ONLY SQL query in ONE LINE.

Database:
patients(id, first_name, last_name, gender, city)
doctors(id, name, specialization, department)
appointments(id, patient_id, doctor_id, appointment_date, status)
invoices(id, patient_id, total_amount, paid_amount, status)

Rules:
- Only SQL
- No explanation
- No markdown
- No extra text
- One line only
- Must start with SELECT
- Must end with ;

Examples:
Q: How many patients?
A: SELECT COUNT(*) FROM patients;

Q: How many male patients?
A: SELECT COUNT(*) FROM patients WHERE gender = 'M';

Q: {question}
A:
"""

    # 🔥 Call Ollama
    try:
        res = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "tinyllama",
                "prompt": prompt,
                "stream": False
            }
        )
        output = res.json().get("response", "").strip()
        print("MODEL OUTPUT:", output)

    except Exception as e:
        return {"message": "Model error", "error": str(e)}

    # 🔍 Extract SQL
    sql_query = extract_sql(output)

    if not sql_query:
        return {
            "message": output,
            "error": "No SQL generated"
        }

    log.info(f"SQL GENERATED: {sql_query}")

    # 🛡️ Validate tables
    valid, bad_table = validate_tables(sql_query)
    if not valid:
        return {
            "message": f"Invalid table used: {bad_table}",
            "sql_query": sql_query,
            "error": "Invalid table"
        }

    # 🧮 Execute SQL
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute(sql_query)
        data = cur.fetchall()
        conn.close()

    except Exception as e:
        return {
            "message": "SQL error",
            "sql_query": sql_query,
            "error": str(e)
        }

    columns = list(data[0].keys()) if data else []
    rows = [list(r) for r in data]
    df = pd.DataFrame(rows, columns=columns) if rows else None

    chart, chart_type = try_generate_chart(df)

    end = time.time()

    result = {
        "message": f"Found {len(rows)} results",
        "sql_query": sql_query,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "chart": chart,
        "chart_type": chart_type,
        "error": None,
        "cached": False,
        "time_taken": round(end - start, 3)
    }

    _query_cache[key] = result
    return result


# ───────────────────── ROUTES ───────────────────── #

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    return await process_question(req.question)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.exception_handler(Exception)
async def handler(request: Request, exc: Exception):
    log.error(f"Error: {exc}")
    return JSONResponse(status_code=500, content={"detail": "Internal error"})


@app.on_event("startup")
async def startup():
    log.info("🚀 Server started successfully")