# main.py

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routes.documents import router as documents_router

# Auto-create tables (for development convenience)
try:
    Base.metadata.create_all(bind=engine)
    print("[DB] Tables created successfully.")
except Exception as e:
    print(f"[DB] Error creating tables on startup: {e}")

app = FastAPI(
    title="FIR Processing & BNS Validation System",
    description="Automated FIR parsing system utilizing OCR, spaCy NER, regex legal validators, and PDF report downloads.",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
from fastapi.responses import HTMLResponse

# Register routers
app.include_router(documents_router)

@app.get("/", response_class=HTMLResponse)
def read_root():
    static_file = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(static_file):
        with open(static_file, "r") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h3>FIR Analyzer Dashboard Frontend file static/index.html not found</h3>")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
