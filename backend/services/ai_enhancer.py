import google.generativeai as genai
import os
import json
import time
from typing import Dict, Optional

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyAEgJwPWliyBPGMhVhVJJtVaeisQUpEbpc")
genai.configure(api_key=GEMINI_API_KEY)

async def enhance_resume_content(resume_data: Dict, target_job_description: Optional[str] = "") -> Dict:
    """Enhance resume with Gemini API"""
    
    if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        raise Exception("GEMINI_API_KEY not configured")
    
    model = genai.GenerativeModel('gemini-2.5-flash')
    enhanced_data = resume_data.copy()
    
    # Rate limiting: 1 request per 4 seconds (15 requests/minute limit)
    
    # Enhance experience
    if "experience" in resume_data and resume_data["experience"]:
        time.sleep(4)  # Rate limit
        enhanced_data["experience"] = enhance_experience(model, resume_data["experience"], target_job_description)
    
    # Enhance projects
    if "projects" in resume_data and resume_data["projects"]:
        time.sleep(10)  # Rate limit
        enhanced_data["projects"] = enhance_projects(model, resume_data["projects"], target_job_description)
    
    # Optimize skills
    if "skills" in resume_data and target_job_description and len(target_job_description) > 20:
        time.sleep(4)  # Rate limit
        enhanced_data["skills"] = optimize_skills(model, resume_data["skills"], target_job_description)
    
    return enhanced_data

def enhance_experience(model, experience_list: list, job_desc: str) -> list:
    """Enhance work experience"""
    enhanced = []
    
    for idx, exp in enumerate(experience_list):
        if idx > 0:
            time.sleep(15)  # Rate limit between items
        
        responsibilities = exp.get("responsibilities", [])
        if not responsibilities:
            enhanced.append(exp)
            continue
        
        prompt = f"""Enhance these work experience bullet points. Make them achievement-focused with quantifiable metrics.

Current bullets:
{json.dumps(responsibilities)}

Rules:
1. Start with action verbs (Developed, Led, Improved, etc.)
2. Add metrics/numbers (%, time, scale)
3. Focus on impact and results
4. Keep concise (1-2 lines each)
5. ATS-friendly language

Return ONLY a JSON array: ["bullet1", "bullet2", ...]"""
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = model.generate_content(prompt)
                text = response.text.strip()
                
                # Clean response
                if '```json' in text:
                    text = text.split('```json')[1].split('```')[0].strip()
                elif '```' in text:
                    text = text.split('```')[1].split('```')[0].strip()
                
                enhanced_points = json.loads(text)
                exp["responsibilities"] = enhanced_points
                enhanced.append(exp)
                break
                
            except json.JSONDecodeError:
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    enhanced.append(exp)
                    break
            except Exception as e:
                if "429" in str(e) or "quota" in str(e).lower():
                    print(f"Gemini rate limit hit, waiting...")
                    time.sleep(15)
                    if attempt < max_retries - 1:
                        continue
                enhanced.append(exp)
                break
    
    return enhanced

def enhance_projects(model, projects_list: list, job_desc: str) -> list:
    """Enhance project descriptions"""
    enhanced = []
    
    for idx, proj in enumerate(projects_list):
        if idx > 0:
            time.sleep(4)  # Rate limit
        
        achievements = proj.get("achievements", [])
        description = proj.get("description", "")
        
        if not achievements and not description:
            enhanced.append(proj)
            continue
        
        prompt = f"""Enhance this project section with specific achievements and impact.

Project: {proj.get('name', '')}
Description: {description}
Achievements: {json.dumps(achievements)}

Rules:
1. Make achievements quantifiable
2. Highlight technical skills
3. Show impact/results
4. Keep concise

Return ONLY JSON: {{"description": "...", "achievements": ["...", "..."]}}"""
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = model.generate_content(prompt)
                text = response.text.strip()
                
                # Clean response
                if '```json' in text:
                    text = text.split('```json')[1].split('```')[0].strip()
                elif '```' in text:
                    text = text.split('```')[1].split('```')[0].strip()
                
                enhanced_data = json.loads(text)
                proj["description"] = enhanced_data.get("description", description)
                proj["achievements"] = enhanced_data.get("achievements", achievements)
                enhanced.append(proj)
                break
                
            except json.JSONDecodeError:
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    enhanced.append(proj)
                    break
            except Exception as e:
                if "429" in str(e) or "quota" in str(e).lower():
                    print(f"Gemini rate limit, waiting...")
                    time.sleep(10)
                    if attempt < max_retries - 1:
                        continue
                enhanced.append(proj)
                break
    
    return enhanced

def optimize_skills(model, skills_list: list, job_desc: str) -> list:
    """Optimize skills for job description"""
    
    prompt = f"""Optimize this skills list for the target job. Prioritize relevant skills and add missing important ones.

Current skills: {', '.join(skills_list)}

Job description:
{job_desc[:500]}

Rules:
1. Keep 8-12 most relevant skills
2. Prioritize skills from job description
3. Include both technical and soft skills
4. Remove irrelevant skills

Return ONLY JSON array: ["skill1", "skill2", ...]"""
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            text = response.text.strip()
            
            # Clean response
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0].strip()
            elif '```' in text:
                text = text.split('```')[1].split('```')[0].strip()
            
            optimized = json.loads(text)
            return optimized[:15]  # Max 15 skills
            
        except json.JSONDecodeError:
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            else:
                return skills_list
        except Exception as e:
            if "429" in str(e) or "quota" in str(e).lower():
                print(f"Gemini rate limit, waiting...")
                time.sleep(10)
                if attempt < max_retries - 1:
                    continue
            return skills_list
    
    return skills_list