import React, { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function GenerateStep({ resumeData, template }) {
  const [generating, setGenerating] = useState(false);
  const [generatedFiles, setGeneratedFiles] = useState({
    pdf: false,
    docx: false
  });

  const generateResume = async (format) => {
    setGenerating(true);

    try {
      const response = await axios.post(
        `${API_URL}/api/generate-resume`,
        resumeData,
        {
          params: { template, format },
          responseType: 'blob'
        }
      );

      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `resume.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();

      setGeneratedFiles(prev => ({ ...prev, [format]: true }));
    } catch (error) {
      alert(`Failed to generate ${format.toUpperCase()}: ` + error.message);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="generate-step">
      <h2>Generate Your Resume</h2>

      <div className="success-message">
        <div className="success-icon">✓</div>
        <h3>Resume Enhanced Successfully!</h3>
        <p>Your resume has been optimized and is ready to download.</p>
      </div>

      <div className="download-options">
        <div className="download-card">
          <div className="file-icon">📄</div>
          <h3>PDF Format</h3>
          <p>Ready for submission</p>
          <button 
            className="btn btn-primary"
            onClick={() => generateResume('pdf')}
            disabled={generating}
          >
            {generating ? 'Generating...' : generatedFiles.pdf ? 'Download Again' : 'Download PDF'}
          </button>
          {generatedFiles.pdf && <span className="downloaded">✓ Downloaded</span>}
        </div>

        <div className="download-card">
          <div className="file-icon">📝</div>
          <h3>DOCX Format</h3>
          <p>Editable document</p>
          <button 
            className="btn btn-primary"
            onClick={() => generateResume('docx')}
            disabled={generating}
          >
            {generating ? 'Generating...' : generatedFiles.docx ? 'Download Again' : 'Download DOCX'}
          </button>
          {generatedFiles.docx && <span className="downloaded">✓ Downloaded</span>}
        </div>
      </div>

      <div className="final-tips">
        <h3>Next Steps</h3>
        <ul>
          <li>Review the downloaded resume carefully</li>
          <li>Customize if needed (especially the DOCX version)</li>
          <li>Save the PDF for online applications</li>
          <li>Update regularly as you gain experience</li>
        </ul>
      </div>

      <button 
        className="btn btn-secondary"
        onClick={() => window.location.reload()}
      >
        Create Another Resume
      </button>
    </div>
  );
}

export default GenerateStep;