import os
import requests
import time
import re
from typing import Dict

SHARPAPI_KEY = os.getenv("SHARPAPI_API_KEY", "tA14dxe9MfY4mfEQuB05JjXG3imaAAbg3QlQOSS7")

async def calculate_ats_score(resume_data: Dict) -> Dict:
    """Calculate ATS score with SharpAPI or fallback"""
    
    if SHARPAPI_KEY == "YOUR_SHARPAPI_API_KEY_HERE":
        return local_ats_score(resume_data)
    
    max_retries = 2
    retry_delay = 20
    
    for attempt in range(max_retries):
        try:
            resume_text = format_resume_for_ats(resume_data)
            
            # SharpAPI HR Resume Parse endpoint
            url = "https://sharpapi.com/api/v1/hr/parse_resume"
            
            headers = {
                "Authorization": f"Bearer {SHARPAPI_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {"content": resume_text}
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                # SharpAPI returns job status URL
                if result.get("status_url"):
                    status_url = result["status_url"]
                    
                    # Poll for results (max 20 seconds)
                    for _ in range(10):
                        time.sleep(3)
                        status_resp = requests.get(status_url, headers=headers)
                        
                        if status_resp.status_code == 200:
                            status_data = status_resp.json()
                            
                            if status_data.get("status") == "success":
                                return format_sharpapi_score(status_data.get("result", {}), resume_data)
                            elif status_data.get("status") == "failed":
                                return local_ats_score(resume_data)
                    
                    # Timeout
                    return local_ats_score(resume_data)
                else:
                    return local_ats_score(resume_data)
                    
            elif response.status_code == 429:
                print(f"SharpAPI rate limit, attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (attempt + 1))
                    continue
                else:
                    return local_ats_score(resume_data)
            else:
                return local_ats_score(resume_data)
                
        except Exception as e:
            print(f"SharpAPI error: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                continue
            else:
                return local_ats_score(resume_data)
    
    return local_ats_score(resume_data)

def format_sharpapi_score(api_result: Dict, resume_data: Dict) -> Dict:
    """Format SharpAPI result to score"""
    
    score = 0
    feedback = []
    
    # Extract data from SharpAPI result
    parsed = api_result.get("data", {})
    
    # Contact (15 points)
    contact_score = 0
    if parsed.get("email"): contact_score += 5
    if parsed.get("phone"): contact_score += 5
    if parsed.get("linkedin") or parsed.get("github"): contact_score += 5
    score += contact_score
    
    # Education (15 points)
    education = parsed.get("education", [])
    education_score = min(len(education) * 8, 15)
    score += education_score
    
    # Skills (25 points)
    skills = parsed.get("skills", [])
    if len(skills) >= 8:
        skills_score = 25
    elif len(skills) >= 5:
        skills_score = 18
        feedback.append("Add more skills")
    else:
        skills_score = 10
        feedback.append("Add at least 8 skills")
    score += skills_score
    
    # Experience (30 points)
    experience = parsed.get("experience", [])
    experience_score = min(len(experience) * 15, 30)
    score += experience_score
    
    # Projects (15 points)
    projects = resume_data.get("projects", [])
    projects_score = min(len(projects) * 8, 15)
    score += projects_score
    
    return {
        "overall_score": score,
        "max_score": 100,
        "percentage": round(score, 1),
        "feedback": feedback,
        "category_scores": {
            "contact_information": contact_score,
            "education": education_score,
            "skills": skills_score,
            "experience": experience_score,
            "projects": projects_score
        },
        "improvement_areas": feedback,
        "grade": get_grade(score)
    }

def local_ats_score(resume_data: Dict) -> Dict:
    """Local ATS scoring algorithm"""
    
    score = 0
    feedback = []
    
    # Contact (15 points)
    contact_score = 0
    personal = resume_data.get("personal_info", {})
    
    if personal.get("email") and "@" in personal["email"]:
        contact_score += 5
    else:
        feedback.append("Add valid email")
    
    if personal.get("phone"):
        contact_score += 5
    else:
        feedback.append("Add phone number")
    
    if personal.get("linkedin") or personal.get("github"):
        contact_score += 5
    else:
        feedback.append("Add LinkedIn/GitHub")
    
    score += contact_score
    
    # Education (15 points)
    education = resume_data.get("education", [])
    education_score = 0
    if education and len(education) > 0:
        education_score += 10
        if any(e.get("gpa") for e in education):
            education_score += 5
    else:
        feedback.append("Add education")
    score += education_score
    
    # Skills (25 points)
    skills = resume_data.get("skills", [])
    if len(skills) >= 8:
        skills_score = 25
    elif len(skills) >= 5:
        skills_score = 18
        feedback.append("Add more skills (8-12 recommended)")
    elif len(skills) >= 3:
        skills_score = 12
        feedback.append("Add more skills")
    else:
        skills_score = 5
        feedback.append("Add technical skills")
    score += skills_score
    
    # Experience (30 points)
    experience = resume_data.get("experience", [])
    experience_score = 0
    if experience and len(experience) > 0:
        experience_score += 15
        
        # Check for numbers/metrics
        has_metrics = False
        for exp in experience:
            for resp in exp.get("responsibilities", []):
                if re.search(r'\d+', resp):
                    has_metrics = True
                    break
        
        if has_metrics:
            experience_score += 10
        else:
            feedback.append("Add quantifiable metrics (%, numbers)")
        
        # Check for action verbs
        action_verbs = ['developed', 'built', 'led', 'managed', 'improved', 'created']
        has_verbs = any(
            any(verb in resp.lower() for verb in action_verbs)
            for exp in experience
            for resp in exp.get("responsibilities", [])
        )
        if has_verbs:
            experience_score += 5
        else:
            feedback.append("Start bullets with action verbs")
    else:
        feedback.append("Add work experience")
    score += experience_score
    
    # Projects (15 points)
    projects = resume_data.get("projects", [])
    projects_score = 0
    if projects and len(projects) > 0:
        projects_score += 10
        if any(p.get("technologies") for p in projects):
            projects_score += 5
    else:
        feedback.append("Add 2-3 projects")
    score += projects_score
    
    return {
        "overall_score": score,
        "max_score": 100,
        "percentage": round(score, 1),
        "feedback": feedback[:5],
        "category_scores": {
            "contact_information": contact_score,
            "education": education_score,
            "skills": skills_score,
            "experience": experience_score,
            "projects": projects_score
        },
        "improvement_areas": feedback,
        "grade": get_grade(score)
    }

def get_grade(score: float) -> str:
    """Get grade from score"""
    if score >= 90: return "A+"
    elif score >= 80: return "A"
    elif score >= 70: return "B"
    elif score >= 60: return "C"
    else: return "D"

def format_resume_for_ats(resume_data: Dict) -> str:
    """Format resume as text"""
    parts = []
    
    personal = resume_data.get("personal_info", {})
    parts.append(personal.get("name", ""))
    parts.append(f"{personal.get('email', '')} | {personal.get('phone', '')}")
    
    parts.append("\n\nEDUCATION")
    for edu in resume_data.get("education", []):
        parts.append(f"{edu.get('degree', '')} in {edu.get('field', '')}")
        parts.append(f"{edu.get('institution', '')} - {edu.get('graduation_date', '')}")
    
    skills = resume_data.get("skills", [])
    if skills:
        parts.append("\n\nSKILLS")
        parts.append(", ".join(skills))
    
    parts.append("\n\nEXPERIENCE")
    for exp in resume_data.get("experience", []):
        parts.append(f"{exp.get('position', '')} at {exp.get('company', '')}")
        parts.append(f"{exp.get('start_date', '')} - {exp.get('end_date', '')}")
        for resp in exp.get("responsibilities", []):
            parts.append(f"• {resp}")
    
    parts.append("\n\nPROJECTS")
    for proj in resume_data.get("projects", []):
        parts.append(proj.get("name", ""))
        parts.append(proj.get("description", ""))
        for ach in proj.get("achievements", []):
            parts.append(f"• {ach}")
    
    return "\n".join(parts)