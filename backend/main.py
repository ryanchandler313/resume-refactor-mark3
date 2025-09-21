from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import json
import asyncio
from typing import Optional, Dict, Any
import os
import uuid
from datetime import datetime

from direct_llm_service import DirectLLMService

app = FastAPI(title="Resume Refactor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3023", "http://localhost:3025"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (for development)
stored_resumes = []
stored_jobs = []
stored_comparisons = []
stored_improved_resumes = []

# Pydantic models
class ImproveResumeRequest(BaseModel):
    resume_id: str
    job_id: str
    applied_improvements: Dict[str, str]

try:
    llm_service = DirectLLMService()
    print("✅ Real Claude API LLM Service initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize LLM Service: {e}")
    llm_service = None

@app.get("/")
async def root():
    return {"message": "Resume Refactor API"}

@app.post("/upload/resume")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pdf', '.docx', '.txt')):
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    content = await file.read()
    text_content = await extract_text(content, file.filename)
    
    resume_id = str(uuid.uuid4())
    
    # Process resume with LLM
    print(f"🔄 Processing resume with LLM...")
    if llm_service:
        try:
            parsed_resume = await llm_service.process_resume(text_content)
            print(f"✅ LLM parsing completed successfully")
        except Exception as e:
            print(f"❌ LLM parsing failed: {e}")
            raise HTTPException(status_code=500, detail=f"LLM processing failed: {str(e)}")
    else:
        raise HTTPException(status_code=500, detail="LLM service not available")
    
    # Store resume data
    structured_resume = {
        "id": resume_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "full_text": text_content,
        "parsed_content": parsed_resume,
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    stored_resumes.append(structured_resume)
    
    return {
        "resume_id": resume_id,
        "structured_data": structured_resume,
        "parsed_content": parsed_resume
    }

@app.post("/upload/job")
async def upload_job_description(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pdf', '.docx', '.txt')):
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    content = await file.read()
    text_content = await extract_text(content, file.filename)
    
    job_id = str(uuid.uuid4())
    
    # Process job description with LLM
    print(f"🔄 Processing job description with LLM...")
    if llm_service:
        try:
            parsed_job = await llm_service.process_job_description(text_content)
            print(f"✅ LLM parsing completed successfully")
        except Exception as e:
            print(f"❌ LLM parsing failed: {e}")
            raise HTTPException(status_code=500, detail=f"LLM processing failed: {str(e)}")
    else:
        raise HTTPException(status_code=500, detail="LLM service not available")
    
    # Store job data
    structured_job = {
        "id": job_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "full_text": text_content,
        "parsed_content": parsed_job,
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    stored_jobs.append(structured_job)
    
    return {
        "job_id": job_id,
        "structured_data": structured_job,
        "parsed_content": parsed_job
    }

@app.get("/resumes")
async def get_resumes():
    return {"resumes": stored_resumes}

@app.get("/jobs")
async def get_job_descriptions():
    return {"jobs": stored_jobs}

@app.post("/compare/{resume_id}/{job_id}")
async def compare_resume_job(resume_id: str, job_id: str):
    resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
    job = next((j for j in stored_jobs if j['id'] == job_id), None)
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job description not found")
    
    if llm_service:
        comparison = await llm_service.compare_resume_job(resume['parsed_content'], job['parsed_content'])
        comparison_id = str(uuid.uuid4())
        
        stored_comparisons.append({
            "id": comparison_id,
            "resume_id": resume_id,
            "job_id": job_id,
            "comparison": comparison,
            "created_at": datetime.now().isoformat()
        })
        
        return {"comparison_id": comparison_id, "comparison": comparison}
    else:
        raise HTTPException(status_code=500, detail="LLM service not available")

@app.get("/debug/resume/{resume_id}")
async def debug_resume(resume_id: str):
    """Debug endpoint to view parsed resume JSON structure"""
    resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    return {
        "resume_id": resume_id,
        "filename": resume.get('filename', ''),
        "parsed_content": resume.get('parsed_content', {}),
        "raw_text_preview": resume.get('full_text', '')[:500] + "..." if len(resume.get('full_text', '')) > 500 else resume.get('full_text', '')
    }

@app.get("/debug/job/{job_id}")
async def debug_job(job_id: str):
    """Debug endpoint to view parsed job JSON structure"""
    job = next((j for j in stored_jobs if j['id'] == job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    return {
        "job_id": job_id,
        "filename": job.get('filename', ''),
        "parsed_content": job.get('parsed_content', {}),
        "raw_text_preview": job.get('full_text', '')[:500] + "..." if len(job.get('full_text', '')) > 500 else job.get('full_text', '')
    }

@app.get("/debug/comparison/{resume_id}/{job_id}")
async def debug_comparison(resume_id: str, job_id: str):
    """Debug endpoint to view comparison analysis"""
    resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
    job = next((j for j in stored_jobs if j['id'] == job_id), None)
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job description not found")
    
    if llm_service:
        # Generate comparison for debugging
        comparison = await llm_service.compare_resume_job(resume['parsed_content'], job['parsed_content'])
        
        return {
            "resume_id": resume_id,
            "job_id": job_id,
            "comparison_data": comparison,
            "resume_summary": resume['parsed_content'].get('summary', ''),
            "job_requirements": job['parsed_content'].get('required_skills', [])
        }
    else:
        raise HTTPException(status_code=500, detail="LLM service not available")

@app.post("/generate-improved-resume")
async def generate_improved_resume(request: ImproveResumeRequest):
    """Generate an improved resume based on applied improvements"""
    resume = next((r for r in stored_resumes if r['id'] == request.resume_id), None)
    job = next((j for j in stored_jobs if j['id'] == request.job_id), None)
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job description not found")
    
    if not llm_service:
        raise HTTPException(status_code=500, detail="LLM service not available")
    
    try:
        # Get the original resume data
        original_resume = resume['parsed_content']
        
        # Apply the improvements to create an improved resume structure
        improved_resume = await llm_service.apply_improvements_to_resume(
            original_resume, 
            request.applied_improvements
        )
        
        # Store the improved resume
        improved_resume_id = str(uuid.uuid4())
        improved_resume_data = {
            "id": improved_resume_id,
            "original_resume_id": request.resume_id,
            "job_id": request.job_id,
            "applied_improvements": request.applied_improvements,
            "improved_content": improved_resume,
            "created_at": datetime.now().isoformat(),
            "status": "completed"
        }
        
        stored_improved_resumes.append(improved_resume_data)
        
        return {
            "improved_resume_id": improved_resume_id,
            "status": "success",
            "message": "Improved resume generated successfully"
        }
        
    except Exception as e:
        print(f"❌ Failed to generate improved resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate improved resume: {str(e)}")

@app.get("/improved-resume/{improved_resume_id}")
async def get_improved_resume(improved_resume_id: str):
    """Get an improved resume by ID for preview"""
    improved_resume = next((r for r in stored_improved_resumes if r['id'] == improved_resume_id), None)
    
    if not improved_resume:
        raise HTTPException(status_code=404, detail="Improved resume not found")
    
    return {
        "improved_resume_id": improved_resume_id,
        "improved_resume": improved_resume,
        "original_resume_id": improved_resume.get('original_resume_id'),
        "created_at": improved_resume.get('created_at')
    }

async def extract_text(content: bytes, filename: str) -> str:
    if filename.endswith('.txt'):
        return content.decode('utf-8', errors='ignore')
    elif filename.endswith('.pdf'):
        try:
            import PyPDF2
            import io
            pdf_file = io.BytesIO(content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error extracting PDF text: {str(e)}")
    elif filename.endswith('.docx'):
        return "DOCX text extraction not implemented yet"
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=2132)