from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.config import STORAGE_ROOT
from app.models import UploadedFile
from app.services.file_validator import normalize_text,normalize_email,normalize_document_type,safe_original_filename,extension_from_filename
from app.services.storage import build_temp_path,build_final_path,save_upload_to_temp,move_temp_to_final,delete_file_safely,safe_storage_path
async def create_file(db:Session,**data):
    full_name=normalize_text(data["full_name"],"full_name")
    email=normalize_email(data["email"])
    user_code=normalize_text(data["user_code"],"user_code").upper()
    document_type=normalize_document_type(data["document_type"])
    title=normalize_text(data["title"],"title")
    description=normalize_text(data.get("description"),"description",False)
    note=normalize_text(data.get("note"),"note",False)
    upload=data["upload"]
    original=safe_original_filename(upload)
    ext=extension_from_filename(original)
    temp=build_temp_path(ext); final=None
    try:
        size,detected=await save_upload_to_temp(upload,temp,ext)
        final,server_name=build_final_path(ext)
        relative=str(final.relative_to(STORAGE_ROOT)).replace("\\","/")
        record=UploadedFile(full_name=full_name,email=email,user_code=user_code,document_type=document_type,title=title,description=description,note=note,original_filename=original,server_filename=server_name,storage_relative_path=relative,extension=ext,detected_content_type=detected,size_bytes=size)
        db.add(record); db.flush()
        move_temp_to_final(temp,final)
        db.commit(); db.refresh(record)
        return record
    except HTTPException:
        db.rollback(); temp.unlink(missing_ok=True)
        if final: final.unlink(missing_ok=True)
        raise
    except Exception as e:
        db.rollback(); temp.unlink(missing_ok=True)
        if final: final.unlink(missing_ok=True)
        raise HTTPException(500,detail="Upload failed; database and storage rolled back") from e
def get_file_or_404(db,file_id):
    record=db.get(UploadedFile,file_id)
    if not record: raise HTTPException(404,detail="File not found")
    return record
def delete_file_record(db,file_id):
    record=get_file_or_404(db,file_id); path=safe_storage_path(record.storage_relative_path)
    try:
        path.unlink(missing_ok=True); db.delete(record); db.commit()
    except Exception as e:
        db.rollback(); raise HTTPException(500,detail="Delete failed") from e
def get_statistics(db):
    total_files=db.query(func.count(UploadedFile.id)).scalar() or 0
    total_bytes=db.query(func.coalesce(func.sum(UploadedFile.size_bytes),0)).scalar() or 0
    return {"total_files":int(total_files),"total_bytes":int(total_bytes),"total_megabytes":round(int(total_bytes)/(1024*1024),2)}
