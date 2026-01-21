import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function TemplateSelector({ onSelect, selectedTemplate }) {
  const [templates, setTemplates] = useState([]);

  useEffect(() => {
    fetchTemplates();
  }, []);

  const fetchTemplates = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/templates`);
      if (response.data.success) {
        setTemplates(response.data.templates);
      }
    } catch (error) {
      console.error('Failed to fetch templates:', error);
      // Fallback templates
      setTemplates([
        { id: 'modern', name: 'Modern Professional' },
        { id: 'autocv', name: 'AutoCV Template' },
        { id: 'classic', name: 'Classic ATS' }
      ]);
    }
  };

  return (
    <div className="template-selector">
      <h2>Select Resume Template</h2>

      <div className="templates-grid">
        {templates.map((template) => (
          <div 
            key={template.id}
            className={`template-card ${selectedTemplate === template.id ? 'selected' : ''}`}
            onClick={() => onSelect(template.id)}
          >
            <div className="template-preview">
              <div className="preview-header"></div>
              <div className="preview-line"></div>
              <div className="preview-line short"></div>
              <div className="preview-section"></div>
              <div className="preview-line"></div>
              <div className="preview-line"></div>
            </div>
            <h3>{template.name}</h3>
            {selectedTemplate === template.id && (
              <div className="selected-badge">✓ Selected</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default TemplateSelector;