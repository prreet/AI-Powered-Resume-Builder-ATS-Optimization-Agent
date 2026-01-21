import React, { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function InputStep({ onSubmit, setTargetJob }) {
  const [mode, setMode] = useState('upload'); // 'upload' or 'manual'
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    personal_info: {
      name: '',
      email: '',
      phone: '',
      location: '',
      linkedin: '',
      github: ''
    },
    education: [{ institution: '', degree: '', field: '', graduation_date: '', gpa: '' }],
    skills: [],
    experience: [{ company: '', position: '', start_date: '', end_date: '', responsibilities: [''] }],
    projects: [{ name: '', description: '', technologies: [], achievements: [''] }]
  });
  const [jobDescription, setJobDescription] = useState('');
  const [skillInput, setSkillInput] = useState('');

  const handleFileUpload = async (e) => {
    const uploadedFile = e.target.files[0];
    if (!uploadedFile) return;

    setFile(uploadedFile);
    setLoading(true);

    const data = new FormData();
    data.append('file', uploadedFile);

    try {
      const response = await axios.post(`${API_URL}/api/parse-resume`, data, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      if (response.data.success) {
        setTargetJob(jobDescription);
        onSubmit(response.data.data);
      }
    } catch (error) {
      alert('Failed to parse resume: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleManualSubmit = (e) => {
    e.preventDefault();
    setTargetJob(jobDescription);
    onSubmit(formData);
  };

  // FIXED: Logic to handle both Object updates and Array-of-Object updates
  const updateFormData = (section, index, field, value) => {
    setFormData(prevData => {
      const newData = { ...prevData };

      if (index !== null && index !== undefined) {
        // Handling arrays (Education, Experience, etc.)
        const newArray = [...newData[section]];
        newArray[index] = { ...newArray[index], [field]: value };
        newData[section] = newArray;
      } else {
        // Handling flat objects (Personal Info)
        newData[section] = { ...newData[section], [field]: value };
      }

      return newData;
    });
  };

  const addArrayItem = (section, defaultItem) => {
    setFormData(prev => ({
      ...prev,
      [section]: [...prev[section], defaultItem]
    }));
  };

  const addSkill = () => {
    if (skillInput.trim()) {
      setFormData(prev => ({
        ...prev,
        skills: [...prev.skills, skillInput.trim()]
      }));
      setSkillInput('');
    }
  };

  const removeSkill = (index) => {
    setFormData(prev => ({
      ...prev,
      skills: prev.skills.filter((_, i) => i !== index)
    }));
  };

  return (
    <div className="input-step">
      <h2>Step 1: Enter Your Information</h2>

      <div className="mode-selector">
        <button 
          className={mode === 'upload' ? 'active' : ''}
          onClick={() => setMode('upload')}
        >
          Upload Resume
        </button>
        <button 
          className={mode === 'manual' ? 'active' : ''}
          onClick={() => setMode('manual')}
        >
          Manual Entry
        </button>
      </div>

      {mode === 'upload' ? (
        <div className="upload-section">
          <div className="upload-box">
            <input 
              type="file" 
              accept=".pdf,.docx"
              onChange={handleFileUpload}
              id="file-upload"
              style={{ display: 'none' }}
            />
            <label htmlFor="file-upload" className="upload-label" style={{ cursor: 'pointer', border: '2px dashed #ccc', padding: '20px', display: 'block', textAlign: 'center' }}>
              {loading ? 'Parsing...' : file ? file.name : 'Click to Choose PDF or DOCX'}
            </label>
          </div>

          <div className="job-description-input" style={{ marginTop: '20px' }}>
            <label>Target Job Description (Optional)</label>
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the job description here for better optimization..."
              rows="6"
              style={{ width: '100%', marginTop: '8px' }}
            />
          </div>
        </div>
      ) : (
        <form onSubmit={handleManualSubmit} className="manual-form">
          <section>
            <h3>Personal Information</h3>
            <div style={{ display: 'grid', gap: '10px', marginBottom: '20px' }}>
                <input
                type="text"
                placeholder="Full Name *"
                value={formData.personal_info.name}
                onChange={(e) => updateFormData('personal_info', null, 'name', e.target.value)}
                required
                />
                <input
                type="email"
                placeholder="Email *"
                value={formData.personal_info.email}
                onChange={(e) => updateFormData('personal_info', null, 'email', e.target.value)}
                required
                />
                <input
                type="tel"
                placeholder="Phone *"
                value={formData.personal_info.phone}
                onChange={(e) => updateFormData('personal_info', null, 'phone', e.target.value)}
                required
                />
                <input
                type="text"
                placeholder="Location"
                value={formData.personal_info.location}
                onChange={(e) => updateFormData('personal_info', null, 'location', e.target.value)}
                />
                <input
                type="url"
                placeholder="LinkedIn URL"
                value={formData.personal_info.linkedin}
                onChange={(e) => updateFormData('personal_info', null, 'linkedin', e.target.value)}
                />
                <input
                type="url"
                placeholder="GitHub URL"
                value={formData.personal_info.github}
                onChange={(e) => updateFormData('personal_info', null, 'github', e.target.value)}
                />
            </div>
          </section>

          <section>
            <h3>Skills</h3>
            <div className="skill-input">
              <input
                type="text"
                placeholder="Add a skill"
                value={skillInput}
                onChange={(e) => setSkillInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), addSkill())}
              />
              <button type="button" onClick={addSkill}>Add</button>
            </div>
            <div className="skills-list" style={{ marginTop: '10px' }}>
              {formData.skills.map((skill, i) => (
                <span key={i} className="skill-tag" style={{ marginRight: '8px', background: '#eee', padding: '4px 8px', borderRadius: '4px' }}>
                  {skill}
                  <button type="button" onClick={() => removeSkill(i)} style={{ marginLeft: '5px', border: 'none', cursor: 'pointer' }}>×</button>
                </span>
              ))}
            </div>
          </section>

          <section>
            <h3>Education</h3>
            {formData.education.map((edu, i) => (
              <div key={i} className="form-group" style={{ borderBottom: '1px solid #ddd', paddingBottom: '15px', marginBottom: '15px' }}>
                <input
                  type="text"
                  placeholder="Institution *"
                  value={edu.institution}
                  onChange={(e) => updateFormData('education', i, 'institution', e.target.value)}
                  required
                  style={{ display: 'block', width: '100%', marginBottom: '5px' }}
                />
                <input
                  type="text"
                  placeholder="Degree *"
                  value={edu.degree}
                  onChange={(e) => updateFormData('education', i, 'degree', e.target.value)}
                  required
                  style={{ display: 'block', width: '100%', marginBottom: '5px' }}
                />
                <input
                  type="text"
                  placeholder="Field of Study *"
                  value={edu.field}
                  onChange={(e) => updateFormData('education', i, 'field', e.target.value)}
                  required
                  style={{ display: 'block', width: '100%', marginBottom: '5px' }}
                />
                <input
                  type="text"
                  placeholder="Graduation Date *"
                  value={edu.graduation_date}
                  onChange={(e) => updateFormData('education', i, 'graduation_date', e.target.value)}
                  required
                  style={{ display: 'block', width: '100%', marginBottom: '5px' }}
                />
                <input
                  type="text"
                  placeholder="GPA (optional)"
                  value={edu.gpa}
                  onChange={(e) => updateFormData('education', i, 'gpa', e.target.value)}
                  style={{ display: 'block', width: '100%' }}
                />
              </div>
            ))}
            <button type="button" onClick={() => addArrayItem('education', { institution: '', degree: '', field: '', graduation_date: '', gpa: '' })}>
              + Add Education
            </button>
          </section>

          <div className="job-description-input" style={{ marginTop: '20px' }}>
            <label>Target Job Description (Optional)</label>
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the job description here..."
              rows="6"
              style={{ width: '100%', marginTop: '8px' }}
            />
          </div>

          <button type="submit" className="btn btn-primary" style={{ marginTop: '20px', padding: '10px 20px', background: '#007bff', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>
            Continue to ATS Scoring
          </button>
        </form>
      )}
    </div>
  );
}

export default InputStep;