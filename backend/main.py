from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
import json
import os

from services.parser import parse_resume
from services.ats_scorer import calculate_ats_score
from services.ai_enhancer import enhance_resume_content
from services.resume_generator import generate_pdf, generate_docx

app = FastAPI(title="AI Resume Builder API")

os.makedirs("outputs", exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PersonalInfo(BaseModel):
    name: str
    email: str
    phone: str
    location: Optional[str] = ""
    linkedin: Optional[str] = ""
    github: Optional[str] = ""

class Education(BaseModel):
    institution: str
    degree: str
    field: str
    graduation_date: str
    gpa: Optional[str] = ""

class Experience(BaseModel):
    company: str
    position: str
    start_date: str
    end_date: str
    responsibilities: List[str]

class Project(BaseModel):
    name: str
    description: str
    technologies: List[str]
    achievements: List[str]

class ManualResumeData(BaseModel):
    personal_info: PersonalInfo
    education: List[Education]
    skills: List[str]
    experience: List[Experience]
    projects: List[Project]
    target_job_description: Optional[str] = ""

class EnhanceRequest(BaseModel):
    resume_data: dict
    target_job_description: Optional[str] = ""
    template: str = "modern"

@app.post("/api/parse-resume")
async def parse_uploaded_resume(file: UploadFile = File(...)):
    """Parse uploaded PDF or DOCX resume"""
    try:
        if not file.filename.endswith(('.pdf', '.docx')):
            raise HTTPException(400, "Only PDF and DOCX files supported")
        
        content = await file.read()
        parsed_data = await parse_resume(content, file.filename)
        return {"success": True, "data": parsed_data}
    except Exception as e:
        raise HTTPException(500, f"Parsing failed: {str(e)}")

@app.post("/api/calculate-ats-score")
async def get_ats_score(resume_data: dict):
    """Calculate ATS score using Extracta Labs API"""
    try:
        score_data = await calculate_ats_score(resume_data)
        return {"success": True, "score": score_data}
    except Exception as e:
        raise HTTPException(500, f"ATS scoring failed: {str(e)}")

@app.post("/api/enhance-resume")
async def enhance_resume(request: EnhanceRequest):
    """Enhance resume content using Gemini API"""
    try:
        enhanced_data = await enhance_resume_content(
            request.resume_data,
            request.target_job_description
        )
        return {"success": True, "enhanced_data": enhanced_data}
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "quota" in error_msg.lower():
            raise HTTPException(429, "API rate limit reached. Please wait a moment and try again.")
        elif "GEMINI_API_KEY" in error_msg:
            raise HTTPException(500, "AI service not configured. Please contact administrator.")
        else:
            raise HTTPException(500, f"Enhancement failed: {error_msg}")

@app.post("/api/generate-resume")
async def generate_resume(
    resume_data: dict,
    template: str = "modern",
    format: str = "pdf"
):
    """Generate final resume in PDF or DOCX"""
    try:
        if format == "pdf":
            filepath = await generate_pdf(resume_data, template)
            media_type = 'application/pdf'
        else:
            filepath = await generate_docx(resume_data, template)
            media_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        
        if not os.path.exists(filepath):
            raise HTTPException(500, f"File generation failed - file not created")
        
        return FileResponse(
            filepath,
            media_type=media_type,
            filename=f"resume.{format}"
        )
    except Exception as e:
        error_msg = str(e)
        if "pdflatex" in error_msg or "LaTeX" in error_msg:
            # LaTeX failed, try DOCX instead
            try:
                filepath = await generate_docx(resume_data, template)
                if os.path.exists(filepath):
                    return FileResponse(
                        filepath,
                        media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                        filename="resume.docx"
                    )
            except:
                pass
        raise HTTPException(500, f"Generation failed: {error_msg}")

@app.post("/api/manual-input")
async def process_manual_input(data: ManualResumeData):
    """Process manually entered resume data"""
    try:
        resume_dict = data.dict()
        return {"success": True, "data": resume_dict}
    except Exception as e:
        raise HTTPException(500, f"Processing failed: {str(e)}")

@app.get("/api/templates")
async def get_templates():
    """Get available LaTeX templates"""
    templates = [
        {"id": "modern", "name": "Modern Professional"},
        {"id": "autocv", "name": "AutoCV Template"},
        {"id": "classic", "name": "Classic ATS"}
    ]
    return {"success": True, "templates": templates}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)