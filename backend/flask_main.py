from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
from datetime import datetime
import PyPDF2
import io

app = Flask(__name__)
CORS(app, origins=["http://localhost:3023"], allow_headers=["Content-Type"], methods=["GET", "POST", "OPTIONS"])

# In-memory storage (in production this would be Neo4j database)
stored_resumes = []
stored_jobs = []

def extract_text_from_file(file_content, filename):
    """Extract text from various file formats"""
    if filename.lower().endswith('.txt'):
        return file_content.decode('utf-8', errors='ignore')
    elif filename.lower().endswith('.pdf'):
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            return f"Error extracting PDF text: {str(e)}"
    elif filename.lower().endswith('.docx'):
        return "DOCX text extraction not implemented yet"
    else:
        return "Unsupported file format"

@app.route('/')
def root():
    return jsonify({"message": "Resume Refactor API is running!"})

@app.route('/upload/resume', methods=['POST'])
def upload_resume():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if not file.filename.lower().endswith(('.pdf', '.docx', '.txt')):
        return jsonify({"error": "Unsupported file format"}), 400
    
    content = file.read()
    text_content = extract_text_from_file(content, file.filename)
    
    resume_id = str(uuid.uuid4())
    structured_resume = {
        "id": resume_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "full_text": text_content,  # Store full text for processing
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    # Store the resume in memory
    stored_resumes.append(structured_resume)
    
    return jsonify({"resume_id": resume_id, "structured_data": structured_resume})

@app.route('/upload/job', methods=['POST'])
def upload_job_description():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if not file.filename.lower().endswith(('.pdf', '.docx', '.txt')):
        return jsonify({"error": "Unsupported file format"}), 400
    
    content = file.read()
    text_content = extract_text_from_file(content, file.filename)
    
    job_id = str(uuid.uuid4())
    structured_job = {
        "id": job_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "full_text": text_content,  # Store full text for processing
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    # Store the job in memory
    stored_jobs.append(structured_job)
    
    return jsonify({"job_id": job_id, "structured_data": structured_job})

@app.route('/resumes')
def get_resumes():
    return jsonify({"resumes": stored_resumes})

@app.route('/jobs')
def get_job_descriptions():
    return jsonify({"jobs": stored_jobs})

@app.route('/compare/<resume_id>/<job_id>', methods=['POST'])
def compare_resume_job(resume_id, job_id):
    # Find the resume and job in stored data
    resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
    job = next((j for j in stored_jobs if j['id'] == job_id), None)
    
    if not resume or not job:
        return jsonify({"error": "Resume or job description not found"}), 404
    
    # Simple text-based comparison (in production this would use Claude API)
    resume_text = resume.get('full_text', '').lower()
    job_text = job.get('full_text', '').lower()
    
    # Basic keyword matching for demo
    common_keywords = ['python', 'javascript', 'react', 'node', 'sql', 'aws', 'docker', 'git']
    matching_skills = []
    missing_skills = []
    
    for keyword in common_keywords:
        if keyword in resume_text and keyword in job_text:
            matching_skills.append(keyword.title())
        elif keyword in job_text and keyword not in resume_text:
            missing_skills.append(keyword.title())
    
    # Calculate simple match score
    total_job_skills = len([k for k in common_keywords if k in job_text])
    matched_skills = len(matching_skills)
    overall_score = (matched_skills / total_job_skills * 100) if total_job_skills > 0 else 0
    
    comparison = {
        "comparison_id": str(uuid.uuid4()),
        "resume_id": resume_id,
        "job_id": job_id,
        "resume_filename": resume['filename'],
        "job_filename": job['filename'],
        "match_score": {
            "overall_score": round(overall_score, 1),
            "technical_skills_score": round(overall_score * 0.9, 1),
            "experience_score": round(overall_score * 1.1, 1),
            "education_score": 75.0,
            "soft_skills_score": 70.0
        },
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "gaps": [
            {
                "category": "technical",
                "missing_skill": skill,
                "importance": "important",
                "suggestion": f"Consider gaining experience with {skill}"
            } for skill in missing_skills[:3]  # Limit to top 3
        ],
        "recommendations": [
            f"Highlight your {', '.join(matching_skills[:3])} experience" if matching_skills else "Focus on developing technical skills",
            "Consider gaining experience in the missing skills identified",
            "Tailor your resume to better match the job requirements"
        ],
        "created_at": datetime.now().isoformat()
    }
    return jsonify({"comparison": comparison})

@app.route('/health')
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=2132, debug=True)