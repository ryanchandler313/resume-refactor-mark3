from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import json
import os
from datetime import datetime
import uuid

app = FastAPI(title="Resume Refactor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3023"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Resume Refactor API is running!"}

@app.post("/upload/resume")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pdf', '.docx', '.txt')):
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    content = await file.read()
    text_content = content.decode('utf-8', errors='ignore') if file.filename.endswith('.txt') else "Text extraction not implemented for this format yet"
    
    resume_id = str(uuid.uuid4())
    mock_structured_resume = {
        "id": resume_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    return {"resume_id": resume_id, "structured_data": mock_structured_resume}

@app.post("/upload/job")
async def upload_job_description(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pdf', '.docx', '.txt')):
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    content = await file.read()
    text_content = content.decode('utf-8', errors='ignore') if file.filename.endswith('.txt') else "Text extraction not implemented for this format yet"
    
    job_id = str(uuid.uuid4())
    mock_structured_job = {
        "id": job_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    return {"job_id": job_id, "structured_data": mock_structured_job}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=2132)