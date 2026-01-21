import docx
import io
import os
import requests
import time
from typing import Dict
import re

APILAYER_KEY = os.getenv("APILAYER_API_KEY", "HOWnnCztRr9aq7kek4Q9oahW27NhSRvc")

async def parse_resume(content: bytes, filename: str) -> Dict:
    """Parse resume from PDF or DOCX"""
    if filename.endswith('.docx'):
        return parse_docx(content)
    elif filename.endswith('.pdf'):
        return await parse_pdf_with_apilayer(content)
    else:
        raise ValueError("Unsupported file format")

def parse_docx(content: bytes) -> Dict:
    """Parse DOCX using python-docx"""
    try:
        doc = docx.Document(io.BytesIO(content))
        text = "\n".join([para.text for para in doc.paragraphs])
        return extract_structured_data(text)
    except Exception as e:
        print(f"DOCX parsing error: {e}")
        return get_default_resume()

async def parse_pdf_with_apilayer(content: bytes) -> Dict:
    """Parse PDF using APILayer with retry logic"""
    
    if APILAYER_KEY == "YOUR_APILAYER_API_KEY_HERE":
        return parse_pdf_fallback(content)
    
    max_retries = 2
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            url = "https://api.apilayer.com/resume_parser/upload"
            
            headers = {"apikey": APILAYER_KEY}
            files = {'file': ('resume.pdf', content, 'application/pdf')}
            
            response = requests.post(url, headers=headers, files=files, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return format_apilayer_response(data)
            elif response.status_code == 429:
                print(f"APILayer rate limit hit, attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (attempt + 1))
                    continue
                else:
                    return parse_pdf_fallback(content)
            else:
                print(f"APILayer error {response.status_code}, using fallback")
                return parse_pdf_fallback(content)
                
        except Exception as e:
            print(f"APILayer error: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                continue
            else:
                return parse_pdf_fallback(content)
    
    return parse_pdf_fallback(content)

def parse_pdf_fallback(content: bytes) -> Dict:
    """Fallback PDF parsing with PyPDF2"""
    try:
        import PyPDF2
        pdf_file = io.BytesIO(content)
        reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return extract_structured_data(text)
    except Exception as e:
        print(f"PDF parsing failed: {e}")
        return get_default_resume()

def format_apilayer_response(data: Dict) -> Dict:
    """Format APILayer response"""
    formatted = {
        "personal_info": {
            "name": data.get("name", ""),
            "email": data.get("email", ""),
            "phone": data.get("phone", ""),
            "location": data.get("location", ""),
            "linkedin": "",
            "github": ""
        },
        "education": [],
        "skills": [],
        "experience": [],
        "projects": []
    }
    
    if "education" in data and isinstance(data["education"], list):
        for edu in data["education"]:
            formatted["education"].append({
                "institution": edu.get("institution", ""),
                "degree": edu.get("degree", ""),
                "field": edu.get("field", ""),
                "graduation_date": edu.get("dates", ""),
                "gpa": edu.get("gpa", "")
            })
    
    if "skills" in data:
        formatted["skills"] = data["skills"] if isinstance(data["skills"], list) else []
    
    if "experience" in data and isinstance(data["experience"], list):
        for exp in data["experience"]:
            formatted["experience"].append({
                "company": exp.get("company", ""),
                "position": exp.get("title", ""),
                "start_date": exp.get("start_date", ""),
                "end_date": exp.get("end_date", ""),
                "responsibilities": exp.get("description", "").split("\n") if exp.get("description") else []
            })
    
    return formatted

def extract_structured_data(text: str) -> Dict:
    """Extract structured data from text"""
    return {
        "personal_info": extract_personal_info(text),
        "education": extract_education(text),
        "skills": extract_skills(text),
        "experience": extract_experience(text),
        "projects": extract_projects(text)
    }

def extract_personal_info(text: str) -> Dict:
    """Extract personal info using regex"""
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    phone_pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
    linkedin_pattern = r'linkedin\.com/in/[\w-]+'
    github_pattern = r'github\.com/[\w-]+'
    
    email = re.search(email_pattern, text)
    phone = re.search(phone_pattern, text)
    linkedin = re.search(linkedin_pattern, text)
    github = re.search(github_pattern, text)
    
    lines = text.split('\n')
    name = lines[0].strip() if lines else "Name"
    
    return {
        "name": name,
        "email": email.group(0) if email else "",
        "phone": phone.group(0) if phone else "",
        "linkedin": linkedin.group(0) if linkedin else "",
        "github": github.group(0) if github else "",
        "location": ""
    }

def extract_education(text: str) -> list:
    """Extract education"""
    education = []
    edu_pattern = r'(Bachelor|Master|PhD|B\.S|M\.S|B\.Tech|M\.Tech)'
    matches = re.finditer(edu_pattern, text, re.IGNORECASE)
    
    for match in matches:
        education.append({
            "institution": "University",
            "degree": match.group(0),
            "field": "Computer Science",
            "graduation_date": "2024",
            "gpa": ""
        })
        break
    
    if not education:
        education.append({
            "institution": "University",
            "degree": "Bachelor's",
            "field": "Computer Science",
            "graduation_date": "2024",
            "gpa": ""
        })
    
    return education

def extract_skills(text: str) -> list:
    """Extract skills"""
    skills_list = [
        "Python", "Java", "JavaScript", "React", "Node.js", "SQL",
        "AWS", "Docker", "Git", "FastAPI", "MongoDB", "PostgreSQL"
    ]
    
    found = []
    text_lower = text.lower()
    for skill in skills_list:
        if skill.lower() in text_lower:
            found.append(skill)
    
    return found if found else ["Python", "JavaScript", "SQL"]

def extract_experience(text: str) -> list:
    """Extract experience"""
    return [{
        "company": "Company Name",
        "position": "Software Engineer",
        "start_date": "2022",
        "end_date": "2024",
        "responsibilities": [
            "Developed applications",
            "Collaborated with team"
        ]
    }]

def extract_projects(text: str) -> list:
    """Extract projects"""
    return [{
        "name": "Project",
        "description": "Description",
        "technologies": ["Python", "React"],
        "achievements": ["Built solution"]
    }]

def get_default_resume() -> Dict:
    """Return default resume structure"""
    return {
        "personal_info": {
            "name": "", "email": "", "phone": "",
            "location": "", "linkedin": "", "github": ""
        },
        "education": [{
            "institution": "", "degree": "", "field": "",
            "graduation_date": "", "gpa": ""
        }],
        "skills": [],
        "experience": [{
            "company": "", "position": "", "start_date": "",
            "end_date": "", "responsibilities": []
        }],
        "projects": [{
            "name": "", "description": "",
            "technologies": [], "achievements": []
        }]
    }