from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import json
import asyncio
from typing import Optional
import os
from datetime import datetime

from models import ResumeModel, JobDescriptionModel, ComparisonResult
from database import Neo4jConnection
from llm_service import LLMService

app = FastAPI(title="Resume Refactor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3023"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

neo4j_conn = Neo4jConnection()
llm_service = LLMService()

@app.get("/")
async def root():
    return {"message": "Resume Refactor API"}

@app.post("/upload/resume")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pdf', '.docx', '.txt')):
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    content = await file.read()
    text_content = await extract_text(content, file.filename)
    
    structured_resume = await llm_service.process_resume(text_content)
    resume_id = await neo4j_conn.save_resume(structured_resume)
    
    return {"resume_id": resume_id, "structured_data": structured_resume}

@app.post("/upload/job")
async def upload_job_description(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pdf', '.docx', '.txt')):
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    content = await file.read()
    text_content = await extract_text(content, file.filename)
    
    structured_job = await llm_service.process_job_description(text_content)
    job_id = await neo4j_conn.save_job_description(structured_job)
    
    return {"job_id": job_id, "structured_data": structured_job}

@app.get("/resumes")
async def get_resumes():
    resumes = await neo4j_conn.get_all_resumes()
    return {"resumes": resumes}

@app.get("/jobs")
async def get_job_descriptions():
    jobs = await neo4j_conn.get_all_job_descriptions()
    return {"jobs": jobs}

@app.post("/compare/{resume_id}/{job_id}")
async def compare_resume_job(resume_id: str, job_id: str):
    resume = await neo4j_conn.get_resume(resume_id)
    job = await neo4j_conn.get_job_description(job_id)
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job description not found")
    
    comparison = await llm_service.compare_resume_job(resume, job)
    comparison_id = await neo4j_conn.save_comparison(resume_id, job_id, comparison)
    
    return {"comparison_id": comparison_id, "comparison": comparison}

async def extract_text(content: bytes, filename: str) -> str:
    if filename.endswith('.txt'):
        return content.decode('utf-8')
    elif filename.endswith('.pdf'):
        return "PDF text extraction not implemented yet"
    elif filename.endswith('.docx'):
        return "DOCX text extraction not implemented yet"
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=2132)