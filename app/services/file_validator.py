from pathlib import Path
from fastapi import HTTPException
MAX_SIZE_BY_TYPE={".pdf":10*1024*1024,".png":5*1024*1024,".jpg":5*1024*1024,".jpeg":5*1024*1024}
ALLOWED_DOCUMENT_TYPES={"ASSIGNMENT","RECRUITMENT","ID_DOCUMENT","CERTIFICATE","OTHER"}
MAGIC_SIGNATURES={
 ".pdf":(b"%PDF-","application/pdf"),
 ".png":(b"\x89PNG\r\n\x1a\n","image/png"),
 ".jpg":(b"\xff\xd8\xff","image/jpeg"),
 ".jpeg":(b"\xff\xd8\xff","image/jpeg"),
}
def normalize_text(value, field_name, required=True):
    if value is None:
        if required: raise HTTPException(422, detail=f"{field_name} is required")
        return None
    value=" ".join(value.strip().split())
    if required and not value: raise HTTPException(422, detail=f"{field_name} cannot contain only whitespace")
    return value or None
def normalize_email(email):
    from email_validator import validate, EmailNotValidError
    email=normalize_text(email,"email").lower()
    try: return validate(email,check_deliverability=False).normalized
    except EmailNotValidError as e: raise HTTPException(422,detail="Invalid email") from e
def normalize_document_type(value):
    value=normalize_text(value,"document_type").upper()
    if value not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(422,detail={"message":"Document type does not exist","allowed_types":sorted(ALLOWED_DOCUMENT_TYPES)})
    return value
def safe_original_filename(upload):
    name=upload.filename
    if not name or not name.strip(): raise HTTPException(400,detail="File does not have a valid filename")
    name=Path(name).name.strip()
    if not name or name in {".",".."}: raise HTTPException(400,detail="File does not have a valid filename")
    return name
def extension_from_filename(filename):
    ext=Path(filename).suffix.lower()
    if ext not in MAX_SIZE_BY_TYPE: raise HTTPException(415,detail="Unsupported file format. Allowed: PDF, PNG, JPG, JPEG")
    return ext
def validate_magic_bytes(extension, header):
    signature, detected=MAGIC_SIGNATURES[extension]
    if not header.startswith(signature): raise HTTPException(415,detail="File content does not match its extension")
    return detected
