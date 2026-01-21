import React, { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function EnhancementStep({ resumeData, targetJob, onEnhanced }) {
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState('');

  const enhanceResume = async () => {
    setLoading(true);
    setProgress(10);
    setCurrentStep('Preparing resume data...');

    try {
      setProgress(20);
      setCurrentStep('Enhancing with AI (this takes 20-30 seconds)...');
      
      const enhanceResponse = await axios.post(`${API_URL}/api/enhance-resume`, {
        resume_data: resumeData,
        target_job_description: targetJob
      });

      setProgress(70);
      setCurrentStep('Recalculating ATS score...');

      const scoreResponse = await axios.post(
        `${API_URL}/api/calculate-ats-score`, 
        enhanceResponse.data.enhanced_data
      );

      setProgress(100);
      setCurrentStep('Complete!');

      setTimeout(() => {
        onEnhanced(enhanceResponse.data.enhanced_data, scoreResponse.data.score);
      }, 500);

    } catch (error) {
      setLoading(false);
      const errorMsg = error.response?.data?.detail || error.message;
      alert('Enhancement failed: ' + errorMsg);
    }
  };

  return (
    <div className="enhancement-step">
      <h2>AI Enhancement</h2>

      {!loading ? (
        <div className="enhancement-info">
          <div className="info-box">
            <h3>What will be enhanced?</h3>
            <ul>
              <li>✨ Grammar and phrasing improvements</li>
              <li>🎯 Keyword optimization for ATS</li>
              <li>📊 Quantifiable achievements</li>
              <li>💼 Professional tone and clarity</li>
              <li>🔍 Relevance to target job description</li>
            </ul>
            <p style={{ marginTop: '20px', color: '#666', fontSize: '14px' }}>
              ⏱️ <strong>Note:</strong> AI enhancement takes 20-30 seconds due to API rate limiting.
              This is normal and ensures quality results.
            </p>
          </div>

          <button className="btn btn-primary" onClick={enhanceResume}>
            Start AI Enhancement
          </button>
        </div>
      ) : (
        <div className="enhancement-progress">
          <div className="progress-info">
            <div className="spinner"></div>
            <p>{currentStep}</p>
          </div>

          <div className="progress-bar-container">
            <div 
              className="progress-bar-fill"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="progress-text">{progress}%</p>
        </div>
      )}
    </div>
  );
}

export default EnhancementStep;