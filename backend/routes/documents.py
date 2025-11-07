"""
Upload and analysis routes for DocVibe.
"""
import json
import tempfile
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from models import AnalysisResult, UploadResponse, DocumentAnalysis, get_db
from services.analyzers import analyze_docx, analyze_xlsx, analyze_pdf

router = APIRouter(prefix="/api", tags=["documents"])


@router.post("/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> dict:
    """
    Upload a document file (.docx, .xlsx, or .pdf) and analyze it.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    # Validate file type
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in [".docx", ".xlsx", ".pdf"]:
        raise HTTPException(
            status_code=400,
            detail="Only .docx, .xlsx, and .pdf files are supported",
        )

    try:
        # Save file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        # Analyze based on file type
        file_type = file_ext[1:]  # Remove the dot
        if file_type == "docx":
            analysis = analyze_docx(tmp_path)
        elif file_type == "xlsx":
            analysis = analyze_xlsx(tmp_path)
        elif file_type == "pdf":
            analysis = analyze_pdf(tmp_path)

        # Store in database
        db_result = AnalysisResult(
            filename=file.filename,
            file_type=file_type,
            analysis_data=json.dumps(analysis),
            status=analysis.get("status", "completed"),
            error_message=analysis.get("error_message"),
        )
        db.add(db_result)
        db.commit()
        db.refresh(db_result)

        # Clean up temp file
        Path(tmp_path).unlink()

        return UploadResponse(
            id=db_result.id,
            filename=file.filename,
            status=db_result.status,
            created_at=db_result.created_at,
        )

    except Exception as e:
        # Log error and store in database
        db_result = AnalysisResult(
            filename=file.filename,
            file_type=file_ext[1:],
            analysis_data=json.dumps({"status": "failed", "tables": []}),
            status="failed",
            error_message=str(e),
        )
        db.add(db_result)
        db.commit()
        db.refresh(db_result)

        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.get("/analysis/{analysis_id}", response_model=DocumentAnalysis)
async def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
) -> dict:
    """
    Retrieve analysis results for a specific document.
    """
    result = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()

    if not result:
        raise HTTPException(status_code=404, detail="Analysis not found")

    analysis_data = json.loads(result.analysis_data)

    return DocumentAnalysis(
        id=result.id,
        filename=result.filename,
        file_type=result.file_type,
        created_at=result.created_at,
        status=result.status,
        tables=analysis_data.get("tables", []),
        error_message=result.error_message,
    )
