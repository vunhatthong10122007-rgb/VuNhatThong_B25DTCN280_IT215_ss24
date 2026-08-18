from pathlib import Path
import shutil
from uuid import uuid4
from datetime import datetime
from fastapi import HTTPException
from app.config import STORAGE_ROOT
from app.services.file_validator import MAX_SIZE_BY_TYPE, validate_magic_bytes
CHUNK_SIZE=1024*1024
def build_temp_path(ext):
    d=STORAGE_ROOT/"_tmp"; d.mkdir(parents=True,exist_ok=True)
    return d/f"{uuid4().hex}.uploading{ext}"
def build_final_path(ext):
    now=datetime.now()
    d=STORAGE_ROOT/str(now.year)/f"{now.month:02d}"/f"{now.day:02d}"
    d.mkdir(parents=True,exist_ok=True)
    name=f"{uuid4().hex}{ext}"
    return d/name,name
async def save_upload_to_temp(upload,temp_path,ext):
    total=0; first=True; detected=None
    try:
        with temp_path.open("wb") as out:
            while True:
                chunk=await upload.read(CHUNK_SIZE)
                if not chunk: break
                if first:
                    detected=validate_magic_bytes(ext,chunk); first=False
                total+=len(chunk)
                if total>MAX_SIZE_BY_TYPE[ext]:
                    raise HTTPException(413,detail=f"File exceeds maximum size for {ext}")
                out.write(chunk)
        if total==0: raise HTTPException(400,detail="File cannot be empty")
        return total,detected
    except Exception:
        temp_path.unlink(missing_ok=True); raise
def move_temp_to_final(temp,final): shutil.move(str(temp),str(final))
def delete_file_safely(path): path.unlink(missing_ok=True)
def safe_storage_path(relative):
    candidate=(STORAGE_ROOT/relative).resolve()
    try: candidate.relative_to(STORAGE_ROOT)
    except ValueError as e: raise HTTPException(400,detail="Invalid storage path") from e
    return candidate
