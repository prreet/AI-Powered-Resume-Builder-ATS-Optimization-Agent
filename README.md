# AI-Powered Resume Builder & ATS Optimization Agent

A production-ready, full-stack application that helps job seekers create ATS-optimized resumes using AI enhancement powered by Google Gemini 2.5 Flash.

## Features

### Core Features

* **Resume Parsing** : Upload PDF/DOCX resumes and extract structured data
* **Manual Entry** : Build resume from scratch with intuitive form
* **ATS Scoring** : Calculate ATS compatibility score (before & after)
* **AI Enhancement** : Improve content with Google Gemini 2.5 Flash
* **Multiple Templates** : 3 professional LaTeX templates
* **Multi-Format Export** : Generate PDF and DOCX

### Bonus Features Implemented

* **Side-by-side Comparison** : View original vs enhanced content
* **Score Improvement Tracker** : Visual score progression
* **Live Preview** : Real-time resume preview
* **Progress Indicators** : Clear 4-step workflow

## System Architecture

```
┌─────────────────┐
│   React Frontend │
│   (Port 3000)    │
└────────┬─────────┘
         │ HTTP/REST
         ▼
┌─────────────────────────────────┐
│   FastAPI Backend (Port 8000)   │
├─────────────────────────────────┤
│  ┌──────────────────────────┐  │
│  │   Resume Parser          │  │
│  │   - PyPDF2 (PDF)         │  │
│  │   - python-docx (DOCX)   │  │
│  └──────────────────────────┘  │
│  ┌──────────────────────────┐  │
│  │   ATS Scorer             │  │
│  │   - Keyword matching     │  │
│  │   - Format validation    │  │
│  │   - Achievement scoring  │  │
│  │   - Extracta Labs API    │  │
│  └──────────────────────────┘  │
│  ┌──────────────────────────┐  │
│  │   AI Enhancer            │  │
│  │   - Google Gemini API    │  │
│  │   - Gemini 2.5 Flash     │  │
│  └──────────────────────────┘  │
│  ┌──────────────────────────┐  │
│  │   Resume Generator       │  │
│  │   - LaTeX → PDF          │  │
│  │   - python-docx → DOCX   │  │
│  └──────────────────────────┘  │
└─────────────────────────────────┘
```

## Tech Stack

### Frontend

* **React 18** : Modern UI library
* **Lucide React** : Beautiful icons
* **Tailwind CSS** : Utility-first styling
* **Fetch API** : HTTP requests

### Backend

* **FastAPI** : High-performance Python web framework
* **Pydantic** : Data validation
* **Google Generative AI** : Gemini 2.5 Flash integration
* **PyPDF2** : PDF parsing
* **python-docx** : DOCX parsing and generation
* **LaTeX (pdflatex)** : Professional PDF generation

### AI & APIs

* **Google Gemini 2.5 Flash** : Free tier, powerful AI enhancement
* **Extracta Labs API** : Optional ATS scoring validation (free tier)

## Installation

### Prerequisites

```bash
# Required
- Python 3.8+
- Node.js 16+
- LaTeX distribution (TeX Live or MiKTeX)

# For PDF generation
sudo apt-get install texlive-latex-base texlive-fonts-recommended  # Linux
brew install --cask basictex  # macOS
# Windows: Install MiKTeX from miktex.org
```

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOL
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
EXTRACTA_API_KEY=YOUR_EXTRACTA_API_KEY_HERE
EOL
```

#### Get API Keys (Free Tier)

**Google Gemini API (Required)**

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with Google account
3. Click "Create API Key"
4. Copy key and paste in  `.env` file
5. Free tier: 60 requests/minute

**Extracta Labs API (Optional)**

1. Visit [Extracta Labs](https://extracta.ai/)
2. Sign up for free account
3. Get API key from dashboard
4. Paste in  `.env` file
5. Free tier: 100 requests/month

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create .env file
echo "REACT_APP_API_URL=http://localhost:8000" > .env
```

### Running the Application

**Terminal 1 - Backend:**

```bash
cd backend
source venv/bin/activate
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**

```bash
cd frontend
npm start
# Opens browser at http://localhost:3000
```

## Project Structure

```
resume-builder/
├── backend/
│   ├── main.py                 # FastAPI app & endpoints
│   ├── services/
│   │   ├── parser.py          # Resume parsing (PDF/DOCX)
│   │   ├── ats_scorer.py      # ATS scoring engine
│   │   ├── ai_enhancer.py     # Gemini AI integration
│   │   └── resume_generator.py # PDF/DOCX generation
│   ├── templates/
│   │   ├── classic.tex        # Classic LaTeX template
│   │   ├── modern.tex         # Modern LaTeX template
│   │   └── autocv.tex         # AutoCV academic template
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── App.js            # Main React component
│   │   ├── components/
│   │   └── index.js
│   ├── package.json
│   └── .env
└── README.md
```

## API Flow

### 1. Resume Upload & Parsing

```
POST /parse-resume
Content-Type: multipart/form-data

