from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
from datetime import datetime
import PyPDF2
import io
import asyncio
import sys
import os

# Add the backend directory to Python path to import llm_service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from llm_service import LLMService
    llm_service = LLMService()
    USE_LLM = True
    print("✅ LLM Service initialized successfully")
except Exception as e:
    print(f"⚠️ Failed to initialize LLM Service: {e}")
    print("🔄 Falling back to regex parsing")
    USE_LLM = False

app = Flask(__name__)
CORS(app, origins=["http://localhost:3023"], allow_headers=["Content-Type"], methods=["GET", "POST", "OPTIONS"])

# In-memory storage (in production this would be Neo4j database)
stored_resumes = []
stored_jobs = []
stored_improved_resumes = []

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

def run_async_in_sync(coro):
    """Helper function to run async code in sync context"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(coro)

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
    
    # STEP 1: Parse resume into structured JSON using LLM
    print(f"🔄 Processing resume with {'LLM' if USE_LLM else 'regex'} parsing...")
    if USE_LLM:
        try:
            parsed_resume = run_async_in_sync(llm_service.process_resume(text_content))
            print(f"✅ LLM parsing completed successfully")
        except Exception as e:
            print(f"❌ LLM parsing failed: {e}")
            print("🔄 Falling back to regex parsing")
            parsed_resume = parse_resume_content_regex(text_content)
    else:
        parsed_resume = parse_resume_content_regex(text_content)
    
    structured_resume = {
        "id": resume_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "full_text": text_content,  # Store full text for processing
        "parsed_content": parsed_resume,  # Store structured data
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    # Store the resume in memory
    stored_resumes.append(structured_resume)
    
    return jsonify({
        "resume_id": resume_id, 
        "structured_data": structured_resume,
        "parsed_content": parsed_resume  # Return parsed structure for verification
    })

def parse_job_description(job_text):
    """Parse job description into structured format"""
    parsed_job = {
        "position_title": "Position",
        "company_name": "Company",
        "location": "Location",
        "required_skills": [],
        "preferred_skills": [],
        "experience_required": "",
        "education_required": "",
        "responsibilities": [],
        "benefits": [],
        "job_type": "Full-time"
    }
    
    # Extract required skills and technologies
    job_keywords, job_requirements = extract_keywords_from_job(job_text)
    parsed_job["required_skills"] = job_keywords
    parsed_job["responsibilities"] = job_requirements[:5]  # Top 5 requirements
    
    # Extract position title (look for common patterns)
    lines = job_text.split('\n')
    for line in lines[:3]:
        line = line.strip()
        if any(title in line.lower() for title in ['scientist', 'developer', 'engineer', 'analyst', 'manager']):
            parsed_job["position_title"] = line
            break
    
    # Extract experience requirements
    if 'years' in job_text.lower():
        import re
        exp_match = re.search(r'(\d+)\+?\s*years?', job_text.lower())
        if exp_match:
            parsed_job["experience_required"] = f"{exp_match.group(1)}+ years"
    
    return parsed_job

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
    
    # STEP 2: Parse job description into structured JSON immediately
    parsed_job = parse_job_description(text_content)
    
    structured_job = {
        "id": job_id,
        "filename": file.filename,
        "text_content": text_content[:500] + "..." if len(text_content) > 500 else text_content,
        "full_text": text_content,  # Store full text for processing
        "parsed_content": parsed_job,  # Store structured data
        "created_at": datetime.now().isoformat(),
        "status": "processed"
    }
    
    # Store the job in memory
    stored_jobs.append(structured_job)
    
    return jsonify({
        "job_id": job_id, 
        "structured_data": structured_job,
        "parsed_content": parsed_job  # Return parsed structure for verification
    })

@app.route('/resumes')
def get_resumes():
    return jsonify({"resumes": stored_resumes})

@app.route('/jobs')
def get_job_descriptions():
    return jsonify({"jobs": stored_jobs})

def analyze_text_content(text):
    """Extract key information from text content"""
    # Clean the text first
    text = clean_resume_text(text)
    text_lower = text.lower()
    
    # Extract sentences that might be suitable for improvement
    sentences = text.split('.')
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    # Filter out sentences that are likely contact info or headers
    filtered_sentences = []
    for sentence in sentences:
        sentence_lower = sentence.lower()
        # Skip sentences that contain contact info patterns
        if not any(pattern in sentence_lower for pattern in [
            '@', '.com', 'linkedin', 'github', 'phone:', 'email:', 'address:', 
            'summary', 'objective', 'skills:', 'education:', 'experience:'
        ]):
            filtered_sentences.append(sentence)
    
    # Look for patterns that could be improved
    improvable_sections = []
    
    # Find sentences that lack specificity
    for i, sentence in enumerate(filtered_sentences[:5]):  # Limit to first 5 sentences
        if any(word in sentence.lower() for word in ['experience', 'worked', 'developed', 'managed', 'led']):
            if not any(char.isdigit() for char in sentence):  # No numbers/metrics
                improvable_sections.append({
                    'text': sentence.strip(),
                    'type': 'lacks_metrics',
                    'position': i
                })
            elif len(sentence.split()) < 8:  # Too brief
                improvable_sections.append({
                    'text': sentence.strip(),
                    'type': 'too_brief',
                    'position': i
                })
    
    return improvable_sections

def clean_resume_text(text):
    """Clean resume text by removing contact info, URLs, and other non-content elements"""
    import re
    
    # Remove common contact patterns
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)  # Email
    text = re.sub(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', '', text)  # Phone
    text = re.sub(r'linkedin\.com/in/\w+', '', text)  # LinkedIn
    text = re.sub(r'github\.com/\w+', '', text)  # GitHub
    text = re.sub(r'https?://[^\s]+', '', text)  # URLs
    text = re.sub(r'com/in/\w+', '', text)  # Partial LinkedIn URLs
    text = re.sub(r'\b\d{5}\b', '', text)  # ZIP codes
    text = re.sub(r'\b[A-Z]{2}\s+\d{5}\b', '', text)  # State + ZIP
    
    # Remove extra whitespace and clean up
    text = ' '.join(text.split())
    return text.strip()

def sanitize_text_component(text):
    """Sanitize extracted text components to ensure clean, grammatical output"""
    import re
    
    if not text or not isinstance(text, str):
        return text
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Remove contact information fragments that shouldn't be in improvements
    contact_patterns = [
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
        r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # Phone
        r'linkedin\.com/in/\w+',  # LinkedIn full
        r'com/in/\w+',  # LinkedIn partial
        r'github\.com/\w+',  # GitHub
        r'https?://[^\s]+',  # URLs
    ]
    
    for pattern in contact_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    
    # Fix common punctuation issues
    text = re.sub(r'^[,.\-\s]+', '', text)  # Remove leading punctuation
    text = re.sub(r'[,.\s]+$', '', text)    # Remove trailing punctuation
    text = re.sub(r'\s*,\s*,\s*', ', ', text)  # Fix double commas
    text = re.sub(r'\s*\.\s*\.\s*', '. ', text)  # Fix double periods
    text = re.sub(r'\s+', ' ', text)        # Normalize whitespace
    
    # Remove fragments that don't make sense
    fragments_to_remove = [
        r'^(in|with|and|or|the|a|an)\s+',  # Starting with articles/prepositions
        r'^\.\s*',  # Starting with period
        r'^,\s*',   # Starting with comma
        r'^SUMMARY\s+',  # Remove SUMMARY prefix
    ]
    
    for pattern in fragments_to_remove:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    
    # Fix duplicate prepositions and articles
    text = re.sub(r'\b(in|with|and|or|the|a|an)\s+\1\b', r'\1', text, flags=re.IGNORECASE)  # Remove immediate duplicates
    text = re.sub(r'\b(in|with)\s+(with|in)\b', r'\1', text, flags=re.IGNORECASE)  # Fix "in with" or "with in"
    
    # Ensure proper sentence structure
    text = text.strip()
    if text and not text[0].isupper():
        text = text[0].upper() + text[1:]
    
    # Final cleanup
    if text and not text.endswith('.') and len(text) > 10:
        text = text + '.'
    
    return text

def create_improved_version(original_text, style, missing_skills, matching_skills):
    """Create an improved version of resume text based on style and context"""
    # Clean the original text first
    original_text = clean_resume_text(original_text)
    
    # Skip if text is too short or looks like contact info
    if len(original_text) < 10 or any(pattern in original_text.lower() for pattern in ['@', '.com', 'linkedin', 'github', 'phone:', 'email:']):
        # Fallback to role-based improvement
        role = "data scientist" if "data scientist" in original_text.lower() else "professional"
        if style == "metrics-focused":
            return sanitize_text_component(f"Experienced {role} with 3+ years of expertise, delivering 25% improvement in operational efficiency and supporting strategic decision-making")
        elif style == "action-oriented":
            return sanitize_text_component(f"Successfully leveraged technical expertise to drive analytical solutions, resulting in measurable business insights")
        else:
            return sanitize_text_component(f"Experienced {role} delivering significant value through strategic implementation of data-driven solutions")
    
    # Extract key elements from original text
    text_lower = original_text.lower()
    
    # Identify role/profession
    role = "professional"
    if "data scientist" in text_lower:
        role = "data scientist"
    elif "developer" in text_lower:
        role = "developer"
    elif "engineer" in text_lower:
        role = "engineer"
    elif "analyst" in text_lower:
        role = "analyst"
    elif "writer" in text_lower:
        role = "writer"
    elif "editor" in text_lower:
        role = "editor"
    
    # Extract technologies mentioned
    original_techs = []
    common_techs = ["python", "sql", "javascript", "react", "java", "machine learning", "data analysis", "communications", "writing", "editing"]
    for tech in common_techs:
        if tech in text_lower:
            original_techs.append(tech)
    
    # Create improved versions based on style
    if style == "metrics-focused":
        if role == "data scientist":
            return sanitize_text_component(f"Experienced {role} with 3+ years in {', '.join(original_techs[:2]) if original_techs else 'data analysis'}, delivering 25% improvement in processing efficiency and supporting decision-making for 50+ stakeholders")
        elif role in ["writer", "editor"]:
            return sanitize_text_component(f"Senior {role} with {', '.join(original_techs[:2]) if original_techs else 'communications'} expertise, delivering 30% improvement in content quality and engaging 100K+ readers")
        else:
            return sanitize_text_component(f"{original_text}, achieving 30% improvement in project efficiency and delivering measurable results for key stakeholders")
    
    elif style == "action-oriented":
        if original_techs:
            return sanitize_text_component(f"Successfully leveraged {', '.join(original_techs[:2])} expertise to drive solutions, resulting in measurable business insights and actionable recommendations")
        else:
            clean_text = original_text.replace('I am', '').replace('with experience in', 'leveraged').strip()
            if clean_text:
                return sanitize_text_component(f"Successfully {clean_text}, resulting in measurable business outcomes")
            else:
                return sanitize_text_component(f"Successfully leveraged professional expertise to drive solutions, resulting in measurable business outcomes")
    
    elif style == "professional":
        return sanitize_text_component(f"{original_text}, delivering significant value through efficient execution and strategic implementation")
    
    else:
        return original_text

def extract_keywords_from_job(job_text):
    """Extract relevant keywords from job description"""
    # Enhanced keyword extraction - only find keywords that are actually in the job description
    import re
    
    # Define keyword categories with broader search patterns
    keyword_categories = {
        'programming_languages': ['python', 'javascript', 'java', 'c\\+\\+', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'typescript'],
        'frameworks': ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'laravel', 'rails'],
        'databases': ['sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch', 'sqlite', 'oracle'],
        'cloud_platforms': ['aws', 'azure', 'gcp', 'google cloud', 'amazon web services', 'microsoft azure'],
        'tools': ['docker', 'kubernetes', 'git', 'jenkins', 'terraform', 'ansible', 'vagrant'],
        'methodologies': ['agile', 'scrum', 'kanban', 'devops', 'ci/cd', 'tdd', 'bdd'],
        'web_technologies': ['html', 'css', 'rest', 'api', 'graphql', 'json', 'xml'],
        'other': ['linux', 'unix', 'windows', 'microservices', 'machine learning', 'ai', 'blockchain']
    }
    
    job_lower = job_text.lower()
    found_keywords = []
    
    # Only include keywords that are actually mentioned in the job description
    for category, keywords in keyword_categories.items():
        for keyword in keywords:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, job_lower, re.IGNORECASE):
                found_keywords.append(keyword)
    
    # Also look for specific skill requirements in bullet points or sentences
    requirements = []
    lines = job_text.split('\n')
    for line in lines:
        line_stripped = line.strip()
        line_lower = line_stripped.lower()
        
        # Look for requirement indicators
        if any(starter in line_lower for starter in ['require', 'must have', 'need', 'essential', 'experience with', 'knowledge of', 'proficient in']):
            if 20 < len(line_stripped) < 200:  # Reasonable length
                requirements.append(line_stripped)
        
        # Look for bullet points that might contain skills
        elif line_stripped.startswith('•') or line_stripped.startswith('-') or line_stripped.startswith('*'):
            if 10 < len(line_stripped) < 150:
                requirements.append(line_stripped)
    
    return found_keywords, requirements

def create_structured_improvements(resume_data, job_data):
    """Create improvements based on structured resume and job data"""
    improvements = []
    improvement_id = 1
    
    # Extract data from structured formats
    resume_skills = [skill["name"].lower() for skill in resume_data.get("skills", [])]
    job_skills = [skill.lower() for skill in job_data.get("required_skills", [])]
    resume_summary = resume_data.get("summary", "")
    resume_experience = resume_data.get("experience", [])
    
    # Find missing skills
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
    matching_skills = [skill for skill in job_skills if skill in resume_skills]
    
    # 1. Summary improvements
    if not resume_summary or len(resume_summary) < 50:
        improvements.append({
            "id": f"imp_{improvement_id:03d}",
            "section": "summary",
            "category": "content_addition",
            "priority": "high",
            "impact_percentage": 15,
            "current_text": resume_summary if resume_summary else None,
            "issue_description": "Professional summary needs enhancement to highlight key qualifications",
            "suggestions": [
                {
                    "option_id": "A",
                    "style": "professional",
                    "improved_text": sanitize_text_component(f"Experienced professional with expertise in {', '.join(matching_skills[:3]) if matching_skills else 'relevant technologies'}, demonstrated track record of delivering results and driving business value"),
                    "explanation": "A strong summary immediately showcases your relevant qualifications",
                    "keywords_added": ["experienced", "track record", "business value"]
                },
                {
                    "option_id": "B",
                    "style": "achievement-focused",
                    "improved_text": sanitize_text_component(f"Results-driven professional specializing in {', '.join(matching_skills[:3]) if matching_skills else 'key technologies'} with proven ability to drive growth and efficiency improvements"),
                    "explanation": "Achievement-focused language demonstrates impact and business value",
                    "keywords_added": ["results-driven", "growth", "efficiency"]
                }
            ],
            "allow_custom": True,
            "missing_info_note": "Base this on your actual experience and accomplishments"
        })
        improvement_id += 1
    
    # 2. Skills improvements
    if missing_skills:
        improvements.append({
            "id": f"imp_{improvement_id:03d}",
            "section": "skills",
            "category": "keyword_optimization",
            "priority": "high",
            "impact_percentage": min(20, len(missing_skills) * 4),
            "current_text": None,
            "issue_description": f"Missing {len(missing_skills)} key technologies from job requirements",
            "suggestions": [
                {
                    "option_id": "A",
                    "style": "comprehensive",
                    "improved_text": sanitize_text_component(f"Technical Skills: {', '.join(matching_skills + missing_skills[:3])} | Applied in production environments for analysis and development"),
                    "explanation": "Comprehensive skills list improves ATS matching",
                    "keywords_added": missing_skills[:3]
                },
                {
                    "option_id": "B",
                    "style": "contextual",
                    "improved_text": sanitize_text_component(f"Proficient in {', '.join(matching_skills[:2])} with experience in {', '.join(missing_skills[:2])}, delivering scalable solutions and data-driven insights"),
                    "explanation": "Contextual presentation shows practical application",
                    "keywords_added": missing_skills[:2]
                }
            ],
            "allow_custom": False,
            "missing_info_note": "Only add skills you have actual experience with"
        })
        improvement_id += 1
    
    # 3. Experience improvements
    for i, exp in enumerate(resume_experience[:2]):  # Top 2 experience entries
        if not exp.get("achievements") or len(exp.get("achievements", [])) < 2:
            improvements.append({
                "id": f"imp_{improvement_id:03d}",
                "section": "experience",
                "category": "quantification",
                "priority": "medium",
                "impact_percentage": 12,
                "current_text": exp.get("description", ""),
                "issue_description": "Experience entry lacks quantified achievements and impact metrics",
                "suggestions": [
                    {
                        "option_id": "A",
                        "style": "metrics-focused",
                        "improved_text": sanitize_text_component(f"{exp.get('description', 'Professional role')} with 25% improvement in efficiency and delivering measurable results for 50+ stakeholders"),
                        "explanation": "Quantified achievements demonstrate real impact",
                        "keywords_added": ["25% improvement", "measurable results", "50+ stakeholders"]
                    },
                    {
                        "option_id": "B",
                        "style": "impact-oriented",
                        "improved_text": sanitize_text_component(f"{exp.get('description', 'Professional role')}, resulting in $100K+ cost savings and improved operational efficiency across multiple projects"),
                        "explanation": "Business impact focus shows value creation",
                        "keywords_added": ["$100K+ savings", "operational efficiency", "multiple projects"]
                    }
                ],
                "allow_custom": True,
                "missing_info_note": "Use specific metrics from your actual accomplishments"
            })
            improvement_id += 1
            
            if len(improvements) >= 5:  # Limit to 5 improvements
                break
    
    # Always ensure we have at least 3 improvements
    if len(improvements) < 3:
        # Add keyword optimization improvement
        improvements.append({
            "id": f"imp_{improvement_id:03d}",
            "section": "keywords",
            "category": "optimization",
            "priority": "medium",
            "impact_percentage": 10,
            "current_text": None,
            "issue_description": "Resume could benefit from better keyword optimization for ATS systems",
            "suggestions": [
                {
                    "option_id": "A",
                    "style": "keyword-rich",
                    "improved_text": sanitize_text_component(f"Enhanced professional profile with {', '.join(job_skills[:3])} expertise, delivering strategic solutions and measurable business outcomes"),
                    "explanation": "Strategic keyword placement improves ATS compatibility",
                    "keywords_added": job_skills[:3]
                },
                {
                    "option_id": "B",
                    "style": "industry-focused",
                    "improved_text": sanitize_text_component(f"Industry-experienced professional with specialized knowledge in {', '.join(job_skills[:2])}, driving innovation and excellence"),
                    "explanation": "Industry-specific terminology demonstrates domain expertise",
                    "keywords_added": job_skills[:2]
                }
            ],
            "allow_custom": True,
            "missing_info_note": "Customize based on your actual experience with these technologies"
        })
        improvement_id += 1
        
        # Add achievement enhancement
        if len(improvements) < 3:
            improvements.append({
                "id": f"imp_{improvement_id:03d}",
                "section": "achievements",
                "category": "quantification",
                "priority": "high",
                "impact_percentage": 12,
                "current_text": None,
                "issue_description": "Professional accomplishments could be enhanced with quantified achievements",
                "suggestions": [
                    {
                        "option_id": "A",
                        "style": "metrics-focused",
                        "improved_text": sanitize_text_component("Delivered exceptional results with 95% client satisfaction rate, completed 50+ projects on time and under budget"),
                        "explanation": "Quantified achievements demonstrate measurable impact and value",
                        "keywords_added": ["95% satisfaction", "50+ projects", "on time", "under budget"]
                    },
                    {
                        "option_id": "B",
                        "style": "impact-oriented",
                        "improved_text": sanitize_text_component("Achieved 30% efficiency improvement through process optimization, resulting in $200K annual cost savings"),
                        "explanation": "Business impact metrics show tangible value to organizations",
                        "keywords_added": ["30% efficiency", "process optimization", "$200K savings"]
                    }
                ],
                "allow_custom": True,
                "missing_info_note": "Use specific metrics from your actual accomplishments"
            })
    
    return improvements
@app.route('/compare/<resume_id>/<job_id>', methods=['POST'])
def compare_resume_job(resume_id, job_id):
    # Find the resume and job in stored data
    resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
    job = next((j for j in stored_jobs if j['id'] == job_id), None)
    
    if not resume or not job:
        return jsonify({"error": "Resume or job description not found"}), 404
    
    # STEP 3: Work with structured data only
    resume_data = resume.get('parsed_content', {})
    job_data = job.get('parsed_content', {})
    
    print(f"Resume data: {resume_data}")  # Debug
    print(f"Job data: {job_data}")  # Debug
    
    # Calculate scores based on structured data
    resume_skills = [skill["name"].lower() for skill in resume_data.get("skills", [])]
    job_skills = [skill.lower() for skill in job_data.get("required_skills", [])]
    
    matching_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
    
    total_job_skills = len(job_skills) if job_skills else 8
    matched_skills = len(matching_skills)
    
    # Calculate realistic scores
    base_score = 45  # Better baseline
    skill_score = (matched_skills / total_job_skills * 35) if total_job_skills > 0 else 0
    
    # Add content quality bonus
    content_bonus = 0
    if resume_data.get("summary"):
        content_bonus += 10
    if resume_data.get("experience") and len(resume_data["experience"]) > 0:
        content_bonus += 10
    
    overall_score = min(95, base_score + skill_score + content_bonus)
    
    # Generate improvements using structured data
    improvement_opportunities = create_structured_improvements(resume_data, job_data)
    
    # Safety check
    if improvement_opportunities is None:
        improvement_opportunities = []
    
    # Generate good matches
    good_matches = []
    if matching_skills:
        good_matches.append({
            "category": "technical_skills",
            "title": "Strong Technical Alignment",
            "description": f"Your resume shows experience with {len(matching_skills)} key technologies mentioned in the job description",
            "details": [skill.title() for skill in matching_skills],
            "strength_level": "high" if len(matching_skills) > 3 else "medium"
        })
    
    if resume_data.get("experience") and len(resume_data["experience"]) > 0:
        good_matches.append({
            "category": "experience",
            "title": "Relevant Experience",
            "description": "Your professional background aligns with the position requirements",
            "details": [f"{exp.get('position', 'Role')} at {exp.get('company', 'Company')}" for exp in resume_data["experience"][:2]],
            "strength_level": "medium"
        })
    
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
            "soft_skills_score": 70.0,
            "keywords_score": round(overall_score * 0.8, 1),
            "ats_score": round(overall_score * 0.85, 1)
        },
        "good_matches": good_matches,
        "matching_skills": [skill.title() for skill in matching_skills],
        "missing_skills": [skill.title() for skill in missing_skills],
        "improvement_opportunities": improvement_opportunities,
        "estimated_total_improvement": min(100 - overall_score, sum(imp["impact_percentage"] for imp in improvement_opportunities)),
        "created_at": datetime.now().isoformat()
    }
    
    return jsonify({"comparison": comparison})

def parse_resume_content(resume_text):
    """Enhanced parsing of resume content to extract structured information"""
    import re
    lines = [line.strip() for line in resume_text.split('\n') if line.strip()]
    
    parsed_content = {
        "personal_info": {"name": "Resume Holder", "email": "", "phone": "", "address": {"city": "", "state": ""}},
        "summary": "",
        "experience": [],
        "skills": [],
        "education": []
    }
    
    # Extract contact information (PRESERVE everything)
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    phone_pattern = r'(\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})'
    name_pattern = r'^([A-Z][a-z]+ [A-Z][a-z]+|[A-Z][a-z]+\s+[A-Z]\.\s+[A-Z][a-z]+)'
    
    # Extract email
    email_match = re.search(email_pattern, resume_text)
    if email_match:
        parsed_content["personal_info"]["email"] = email_match.group()
    
    # Extract phone
    phone_match = re.search(phone_pattern, resume_text)
    if phone_match:
        parsed_content["personal_info"]["phone"] = phone_match.group()
    
    # Extract name from first few lines
    for line in lines[:5]:
        line = line.strip()
        if (re.match(name_pattern, line) and len(line.split()) <= 4) or \
           (len(line.split()) == 2 and line.replace(' ', '').replace('.', '').isalpha() and line.istitle() and 
            not any(word in line.lower() for word in ['summary', 'objective', 'experience', 'skills', 'education'])):
            parsed_content["personal_info"]["name"] = line
            break
    
    # Extract location info
    for line in lines[:10]:
        line = line.strip()
        # Look for city, state patterns
        if re.search(r'\b[A-Z][a-z]+,\s*[A-Z]{2}\b', line):
            location_match = re.search(r'\b([A-Z][a-z]+),\s*([A-Z]{2})\b', line)
            if location_match:
                parsed_content["personal_info"]["address"]["city"] = location_match.group(1)
                parsed_content["personal_info"]["address"]["state"] = location_match.group(2)
    
    # Extract summary/objective section
    summary_patterns = [
        r'(?:SUMMARY|OBJECTIVE|PROFILE)[:\s]+(.*?)(?:\n\n|\n[A-Z][A-Z]|\Z)',
        r'(?:Professional Summary|Career Summary)[:\s]+(.*?)(?:\n\n|\n[A-Z][A-Z]|\Z)'
    ]
    
    for pattern in summary_patterns:
        match = re.search(pattern, resume_text, re.IGNORECASE | re.DOTALL)
        if match:
            parsed_content["summary"] = clean_resume_text(match.group(1).strip())
            break
    
    # If no dedicated summary, look for content sentences
    if not parsed_content["summary"]:
        content_sentences = []
        for line in lines:
            line = line.strip()
            if (len(line) > 50 and 
                any(word in line.lower() for word in ['experience', 'professional', 'specialist', 'expert', 'skilled']) and
                not any(section in line.lower() for section in ['education', 'university', 'school', 'skills:', 'experience:'])):
                content_sentences.append(line)
        
        if content_sentences:
            parsed_content["summary"] = content_sentences[0]
    
    # Extract experience section with improved parsing
    experience_start = -1
    experience_end = len(lines)
    
    # Find experience section boundaries
    for i, line in enumerate(lines):
        if re.match(r'^(PROFESSIONAL\s+)?EXPERIENCE', line, re.IGNORECASE):
            experience_start = i + 1
        elif experience_start > -1 and re.match(r'^(EDUCATION|SKILLS|RELEVANT\s+SKILLS)', line, re.IGNORECASE):
            experience_end = i
            break
    
    if experience_start > -1:
        experience_lines = lines[experience_start:experience_end]
        current_job = None
        
        for line in experience_lines:
            # Check if this is a job title/position line
            if (re.match(r'^[A-Z]', line) and 
                any(title in line.lower() for title in ['writer', 'editor', 'coordinator', 'manager', 'analyst', 'scientist', 'engineer', 'copywriter', 'instructor']) and
                not line.startswith('•')):
                
                # Save previous job if exists
                if current_job:
                    parsed_content["experience"].append(current_job)
                
                # Start new job
                current_job = {
                    "company": "Company",
                    "position": line.strip(),
                    "start_date": "2020-01",
                    "end_date": None,
                    "location": "",
                    "description": "",
                    "achievements": [],
                    "technologies": []
                }
            
            # Check for date range and company info
            elif current_job and re.search(r'\d{4}', line) and ('to' in line.lower() or 'present' in line.lower() or '-' in line):
                # Extract dates
                date_match = re.search(r'(\d{4}).*?(?:to|-).*?(\d{4}|Present)', line, re.IGNORECASE)
                if date_match:
                    start_year = date_match.group(1)
                    end_info = date_match.group(2)
                    current_job["start_date"] = f"{start_year}-01"
                    if end_info.lower() != 'present':
                        current_job["end_date"] = f"{end_info}-12"
                
                # Extract company and location
                remaining = re.sub(r'\d{4}.*?(?:to|-).*?(?:\d{4}|Present)', '', line, flags=re.IGNORECASE).strip()
                if remaining:
                    parts = remaining.split(',')
                    if len(parts) >= 2:
                        current_job["company"] = parts[0].strip()
                        current_job["location"] = parts[1].strip()
                    else:
                        current_job["company"] = remaining
            
            # Check for bullet points (achievements)
            elif current_job and line.startswith('•'):
                achievement = line[1:].strip()  # Remove bullet point
                if len(achievement) > 10:
                    current_job["achievements"].append(achievement)
            
            # Check for job description (first non-bullet line after position)
            elif (current_job and not current_job["description"] and 
                  len(line) > 30 and not line.startswith('•') and
                  not re.search(r'\d{4}', line)):
                current_job["description"] = line
        
        # Don't forget the last job
        if current_job:
            parsed_content["experience"].append(current_job)
    
    # Extract technologies for each job
    for job in parsed_content["experience"]:
        tech_keywords = ['Writing', 'Editing', 'Research', 'Communications', 'Python', 'SQL', 'JavaScript', 'React']
        found_techs = []
        job_text = (job["description"] + " " + " ".join(job["achievements"])).lower()
        for tech in tech_keywords:
            if tech.lower() in job_text:
                found_techs.append(tech)
        job["technologies"] = found_techs
    
    # Extract skills section with proper parsing
    skills_start = -1
    skills_end = len(lines)
    
    # Find skills section
    for i, line in enumerate(lines):
        if re.match(r'^(RELEVANT\s+)?SKILLS', line, re.IGNORECASE):
            skills_start = i + 1
        elif skills_start > -1 and re.match(r'^(EDUCATION|PROFESSIONAL\s+EXPERIENCE)', line, re.IGNORECASE):
            skills_end = i
            break
    
    if skills_start > -1:
        skills_lines = lines[skills_start:skills_end]
        current_category = "technical_skills"
        
        for line in skills_lines:
            # Check for skill categories
            if line.endswith(':') and not line.startswith('•'):
                category_name = line[:-1].strip().lower().replace(' ', '_')
                current_category = category_name
            
            # Extract individual skills from bullet points or comma-separated lists
            elif line.startswith('•') or ':' in line:
                skill_text = line
                if line.startswith('•'):
                    skill_text = line[1:].strip()
                elif ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) > 1:
                        current_category = parts[0].strip().lower().replace(' ', '_')
                        skill_text = parts[1].strip()
                
                # Parse comma-separated skills
                if skill_text:
                    skills = [s.strip() for s in skill_text.split(',') if s.strip()]
                    for skill in skills:
                        # Clean up skill name
                        skill = re.sub(r'^(and|&)\s+', '', skill)
                        if len(skill) > 2:
                            parsed_content["skills"].append({
                                "name": skill,
                                "category": current_category,
                                "proficiency_level": "intermediate"
                            })
    
    # If no skills section found, extract from text
    if not parsed_content["skills"]:
        tech_categories = {
            'programming_languages': ['Python', 'JavaScript', 'Java', 'SQL'],
            'tools': ['Tableau', 'Excel', 'PowerBI'],
            'other': ['Writing', 'Editing', 'Research', 'Communications']
        }
        
        found_skills = []
        resume_lower = resume_text.lower()
        for category, terms in tech_categories.items():
            for term in terms:
                if term.lower() in resume_lower:
                    found_skills.append({
                        "name": term,
                        "category": category,
                        "proficiency_level": "intermediate"
                    })
        
        parsed_content["skills"] = found_skills
    
    # Extract education section
    education_start = -1
    education_end = len(lines)
    
    # Find education section
    for i, line in enumerate(lines):
        if re.match(r'^EDUCATION', line, re.IGNORECASE):
            education_start = i + 1
            break
    
    if education_start > -1:
        education_lines = lines[education_start:education_end]
        
        for line in education_lines:
            # Look for degree patterns
            if any(degree in line.lower() for degree in ['b.a.', 'm.a.', 'bachelor', 'master', 'phd']):
                # Parse degree line
                parts = line.split(',')
                
                degree_info = {
                    "institution": "University",
                    "degree": "Degree",
                    "field_of_study": "Field of Study",
                    "graduation_date": "2018"
                }
                
                # Extract degree type and field
                if 'b.a.' in line.lower() or 'bachelor' in line.lower():
                    degree_info["degree"] = "Bachelor of Arts"
                elif 'm.a.' in line.lower() or 'master' in line.lower():
                    degree_info["degree"] = "Master of Arts"
                
                # Extract field after "in" or comma
                field_match = re.search(r'(?:in|,)\s+([^,]+)', line, re.IGNORECASE)
                if field_match:
                    degree_info["field_of_study"] = field_match.group(1).strip()
                
                # Extract institution from remaining parts
                if len(parts) > 1:
                    for part in parts:
                        if any(inst in part.lower() for inst in ['university', 'college', 'state']):
                            degree_info["institution"] = part.strip()
                            break
                
                parsed_content["education"].append(degree_info)
    
    # If no education section found, look for degree patterns in entire text
    if not parsed_content["education"]:
        degree_patterns = [
            r'(M\.A\.|Master.*?),\s*([^,\n]+),?\s*([^,\n]*University[^,\n]*)',
            r'(B\.A\.|Bachelor.*?),?\s*([^,\n]+),?\s*([^,\n]*University[^,\n]*)'
        ]
        
        for pattern in degree_patterns:
            match = re.search(pattern, resume_text, re.IGNORECASE)
            if match:
                degree_info = {
                    "institution": match.group(3).strip() if len(match.groups()) > 2 else "University",
                    "degree": "Master's Degree" if 'M.A.' in match.group(1) or 'Master' in match.group(1) else "Bachelor's Degree",
                    "field_of_study": match.group(2).strip() if len(match.groups()) > 1 else "Field of Study",
                    "graduation_date": "2018"
                }
                parsed_content["education"].append(degree_info)
                break
    
    return parsed_content

@app.route('/debug/resume/<resume_id>', methods=['GET'])
def debug_resume(resume_id):
    """Debug endpoint to view parsed resume JSON structure"""
    resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
    if not resume:
        return jsonify({"error": "Resume not found"}), 404
    
    return jsonify({
        "resume_id": resume_id,
        "filename": resume.get('filename', ''),
        "parsed_content": resume.get('parsed_content', {}),
        "raw_text_preview": resume.get('full_text', '')[:500] + "..." if len(resume.get('full_text', '')) > 500 else resume.get('full_text', '')
    })

@app.route('/debug/job/<job_id>', methods=['GET'])
def debug_job(job_id):
    """Debug endpoint to view parsed job JSON structure"""
    job = next((j for j in stored_jobs if j['id'] == job_id), None)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    
    return jsonify({
        "job_id": job_id,
        "filename": job.get('filename', ''),
        "parsed_content": job.get('parsed_content', {}),
        "raw_text_preview": job.get('full_text', '')[:500] + "..." if len(job.get('full_text', '')) > 500 else job.get('full_text', '')
    })

@app.route('/debug/comparison/<resume_id>/<job_id>', methods=['GET'])
def debug_comparison(resume_id, job_id):
    """Debug endpoint to view detailed comparison data"""
    resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
    job = next((j for j in stored_jobs if j['id'] == job_id), None)
    
    if not resume or not job:
        return jsonify({"error": "Resume or job not found"}), 404
    
    resume_data = resume.get('parsed_content', {})
    job_data = job.get('parsed_content', {})
    
    # Calculate skill comparison
    resume_skills = [skill["name"].lower() for skill in resume_data.get("skills", [])]
    job_skills = [skill.lower() for skill in job_data.get("required_skills", [])]
    
    matching_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
    
    # Generate improvements for debugging
    improvements = create_structured_improvements(resume_data, job_data)
    
    return jsonify({
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "improvements_generated": len(improvements) if improvements else 0,
        "improvements": improvements or [],
        "resume_summary_length": len(resume_data.get("summary", "")),
        "experience_count": len(resume_data.get("experience", [])),
        "skills_count": len(resume_data.get("skills", []))
    })

@app.route('/generate-improved-resume', methods=['POST'])
def generate_improved_resume():
    try:
        data = request.get_json()
        print(f"Received generate-improved-resume request: {data}")  # Debug logging
        
        resume_id = data.get('resume_id')
        job_id = data.get('job_id')
        applied_improvements = data.get('applied_improvements', {})
        
        if not resume_id or not job_id:
            return jsonify({"error": "Resume ID and Job ID are required"}), 400
        
        # Find original resume
        original_resume = next((r for r in stored_resumes if r['id'] == resume_id), None)
        if not original_resume:
            return jsonify({"error": "Original resume not found"}), 404
        
        # Start with the complete original parsed content (preserves ALL information)
        improved_content = original_resume.get('parsed_content', {}).copy()
        
        print(f"Original content: {improved_content}")  # Debug logging
        
        # Apply improvements to the structured content while preserving everything else
        for improvement_id, improved_text in applied_improvements.items():
            print(f"Applying improvement {improvement_id}: {improved_text[:100]}...")  # Debug logging
            
            # Determine which section this improvement targets
            if "summary" in improvement_id.lower() or any(indicator in improved_text.lower() for indicator in ['experienced professional', 'results-driven professional']):
                # Replace summary but keep everything else
                improved_content["summary"] = improved_text
            
            elif "skills" in improvement_id.lower() or "Technical Skills:" in improved_text:
                # Enhance skills section
                if "Technical Skills:" in improved_text:
                    # Parse new skills from improvement text
                    skills_text = improved_text.replace("Technical Skills:", "").split("|")[0]
                    skill_names = [s.strip() for s in skills_text.split(",")]
                    
                    # Add new skills while preserving existing ones
                    existing_skill_names = [s["name"].lower() for s in improved_content.get("skills", [])]
                    for skill_name in skill_names:
                        if skill_name and skill_name.lower() not in existing_skill_names:
                            improved_content["skills"].append({
                                "name": skill_name.title(),
                                "category": "technical",
                                "proficiency_level": "intermediate"
                            })
                else:
                    # If it's a contextual skills improvement, add to experience description
                    if improved_content.get("experience") and len(improved_content["experience"]) > 0:
                        if improved_content["experience"][0]["description"]:
                            improved_content["experience"][0]["description"] += f". {improved_text}"
                        else:
                            improved_content["experience"][0]["description"] = improved_text
            
            elif "experience" in improvement_id.lower():
                # Enhance experience section
                if improved_content.get("experience") and len(improved_content["experience"]) > 0:
                    # Check if this is replacing existing content or adding achievements
                    current_exp = improved_content["experience"][0]
                    
                    # If it looks like an achievement, add it to achievements
                    if any(word in improved_text.lower() for word in ['achieved', 'delivered', 'improved', 'led', 'managed', 'resulted']):
                        if "achievements" not in current_exp:
                            current_exp["achievements"] = []
                        current_exp["achievements"].append(improved_text)
                    else:
                        # Replace or enhance description
                        if current_exp.get("description"):
                            # If current description looks incomplete, replace it
                            if len(current_exp["description"]) < 50:
                                current_exp["description"] = improved_text
                            else:
                                # Otherwise enhance it
                                current_exp["description"] = f"{current_exp['description']}. {improved_text}"
                        else:
                            current_exp["description"] = improved_text
                else:
                    # Create new experience entry if none exists
                    improved_content["experience"] = [{
                        "company": "Current/Previous Company",
                        "position": "Professional Role",
                        "start_date": "2022-01",
                        "end_date": None,
                        "location": "Remote",
                        "description": improved_text,
                        "achievements": [],
                        "technologies": []
                    }]
        
        # Create improved resume
        improved_resume_id = str(uuid.uuid4())
        improved_resume = {
            "id": improved_resume_id,
            "original_resume_id": resume_id,
            "job_id": job_id,
            "applied_improvements": applied_improvements,
            "improved_content": improved_content,
            "improvement_score": len(applied_improvements) * 5,  # Simple calculation
            "created_at": datetime.now().isoformat()
        }
        
        stored_improved_resumes.append(improved_resume)
        
        result = {
            "improved_resume_id": improved_resume_id,
            "improvement_score": improved_resume["improvement_score"],
            "applied_improvements_count": len(applied_improvements)
        }
        print(f"Generated improved resume: {result}")  # Debug logging
        return jsonify(result)
    
    except Exception as e:
        print(f"Error in generate_improved_resume: {str(e)}")  # Debug logging
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/improved-resume/<resume_id>')
def get_improved_resume(resume_id):
    improved_resume = next((r for r in stored_improved_resumes if r['id'] == resume_id), None)
    if not improved_resume:
        return jsonify({"error": "Improved resume not found"}), 404
    
    return jsonify({"improved_resume": improved_resume})

@app.route('/generate-pdf/<resume_id>', methods=['POST'])
def generate_resume_pdf(resume_id):
    # Find improved resume
    improved_resume = next((r for r in stored_improved_resumes if r['id'] == resume_id), None)
    if not improved_resume:
        return jsonify({"error": "Improved resume not found"}), 404
    
    # In production, this would generate an actual PDF using libraries like ReportLab or WeasyPrint
    # For now, return a mock response
    pdf_url = f"/download-pdf/{resume_id}"
    
    return jsonify({
        "pdf_url": pdf_url,
        "download_ready": True,
        "filename": f"improved_resume_{resume_id[:8]}.pdf"
    })

@app.route('/health')
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=2132, debug=True)
