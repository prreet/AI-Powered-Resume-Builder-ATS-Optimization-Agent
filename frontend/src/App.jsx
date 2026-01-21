import React, { useState } from 'react';
import './App.css';
import InputStep from './components/InputStep';
import ScoreDisplay from './components/ScoreDisplay';
import EnhancementStep from './components/EnhancementStep';
import TemplateSelector from './components/TemplateSelector';
import GenerateStep from './components/GenerateStep';
import ComparisonView from './components/ComparisonView';

function App() {
  const [step, setStep] = useState(1);
  const [resumeData, setResumeData] = useState(null);
  const [originalData, setOriginalData] = useState(null);
  const [atsScore, setAtsScore] = useState(null);
  const [enhancedData, setEnhancedData] = useState(null);
  const [enhancedScore, setEnhancedScore] = useState(null);
  const [selectedTemplate, setSelectedTemplate] = useState('modern');
  const [targetJob, setTargetJob] = useState('');

  const handleDataSubmit = (data) => {
    setResumeData(data);
    setOriginalData(data);
    setStep(2);
  };

  const handleScoreCalculated = (score) => {
    setAtsScore(score);
    setStep(3);
  };

  const handleEnhanced = (enhanced, score) => {
    setEnhancedData(enhanced);
    setEnhancedScore(score);
    setStep(4);
  };

  const handleTemplateSelect = (template) => {
    setSelectedTemplate(template);
    setStep(5);
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>AI Resume Builder & ATS Optimizer</h1>
        <div className="progress-bar">
          {[1, 2, 3, 4, 5].map((s) => (
            <div 
              key={s} 
              className={`progress-step ${step >= s ? 'active' : ''}`}
            >
              {s}
            </div>
          ))}
        </div>
      </header>

      <main className="app-main">
        {step === 1 && (
          <InputStep 
            onSubmit={handleDataSubmit}
            setTargetJob={setTargetJob}
          />
        )}

        {step === 2 && resumeData && (
          <ScoreDisplay 
            resumeData={resumeData}
            onScoreCalculated={handleScoreCalculated}
          />
        )}

        {step === 3 && (
          <EnhancementStep
            resumeData={resumeData}
            targetJob={targetJob}
            onEnhanced={handleEnhanced}
          />
        )}

        {step === 4 && (
          <>
            <ComparisonView
              original={originalData}
              enhanced={enhancedData}
              originalScore={atsScore}
              enhancedScore={enhancedScore}
            />
            <TemplateSelector
              onSelect={handleTemplateSelect}
              selectedTemplate={selectedTemplate}
            />
          </>
        )}

        {step === 5 && (
          <GenerateStep
            resumeData={enhancedData}
            template={selectedTemplate}
          />
        )}

        <div className="navigation-buttons">
          {step > 1 && (
            <button 
              className="btn btn-secondary"
              onClick={() => setStep(step - 1)}
            >
              Back
            </button>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;