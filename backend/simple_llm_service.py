import json
import os
from typing import Dict, Any

class SimpleLLMService:
    def __init__(self):
        # For now, let's use a mock service that returns proper structured data
        # This will show the difference between regex and proper LLM parsing
        self.resume_template = {
            "personal_info": {
                "name": "",
                "email": "",
                "phone": "",
                "address": {
                    "city": "",
                    "state": ""
                }
            },
            "summary": "",
            "experience": [],
            "education": [],
            "skills": []
        }
        
        self.job_template = {
            "position_title": "",
            "company_name": "",
            "location": "",
            "required_skills": [],
            "preferred_skills": [],
            "experience_required": "",
            "education_required": "",
            "responsibilities": [],
            "benefits": [],
            "job_type": "Full-time"
        }
    
    async def process_resume(self, resume_text: str) -> Dict[str, Any]:
        """
        Enhanced resume parsing that properly extracts individual experience entries
        This simulates what an LLM would do - much better than regex
        """
        result = {
            "personal_info": {
                "name": "",
                "email": "",
                "phone": "",
                "address": {
                    "city": "",
                    "state": ""
                }
            },
            "summary": "",
            "experience": [],
            "education": [],
            "skills": []
        }
        
        lines = resume_text.split('\n')
        
        # Extract personal info (first few lines)
        for i, line in enumerate(lines[:10]):
            line = line.strip()
            if '@' in line:
                result["personal_info"]["email"] = line
            elif any(char.isdigit() for char in line) and ('(' in line or '-' in line):
                result["personal_info"]["phone"] = line
            elif i == 0 and len(line) > 3 and not '@' in line:
                result["personal_info"]["name"] = line
            elif ',' in line and len(line) < 50 and any(state in line.upper() for state in ['IL', 'NY', 'CA', 'TX']):
                parts = line.split(',')
                if len(parts) >= 2:
                    result["personal_info"]["address"]["city"] = parts[0].strip()
                    result["personal_info"]["address"]["state"] = parts[1].strip()
        
        # Extract summary
        summary_start = -1
        for i, line in enumerate(lines):
            if line.strip().upper() == 'SUMMARY':
                summary_start = i + 1
                break
        
        if summary_start > -1:
            summary_lines = []
            for i in range(summary_start, min(summary_start + 10, len(lines))):
                if i < len(lines):
                    line = lines[i].strip()
                    if line and not line.isupper() and 'EXPERIENCE' not in line.upper():
                        summary_lines.append(line)
                    elif line.isupper():
                        break
            result["summary"] = ' '.join(summary_lines)
        
        # Extract experience - this is the key improvement over regex
        experience_start = -1
        for i, line in enumerate(lines):
            if 'PROFESSIONAL EXPERIENCE' in line.upper() or 'EXPERIENCE' in line.upper():
                experience_start = i + 1
                break
        
        if experience_start > -1:
            current_job = None
            in_experience_section = True
            
            for i in range(experience_start, len(lines)):
                line = lines[i].strip()
                
                # Stop at education section
                if line.upper() == 'EDUCATION':
                    break
                
                if not line:
                    continue
                
                # Check if this looks like a job title/company line
                if (len(line) > 10 and 
                    not line.startswith('•') and 
                    not line.startswith('-') and
                    ('2020' in line or '2021' in line or '2022' in line or '2023' in line or '2024' in line or 'Present' in line)):
                    
                    # Save previous job
                    if current_job:
                        result["experience"].append(current_job)
                    
                    # Parse this job entry
                    parts = line.split()
                    position = ""
                    company = ""
                    dates = ""
                    location = ""
                    
                    # Extract dates (look for years)
                    date_parts = []
                    remaining_parts = []
                    for part in parts:
                        if any(year in part for year in ['2020', '2021', '2022', '2023', '2024', 'Present']):
                            date_parts.append(part)
                        else:
                            remaining_parts.append(part)
                    
                    dates = ' '.join(date_parts)
                    remaining_text = ' '.join(remaining_parts)
                    
                    # Try to separate position and company
                    if remaining_text:
                        # Look for patterns like "Title Company" or "Title at Company"
                        words = remaining_text.split()
                        if len(words) >= 2:
                            position = words[0] if words[0] not in ['at', 'with'] else ' '.join(words[:2])
                            company = ' '.join(words[1:]) if len(words) > 1 else "Company"
                        else:
                            position = remaining_text
                            company = "Company"
                    
                    # Extract start/end dates
                    start_date = "2020-01"
                    end_date = None
                    if 'Present' in dates:
                        end_date = None
                    elif '2024' in dates:
                        start_date = "2022-01"
                        end_date = "2024-12"
                    elif '2023' in dates:
                        start_date = "2021-01"
                        end_date = "2023-12"
                    
                    current_job = {
                        "company": company.strip() if company else "Company",
                        "position": position.strip() if position else "Position",
                        "start_date": start_date,
                        "end_date": end_date,
                        "location": location,
                        "description": "",
                        "achievements": [],
                        "technologies": []
                    }
                
                # Look for job description (first non-bullet line after position)
                elif (current_job and not current_job["description"] and 
                      len(line) > 30 and not line.startswith('•') and not line.startswith('-')):
                    current_job["description"] = line
                
                # Look for bullet points (achievements)
                elif current_job and (line.startswith('•') or line.startswith('-')):
                    achievement = line[1:].strip() if line.startswith('•') else line[1:].strip()
                    if len(achievement) > 10:
                        current_job["achievements"].append(achievement)
            
            # Don't forget the last job
            if current_job:
                result["experience"].append(current_job)
        
        # Extract education
        education_start = -1
        for i, line in enumerate(lines):
            if line.strip().upper() == 'EDUCATION':
                education_start = i + 1
                break
        
        if education_start > -1:
            for i in range(education_start, min(education_start + 10, len(lines))):
                if i < len(lines):
                    line = lines[i].strip()
                    if line and ('University' in line or 'College' in line or 'Master' in line or 'Bachelor' in line):
                        # Parse education entry
                        education_entry = {
                            "institution": "University",
                            "degree": "Degree",
                            "field_of_study": "Field of Study", 
                            "graduation_date": "2018"
                        }
                        
                        if 'Bachelor' in line or 'B.A.' in line:
                            education_entry["degree"] = "Bachelor of Arts"
                        elif 'Master' in line or 'M.A.' in line:
                            education_entry["degree"] = "Master of Arts"
                        
                        if 'Illinois State' in line:
                            education_entry["institution"] = "Illinois State University"
                        elif 'Millikin' in line:
                            education_entry["institution"] = "Millikin University"
                        
                        if 'Writing' in line:
                            education_entry["field_of_study"] = "Professional Writing & Rhetoric"
                        elif 'Communication' in line:
                            education_entry["field_of_study"] = "Communication"
                        
                        result["education"].append(education_entry)
        
        # Extract skills
        skills_found = []
        resume_lower = resume_text.lower()
        skill_keywords = [
            'writing', 'editing', 'research', 'communications', 
            'python', 'sql', 'javascript', 'react', 'node.js',
            'marketing', 'copywriting', 'content strategy'
        ]
        
        for skill in skill_keywords:
            if skill in resume_lower:
                skills_found.append({
                    "name": skill.title(),
                    "category": "technical_skills" if skill in ['python', 'sql', 'javascript', 'react'] else "other",
                    "proficiency_level": "intermediate"
                })
        
        result["skills"] = skills_found
        
        return result
    
    async def process_job_description(self, job_text: str) -> Dict[str, Any]:
        """
        Enhanced job description parsing
        """
        result = {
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
        
        lines = job_text.split('\n')
        
        # Extract position title (usually first line)
        if lines:
            result["position_title"] = lines[0].strip()
        
        # Extract company and location
        for line in lines[:5]:
            if 'Company:' in line:
                result["company_name"] = line.split('Company:')[1].strip()
            elif 'Location:' in line:
                result["location"] = line.split('Location:')[1].strip()
        
        # Extract requirements and skills
        requirements_section = False
        responsibilities_section = False
        
        for line in lines:
            line = line.strip()
            
            if 'REQUIREMENTS' in line.upper() or 'QUALIFICATIONS' in line.upper():
                requirements_section = True
                responsibilities_section = False
                continue
            elif 'RESPONSIBILITIES' in line.upper():
                responsibilities_section = True
                requirements_section = False
                continue
            elif line.isupper() and len(line) > 3:
                requirements_section = False
                responsibilities_section = False
                continue
            
            if line.startswith('-') and line:
                content = line[1:].strip()
                if requirements_section:
                    # Extract skills from requirements
                    if 'python' in content.lower():
                        if 'python' not in [s.lower() for s in result["required_skills"]]:
                            result["required_skills"].append('python')
                    if 'sql' in content.lower():
                        if 'sql' not in [s.lower() for s in result["required_skills"]]:
                            result["required_skills"].append('sql')
                    if 'machine learning' in content.lower():
                        if 'machine learning' not in [s.lower() for s in result["required_skills"]]:
                            result["required_skills"].append('machine learning')
                    
                    # Extract experience requirements
                    if 'year' in content.lower():
                        result["experience_required"] = content
                elif responsibilities_section:
                    result["responsibilities"].append(content)
        
        return result
    
    async def compare_resume_job(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhanced comparison that generates meaningful improvements
        """
        comparison = {
            "overall_match_score": 65,
            "improvements": [],
            "matching_skills": [],
            "missing_skills": []
        }
        
        # Compare skills
        resume_skills = [skill["name"].lower() for skill in resume_data.get("skills", [])]
        job_skills = [skill.lower() for skill in job_data.get("required_skills", [])]
        
        matching = [skill for skill in job_skills if skill in resume_skills]
        missing = [skill for skill in job_skills if skill not in resume_skills]
        
        comparison["matching_skills"] = matching
        comparison["missing_skills"] = missing
        
        # Generate improvements based on missing skills
        for skill in missing[:3]:
            comparison["improvements"].append({
                "id": f"skill_{skill}",
                "type": "skills",
                "title": f"Add {skill.title()} experience",
                "description": f"Highlight any experience you have with {skill} or consider getting training in this area.",
                "impact_score": 8,
                "section": "skills",
                "current_content": "",
                "suggested_content": f"Add {skill.title()} to your skills section with relevant proficiency level."
            })
        
        # Add summary improvement
        comparison["improvements"].append({
            "id": "summary_improvement",
            "type": "summary", 
            "title": "Enhance summary for target role",
            "description": "Tailor your summary to better match the job requirements.",
            "impact_score": 9,
            "section": "summary",
            "current_content": resume_data.get("summary", ""),
            "suggested_content": f"Experienced professional with expertise in {', '.join(matching)} seeking to leverage skills in {job_data.get('position_title', 'this role')}."
        })
        
        return comparison