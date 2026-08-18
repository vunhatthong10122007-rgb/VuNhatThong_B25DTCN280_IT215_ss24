import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
STORAGE_ROOT = Path(os.getenv("STORAGE_ROOT", "storage")).resolve()
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL chưa được cấu hình trong .env")
STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
