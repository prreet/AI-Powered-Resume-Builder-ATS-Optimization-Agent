import os
import subprocess
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import Dict
import tempfile
import shutil

async def generate_pdf(resume_data: Dict, template: str = "modern") -> str:
    """Generate PDF resume - tries LaTeX, falls back to DOCX"""
    
    # Check if pdflatex is available
    try:
        subprocess.run(['pdflatex', '--version'], capture_output=True, check=True)
        has_latex = True
    except (subprocess.CalledProcessError, FileNotFoundError):
        has_latex = False
        print("LaTeX not installed, using DOCX instead")
    
    if has_latex:
        try:
            return await generate_pdf_with_latex(resume_data, template)
        except Exception as e:
            print(f"LaTeX PDF generation failed: {e}, falling back to DOCX")
            return await generate_docx(resume_data, template)
    else:
        # No LaTeX, generate DOCX instead
        return await generate_docx(resume_data, template)

async def generate_pdf_with_latex(resume_data: Dict, template: str) -> str:
    """Generate PDF using LaTeX"""
    
    latex_content = generate_latex(resume_data, template)
    
    temp_dir = tempfile.mkdtemp()
    tex_file = os.path.join(temp_dir, "resume.tex")
    pdf_file = os.path.join(temp_dir, "resume.pdf")
    
    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(latex_content)
    
    try:
        result = subprocess.run(
            ['pdflatex', '-interaction=nonstopmode', '-output-directory', temp_dir, tex_file],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if os.path.exists(pdf_file):
            output_dir = "outputs"
            os.makedirs(output_dir, exist_ok=True)
            final_path = os.path.join(output_dir, "resume.pdf")
            shutil.copy(pdf_file, final_path)
            shutil.rmtree(temp_dir, ignore_errors=True)
            return final_path
        else:
            raise Exception(f"PDF not generated. LaTeX output: {result.stderr}")
            
    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise e

def generate_latex(resume_data: Dict, template: str) -> str:
    """Generate LaTeX content"""
    personal = resume_data.get("personal_info", {})
    
    latex = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[left=0.5in,right=0.5in,top=0.5in,bottom=0.5in]{geometry}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{titlesec}

\pagestyle{empty}
\setlist{nosep}

\titleformat{\section}{\large\bfseries}{}{0em}{}[\titlerule]
\titlespacing{\section}{0pt}{10pt}{5pt}

\begin{document}

"""
    
    # Header
    latex += f"\\begin{{center}}\n"
    name = personal.get('name', 'Name').replace('&', '\\&').replace('_', '\\_')
    latex += f"{{\\LARGE \\textbf{{{name}}}}} \\\\\n"
    latex += f"\\vspace{{2pt}}\n"
    
    contact_parts = []
    if personal.get('email'):
        email = personal['email'].replace('_', '\\_')
        contact_parts.append(email)
    if personal.get('phone'):
        contact_parts.append(personal['phone'])
    if personal.get('linkedin'):
        linkedin = personal['linkedin'].replace('_', '\\_')
        contact_parts.append(linkedin)
    
    if contact_parts:
        latex += " | ".join(contact_parts) + "\\\\\n"
    
    latex += "\\end{center}\n\n"
    
    # Education
    education = resume_data.get("education", [])
    if education:
        latex += "\\section*{Education}\n"
        for edu in education:
            inst = edu.get('institution', '').replace('&', '\\&').replace('_', '\\_')
            degree = edu.get('degree', '').replace('&', '\\&')
            field = edu.get('field', '').replace('&', '\\&')
            date = edu.get('graduation_date', '')
            
            latex += f"\\textbf{{{inst}}} \\hfill {date} \\\\\n"
            latex += f"{degree} in {field}"
            if edu.get('gpa'):
                latex += f" \\hfill GPA: {edu['gpa']}"
            latex += "\\\\\n\n"
    
    # Skills
    skills = resume_data.get("skills", [])
    if skills:
        latex += "\\section*{Skills}\n"
        skills_clean = [s.replace('&', '\\&').replace('#', '\\#') for s in skills]
        latex += ", ".join(skills_clean) + "\n\n"
    
    # Experience
    experience = resume_data.get("experience", [])
    if experience:
        latex += "\\section*{Experience}\n"
        for exp in experience:
            position = exp.get('position', '').replace('&', '\\&')
            company = exp.get('company', '').replace('&', '\\&')
            start = exp.get('start_date', '')
            end = exp.get('end_date', '')
            
            latex += f"\\textbf{{{position}}} \\hfill {start} - {end} \\\\\n"
            latex += f"\\textit{{{company}}} \\\\\n"
            latex += "\\begin{itemize}\n"
            for resp in exp.get('responsibilities', []):
                resp_clean = resp.replace('&', '\\&').replace('%', '\\%').replace('_', '\\_').replace('#', '\\#')
                latex += f"\\item {resp_clean}\n"
            latex += "\\end{itemize}\n\n"
    
    projects = resume_data.get("projects", [])
    if projects:
        latex += "\\section*{Projects}\n"
        for proj in projects:
            name = proj.get('name', '').replace('&', '\\&')
            desc = proj.get('description', '').replace('&', '\\&')
            
            latex += f"\\textbf{{{name}}} \\\\\n"
            latex += f"{desc} \\\\\n"
            if proj.get('technologies'):
                tech_clean = [t.replace('&', '\\&').replace('#', '\\#') for t in proj['technologies']]
                latex += f"\\textit{{Technologies:}} {', '.join(tech_clean)} \\\\\n"
            latex += "\\begin{itemize}\n"
            for ach in proj.get('achievements', []):
                ach_clean = ach.replace('&', '\\&').replace('%', '\\%')
                latex += f"\\item {ach_clean}\n"
            latex += "\\end{itemize}\n\n"
    
    latex += "\\end{document}"
    return latex

async def generate_docx(resume_data: Dict, template: str = "modern") -> str:
    """Generate DOCX resume"""
    
    doc = Document()
    
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.5)
        section.right_margin = Inches(0.5)
    
    personal = resume_data.get("personal_info", {})
    
    header = doc.add_paragraph()
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = header.add_run(personal.get('name', 'Name'))
    name_run.font.size = Pt(18)
    name_run.font.bold = True
    
    contact = doc.add_paragraph()
    contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_parts = []
    if personal.get('email'):
        contact_parts.append(personal['email'])
    if personal.get('phone'):
        contact_parts.append(personal['phone'])
    if personal.get('linkedin'):
        contact_parts.append(personal['linkedin'])
    
    if contact_parts:
        contact.add_run(' | '.join(contact_parts))
    
    education = resume_data.get("education", [])
    if education:
        add_section_header(doc, "EDUCATION")
        for edu in education:
            edu_para = doc.add_paragraph()
            edu_para.add_run(f"{edu.get('institution', '')}").bold = True
            edu_para.add_run(f"\t\t{edu.get('graduation_date', '')}")
            
            degree_para = doc.add_paragraph()
            degree_para.add_run(f"{edu.get('degree', '')} in {edu.get('field', '')}")
            if edu.get('gpa'):
                degree_para.add_run(f"\t\tGPA: {edu['gpa']}")
    
    skills = resume_data.get("skills", [])
    if skills:
        add_section_header(doc, "SKILLS")
        doc.add_paragraph(', '.join(skills))
    
    experience = resume_data.get("experience", [])
    if experience:
        add_section_header(doc, "EXPERIENCE")
        for exp in experience:
            exp_header = doc.add_paragraph()
            exp_header.add_run(f"{exp.get('position', '')}").bold = True
            exp_header.add_run(f"\t\t{exp.get('start_date', '')} - {exp.get('end_date', '')}")
            
            company = doc.add_paragraph()
            company_run = company.add_run(exp.get('company', ''))
            company_run.italic = True
            
            for resp in exp.get('responsibilities', []):
                bullet = doc.add_paragraph(resp, style='List Bullet')
    
    projects = resume_data.get("projects", [])
    if projects:
        add_section_header(doc, "PROJECTS")
        for proj in projects:
            proj_name = doc.add_paragraph()
            proj_name.add_run(proj.get('name', '')).bold = True
            
            doc.add_paragraph(proj.get('description', ''))
            
            if proj.get('technologies'):
                tech_para = doc.add_paragraph()
                tech_para.add_run('Technologies: ').italic = True
                tech_para.add_run(', '.join(proj['technologies']))
            
            for ach in proj.get('achievements', []):
                doc.add_paragraph(ach, style='List Bullet')
    
    output_dir = "outputs"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "resume.docx")
    doc.save(output_path)
    
    return output_path

def add_section_header(doc, text):
    """Add formatted section header"""
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    para.paragraph_format.space_before = Pt(12)
    para.paragraph_format.space_after = Pt(6)