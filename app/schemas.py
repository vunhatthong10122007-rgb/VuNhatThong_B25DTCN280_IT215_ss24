from datetime import datetime
from pydantic import BaseModel, ConfigDict
class FileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: str
    user_code: str
    document_type: str
    title: str
    description: str | None
    note: str | None
    original_filename: str
    server_filename: str
    extension: str
    detected_content_type: str
    size_bytes: int
    uploaded_at: datetime
class DeleteResponse(BaseModel):
    status: str
    message: str
    file_id: int
class StorageStatisticsResponse(BaseModel):
    total_files: int
    total_bytes: int
    total_megabytes: float
    storage_root: str
