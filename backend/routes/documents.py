# routes/documents.py

import os
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from models.case_models import Case, Document, CaseError
from services.ocr import extract_text
from services.extractor import extract_entities
from services.report import generate_fir_report

router = APIRouter(prefix="/api/v1")

# Ensure storage directories exist
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/cases/{case_id}/upload/fir")
async def upload_fir(case_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Step 0 & 1 & 5: Upload FIR PDF, execute OCR, extract entities, run validation, and persist data.
    """
    # 1. Ensure Case exists or create it
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        case = Case(case_id=case_id)
        db.add(case)
        db.commit()
        db.refresh(case)

    # 2. Save the uploaded file locally
    safe_filename = f"{case_id}_{file.filename.replace(' ', '_')}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to write file: {str(e)}")

    # 3. Step 1: Run OCR to extract text
    ocr_result = extract_text(file_path)
    ocr_text = ocr_result["text"]

    # 4. Step 2, 3 & 4: Extract entities & validate BNS sections
    entities = extract_entities(ocr_text)

    # 5. Save or update the Document record
    doc = db.query(Document).filter(Document.case_id == case_id, Document.doc_type == "fir").first()
    if not doc:
        doc = Document(
            case_id=case_id,
            filename=file.filename,
            file_path=file_path,
            doc_type="fir",
            ocr_text=ocr_text,
            entities=entities
        )
        db.add(doc)
    else:
        doc.filename = file.filename
        doc.file_path = file_path
        doc.ocr_text = ocr_text
        doc.entities = entities
    
    # 6. Delete old CaseError records for this case & register new validation issues
    db.query(CaseError).filter(CaseError.case_id == case_id).delete()
    
    legal_data = entities.get("legal", {})
    validation_checks = legal_data.get("validation", [])
    
    for check in validation_checks:
        severity = check.get("severity", "ok")
        # Save warning/critical issues to case_errors table
        if severity in ["warning", "critical"]:
            db_error = CaseError(
                case_id=case_id,
                error_type=check.get("error", "VALIDATION_ERROR"),
                severity=severity,
                fir_value=check.get("section", ""),
                cs_value=check.get("message", "")
            )
            db.add(db_error)
            
    db.commit()

    # 7. Step 6: Generate the PDF report
    try:
        generate_fir_report(case_id, entities, db)
    except Exception as e:
        print(f"[API] PDF report generation failed: {e}")

    return {
        "status": "success",
        "case_id": case_id,
        "chars_extracted": len(ocr_text),
        "method": ocr_result["method"],
        "sections_found": legal_data.get("sections", []),
        "validation_summary": [
            {"section": v["section"], "severity": v["severity"], "error": v["error"]}
            for v in validation_checks
        ]
    }

@router.get("/cases/{case_id}/entities")
def get_entities(case_id: str, db: Session = Depends(get_db)):
    """
    Step 5: Returns the extracted entities and validation results in JSON format.
    """
    doc = db.query(Document).filter(Document.case_id == case_id, Document.doc_type == "fir").first()
    if not doc:
        raise HTTPException(status_code=404, detail="Case document not found. Please upload the FIR first.")
    return doc.entities

@router.get("/cases/{case_id}/report")
def get_report(case_id: str, db: Session = Depends(get_db)):
    """
    Step 6: Serves the generated PDF report.
    """
    report_path = os.path.join("reports", f"fir_{case_id}.pdf")
    if not os.path.exists(report_path):
        # If the file was not pre-generated, try generating it on-demand
        doc = db.query(Document).filter(Document.case_id == case_id, Document.doc_type == "fir").first()
        if not doc or not doc.entities:
            raise HTTPException(status_code=404, detail="Report cannot be generated. Please upload the FIR first.")
        try:
            generate_fir_report(case_id, doc.entities, db)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to generate report on the fly: {str(e)}")
            
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="PDF report file not found.")

    return FileResponse(
        path=report_path,
        media_type="application/pdf",
        filename=f"fir_report_{case_id}.pdf"
    )
