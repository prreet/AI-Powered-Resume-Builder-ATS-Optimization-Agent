import React, { useEffect, useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function ScoreDisplay({ resumeData, onScoreCalculated }) {
  const [score, setScore] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    calculateScore();
  }, []);

  const calculateScore = async () => {
    try {
      const response = await axios.post(`${API_URL}/api/calculate-ats-score`, resumeData);
      if (response.data.success) {
        setScore(response.data.score);
      }
    } catch (error) {
      console.error('Score calculation failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (percentage) => {
    if (percentage >= 80) return '#4caf50';
    if (percentage >= 60) return '#ff9800';
    return '#f44336';
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Calculating ATS Score...</p>
      </div>
    );
  }

  return (
    <div className="score-display">
      <h2>Initial ATS Score</h2>

      <div className="score-circle" style={{ borderColor: getScoreColor(score?.percentage || 0) }}>
        <div className="score-value">{score?.percentage || 0}%</div>
        <div className="score-label">ATS Score</div>
      </div>

      <div className="score-breakdown">
        <h3>Category Scores</h3>
        <div className="category-list">
          {score?.category_scores && Object.entries(score.category_scores).map(([category, value]) => (
            <div key={category} className="category-item">
              <span className="category-name">
                {category.replace(/_/g, ' ').toUpperCase()}
              </span>
              <div className="category-bar">
                <div 
                  className="category-fill"
                  style={{ width: `${(value / 25) * 100}%` }}
                ></div>
              </div>
              <span className="category-score">{Math.round(value)}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="improvement-areas">
        <h3>Areas for Improvement</h3>
        <ul>
          {score?.improvement_areas?.map((area, i) => (
            <li key={i}>{area}</li>
          ))}
        </ul>
      </div>

      <button 
        className="btn btn-primary"
        onClick={() => onScoreCalculated(score)}
      >
        Enhance Resume with AI
      </button>
    </div>
  );
}

export default ScoreDisplay;