Response:
{
  "success": true,
  "filename": "resume.pdf",
  "parsed_data": {
    "personalInfo": {...},
    "experience": [...],
    "education": [...],
    "skills": [...],
    "projects": [...]
  }
}
```

### 2. Initial ATS Scoring

```
POST /calculate-ats-score
Content-Type: application/json

{
  "resume_data": {...},
  "job_description": "..."
}

Response:
{
  "score": 72,
  "breakdown": {
    "sections": 25,
    "keywords": 18,
    "formatting": 15,
    "achievements": 14
  },
  "suggestions": [
    "Add more keywords from job description",
    "Quantify achievements with metrics"
  ],
  "grade": "C - Fair"
}
```

### 3. AI Enhancement

```
POST /enhance-resume
Content-Type: application/json

{
  "resume_data": {...},
  "job_description": "..."
}

Response:
{
  "success": true,
  "enhanced_data": {...},
  "improvements": [
    "Enhanced professional summary",
    "Optimized experience bullet points",
    "Enhanced project descriptions"
  ]
}
```

### 4. Resume Generation

```
POST /generate-resume
Content-Type: application/json

{
  "resume_data": {...},
  "template": "classic",
  "format": "pdf"
}

Response: Binary file (PDF or DOCX)
```

## How It Works

### ATS Scoring Algorithm

The ATS scorer evaluates resumes on four key criteria:

**1. Section Completeness (25 points)**

* Personal info: name, email, phone
* Experience section with bullet points
* Education section
* Skills list
* Bonus: Professional summary, projects

**2. Keyword Matching (30 points)**

* Extracts keywords from job description
* Calculates match percentage
* Prioritizes technical skills and action verbs

**3. Formatting Quality (20 points)**

* Valid email format
* Phone number present
* Proper bullet point usage
* LinkedIn profile (bonus)

**4. Achievement Focus (25 points)**

* Action verb usage (70% threshold)
* Quantifiable metrics (numbers, %)
* Results-oriented language

### AI Enhancement Process

**Step 1: Content Analysis**

* Parse resume structure
* Identify weak points
* Extract context from job description

**Step 2: Gemini AI Enhancement**

```python
# For each bullet point
Original: "Worked on database optimization"

AI Prompt: "Enhance this bullet to be achievement-focused,
           include metrics, start with action verb"

Enhanced: "Optimized database queries reducing response time 
           by 40% and improving system performance for 10K+ users"
```

**Step 3: Validation**

* Ensure ATS compatibility
* Maintain factual accuracy
* Preserve original intent

### LaTeX Templates

**Classic Template**

* Traditional single-column layout
* Clean section headers
* ATS-friendly fonts (Computer Modern)
* Emphasis on readability

**Modern Template**

* Contemporary design
* Subtle styling enhancements
* Professional appearance

**AutoCV Template**

* Academic-focused
* Publication-ready
* Based on Overleaf AutoCV

## Sample API Responses

### Successful Parse Response

```json
{
  "success": true,
  "filename": "john_doe_resume.pdf",
  "parsed_data": {
    "personalInfo": {
      "name": "John Doe",
      "email": "john.doe@example.com",
      "phone": "+1-555-123-4567",
      "linkedin": "linkedin.com/in/johndoe"
    },
    "summary": "Experienced software engineer with 5+ years...",
    "experience": [
      {
        "title": "Senior Software Engineer",
        "company": "Tech Corp",
        "location": "San Francisco, CA",
        "startDate": "2020-01",
        "endDate": "Present",
        "bullets": [
          "Led team of 5 developers in building microservices",
          "Reduced API latency by 30% through optimization"
        ]
      }
    ],
    "education": [
      {
        "degree": "B.S. Computer Science",
        "institution": "Stanford University",
        "graduationDate": "2018",
        "gpa": "3.8"
      }
    ],
    "skills": [
      "Python", "React", "AWS", "Docker", "PostgreSQL"
    ],
    "projects": [
      {
        "name": "AI Chatbot Platform",
        "description": "Built scalable chatbot using NLP",
        "technologies": ["Python", "TensorFlow", "FastAPI"],
        "bullets": ["Served 50K+ daily users"]
      }
    ]
  }
}
```

### ATS Score Response

```json
{
  "score": 85,
  "breakdown": {
    "sections": 25,
    "keywords": 26,
    "formatting": 18,
    "achievements": 20
  },
  "suggestions": [
    "Add LinkedIn profile for additional points",
    "Include more quantifiable achievements",
    "Use more action verbs in bullet points"
  ],
  "grade": "B - Good"
}
```
