import os
import shutil
import sys
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Ensure the project root is on sys.path when running from backend/ directly.
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
UPLOAD_DIR = os.path.join(BACKEND_DIR, "uploads")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.services.analysis_service import analyze_contract_text, analyze_contract_file_path
from backend.routes.contract_routes import router as contract_router

class TextAnalysisRequest(BaseModel):
    contract_text: str
    contract_id: Optional[str] = None
    filename: Optional[str] = None

app = FastAPI(
    title="Legal Contract Risk Analysis System",
    description="AI-powered system for analyzing legal contracts and identifying risks",
    version="1.0.0"
)

# Include routers
app.include_router(contract_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Legal Contract Risk Analysis System API",
        "version": "1.0.0",
        "endpoints": {
            "POST /analyze": "Analyze a contract file",
            "POST /analyze/upload": "Upload and analyze a contract file",
            "GET /health": "Health check"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/analyze", response_model=dict)
async def analyze_contract(request: TextAnalysisRequest):
    """
    Analyze contract text for risks

    - **contract_text**: Raw contract text
    - **contract_id**: Optional contract identifier
    - **filename**: Optional filename for display
    """
    if not request.contract_text or not request.contract_text.strip():
        raise HTTPException(status_code=400, detail="contract_text is required")

    try:
        analysis = analyze_contract_text(
            contract_text=request.contract_text,
            filename=request.filename or "contract_text.txt",
            contract_id=request.contract_id,
        )
        return JSONResponse(content=analysis, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/analyze/upload", response_model=dict)
async def analyze_contract_upload(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    contract_id: Optional[str] = None
):
    """
    Upload and analyze a contract file

    - **file**: Contract PDF or text file to upload
    - **contract_id**: Optional contract identifier
    """
    try:
        filename = file.filename or "uploaded_contract"
        extension = os.path.splitext(filename)[1].lower()
        if extension not in [".pdf", ".txt"]:
            raise HTTPException(
                status_code=400,
                detail="Only PDF and TXT files are supported"
            )

        os.makedirs(UPLOAD_DIR, exist_ok=True)

        file_path = os.path.join(UPLOAD_DIR, filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            analysis = analyze_contract_file_path(file_path=file_path, contract_id=contract_id)
            return JSONResponse(content=analysis, status_code=200)
        finally:
            background_tasks.add_task(os.unlink, file_path)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
