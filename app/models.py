from datetime import datetime
from sqlalchemy import BigInteger, Column, DateTime, String, Text
from app.database import Base
class UploadedFile(Base):
    __tablename__ = "uploaded_files"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    user_code = Column(String(50), nullable=False, index=True)
    document_type = Column(String(50), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    note = Column(Text, nullable=True)
    original_filename = Column(String(255), nullable=False)
    server_filename = Column(String(255), nullable=False)
    storage_relative_path = Column(String(500), nullable=False, unique=True)
    extension = Column(String(20), nullable=False)
    detected_content_type = Column(String(100), nullable=False)
    size_bytes = Column(BigInteger, nullable=False)
    uploaded_at = Column(DateTime, nullable=False, default=datetime.utcnow)
