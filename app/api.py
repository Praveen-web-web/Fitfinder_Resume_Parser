# # app/api.py


from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from .parser import extract_text_from_file, parse_resume
from .utils import validate_file_size, safe_filename

import os
import shutil
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/parse-resume")
async def parse_resume_endpoint(file: UploadFile = File(...), candidate_id: int = None):
    try:
        # --- 1. Validate file ---
        validate_file_size(file)

        original_filename = file.filename or "file"

        # --- 2. Save file temporarily ---
        os.makedirs("resumes", exist_ok=True)
        filename = safe_filename(original_filename)
        file_path = os.path.join("resumes", filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # --- 3. Extract text ---
        text = extract_text_from_file(file_path)

        # --- 4. Parse resume ---
        parsed = parse_resume(text, file_path)

        # --- 5. Return only skills ---
        return JSONResponse({
            "candidateId": candidate_id,
            "skills": parsed.get("skills", [])
        })

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        logger.exception("Resume parsing failed")
        raise HTTPException(status_code=422, detail=f"Failed to parse resume: {str(e)}")

    finally:
        # cleanup
        if 'file_path' in locals() and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
