from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class PersonalInfo(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    linkedin: Optional[str] = None
    website: Optional[str] = None

class Experience(BaseModel):
    company: str
    position: str
    start_date: str
    end_date: Optional[str] = None
    description: str
    achievements: List[str] = []
    skills_used: List[str] = []

class Education(BaseModel):
    institution: str
    degree: str
    field_of_study: str
    graduation_date: Optional[str] = None
    gpa: Optional[str] = None

class Skill(BaseModel):
    name: str
    category: str
    proficiency_level: Optional[str] = None

class Certification(BaseModel):
    name: str
    issuer: str
    date_earned: Optional[str] = None
    expiry_date: Optional[str] = None

class ResumeModel(BaseModel):
    id: Optional[str] = None
    personal_info: PersonalInfo
    summary: Optional[str] = None
    experience: List[Experience] = []
    education: List[Education] = []
    skills: List[Skill] = []
    certifications: List[Certification] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class Requirement(BaseModel):
    requirement: str
    type: str  # required, preferred, nice_to_have
    category: str  # technical, soft_skill, experience, education

class JobDescriptionModel(BaseModel):
    id: Optional[str] = None
    company: str
    position: str
    location: Optional[str] = None
    salary_range: Optional[str] = None
    job_type: Optional[str] = None  # full-time, part-time, contract
    description: str
    requirements: List[Requirement] = []
    responsibilities: List[str] = []
    benefits: List[str] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class MatchScore(BaseModel):
    overall_score: float
    technical_skills_score: float
    experience_score: float
    education_score: float
    soft_skills_score: float

class Gap(BaseModel):
    category: str
    missing_skill: str
    importance: str  # critical, important, nice_to_have
    suggestion: str

class ComparisonResult(BaseModel):
    id: Optional[str] = None
    resume_id: str
    job_id: str
    match_score: MatchScore
    matching_skills: List[str] = []
    missing_skills: List[str] = []
    gaps: List[Gap] = []
    recommendations: List[str] = []
    created_at: Optional[datetime] = None