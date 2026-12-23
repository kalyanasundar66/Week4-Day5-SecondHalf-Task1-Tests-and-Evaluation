
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import pymupdf

from app.services.analyzer import analyze_resume


router = APIRouter()


@router.post("/analyze")
async def analyze_endpoint(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):
    # 1. Validate file type
    allowed_extensions = {".pdf", ".txt"}
    filename = (file.filename or "").lower()

    if not any(filename.endswith(ext) for ext in allowed_extensions):
        raise HTTPException(
            status_code=415,
            detail="Only PDF and TXT files are supported."
        )

    # 2. Read uploaded file
    content = await file.read()

    if not content or not content.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume file is empty."
        )

    # 3. Validate job description
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    # 4. Extract resume text
    if filename.endswith(".txt"):
        try:
            resume_text = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid text file encoding."
            )

    else:
        try:
            document = pymupdf.open(
                stream=content,
                filetype="pdf"
            )

            resume_text = "\n".join(
                page.get_text() for page in document
            )

            document.close()

        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Unable to read PDF file."
            )

    # 5. Validate extracted text
    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in resume."
        )

    # 6. Analyze resume
    try:
        result = analyze_resume(
            resume_text,
            job_description
        )

        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Resume analysis failed."
        )
