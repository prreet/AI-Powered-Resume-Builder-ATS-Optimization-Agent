import React from 'react';

function ComparisonView({ original, enhanced, originalScore, enhancedScore }) {
  const improvement = enhancedScore?.percentage - originalScore?.percentage;

  const renderExperience = (exp) => (
    <div key={exp.company} className="experience-item">
      <h4>{exp.position} at {exp.company}</h4>
      <p className="date">{exp.start_date} - {exp.end_date}</p>
      <ul>
        {exp.responsibilities?.map((resp, i) => (
          <li key={i}>{resp}</li>
        ))}
      </ul>
    </div>
  );

  const renderProjects = (proj) => (
    <div key={proj.name} className="project-item">
      <h4>{proj.name}</h4>
      <p>{proj.description}</p>
      <ul>
        {proj.achievements?.map((ach, i) => (
          <li key={i}>{ach}</li>
        ))}
      </ul>
    </div>
  );

  return (
    <div className="comparison-view">
      <h2>Before vs After Enhancement</h2>

      <div className="score-comparison">
        <div className="score-box">
          <div className="score-label">Original Score</div>
          <div className="score-value">{originalScore?.percentage}%</div>
        </div>
        
        <div className="improvement-arrow">
          <span className="arrow">→</span>
          <span className="improvement">+{improvement?.toFixed(1)}%</span>
        </div>

        <div className="score-box enhanced">
          <div className="score-label">Enhanced Score</div>
          <div className="score-value">{enhancedScore?.percentage}%</div>
        </div>
      </div>

      <div className="comparison-grid">
        <div className="comparison-column">
          <h3>Original</h3>
          
          <div className="section">
            <h4>Experience</h4>
            {original?.experience?.map(renderExperience)}
          </div>

          <div className="section">
            <h4>Projects</h4>
            {original?.projects?.map(renderProjects)}
          </div>

          <div className="section">
            <h4>Skills</h4>
            <div className="skills-list">
              {original?.skills?.map((skill, i) => (
                <span key={i} className="skill-tag">{skill}</span>
              ))}
            </div>
          </div>
        </div>

        <div className="comparison-column">
          <h3>Enhanced ✨</h3>
          
          <div className="section">
            <h4>Experience</h4>
            {enhanced?.experience?.map(renderExperience)}
          </div>

          <div className="section">
            <h4>Projects</h4>
            {enhanced?.projects?.map(renderProjects)}
          </div>

          <div className="section">
            <h4>Skills</h4>
            <div className="skills-list">
              {enhanced?.skills?.map((skill, i) => (
                <span key={i} className="skill-tag">{skill}</span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ComparisonView;