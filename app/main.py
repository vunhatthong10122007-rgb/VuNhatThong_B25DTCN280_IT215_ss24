from fastapi import FastAPI
from app.database import Base,engine
from app import models
from app.routers.files import router
Base.metadata.create_all(bind=engine)
app=FastAPI(title="Document Intake Portal",version="1.0.0")
app.include_router(router)
@app.get("/")
def root(): return {"status":"Success","message":"Document Intake Portal is running"}
