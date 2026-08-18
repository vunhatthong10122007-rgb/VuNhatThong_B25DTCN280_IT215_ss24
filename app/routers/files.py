from fastapi import APIRouter,Depends,File,Form,Query,UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import UploadedFile
from app.schemas import FileResponse as FileOut,DeleteResponse,StorageStatisticsResponse
from app.services.file_service import create_file,get_file_or_404,delete_file_record,get_statistics
from app.services.storage import safe_storage_path
router=APIRouter(tags=["Files"])
def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()
@router.post("/files/upload",response_model=FileOut,status_code=201)
async def upload_file(full_name:str=Form(...),email:str=Form(...),user_code:str=Form(...),document_type:str=Form(...),title:str=Form(...),description:str|None=Form(None),note:str|None=Form(None),file:UploadFile=File(...),db:Session=Depends(get_db)):
    return await create_file(db,full_name=full_name,email=email,user_code=user_code,document_type=document_type,title=title,description=description,note=note,upload=file)
@router.get("/files",response_model=list[FileOut])
def list_files(document_type:str|None=None,email:str|None=None,limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0),db:Session=Depends(get_db)):
    q=db.query(UploadedFile)
    if document_type: q=q.filter(UploadedFile.document_type==document_type.strip().upper())
    if email: q=q.filter(UploadedFile.email==email.strip().lower())
    return q.order_by(UploadedFile.uploaded_at.desc()).offset(offset).limit(limit).all()
@router.get("/files/{file_id}",response_model=FileOut)
def get_file(file_id:int,db:Session=Depends(get_db)): return get_file_or_404(db,file_id)
@router.get("/files/{file_id}/download")
def download_file(file_id:int,db:Session=Depends(get_db)):
    record=get_file_or_404(db,file_id); path=safe_storage_path(record.storage_relative_path)
    if not path.exists() or not path.is_file(): raise FileNotFoundError("Physical file missing")
    return FileResponse(path=path,media_type=record.detected_content_type,filename=record.original_filename)
@router.delete("/files/{file_id}",response_model=DeleteResponse)
def delete_file(file_id:int,db:Session=Depends(get_db)):
    delete_file_record(db,file_id); return {"status":"Success","message":"File deleted successfully","file_id":file_id}
@router.get("/storage/statistics",response_model=StorageStatisticsResponse)
def statistics(db:Session=Depends(get_db)):
    return {**get_statistics(db),"storage_root":str(__import__("app.config",fromlist=["STORAGE_ROOT"]).STORAGE_ROOT)}
