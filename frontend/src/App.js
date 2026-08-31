import React, { useState } from 'react';
import './App.css';

// ── API Configuration ──
const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8080';

// ── Helper Components ──
function ScoreDisplay({ label, value, maxValue = 1 }) {
  const percentage = Math.min((value / maxValue) * 100, 100);
  return (
    <div className="score-item">
      <div className="score-label">{label}</div>
      <div className="score-value">{typeof value === 'number' ? value.toFixed(4) : value}</div>
      <div className="score-bar">
        <div className="score-bar-fill" style={{ width: `${percentage}%` }} />
      </div>
    </div>
  );
}

function EligibilityBadge({ status }) {
  const isEligible = status === 'ELIGIBLE';
  return (
    <span className={`eligibility-badge ${isEligible ? 'eligible' : 'ineligible'}`}>
      {isEligible ? '✓ Eligible' : '✕ Rejected'}
    </span>
  );
}

// ── Pipeline Visualizer Component ──
function PipelineVisualizer({ currentStep }) {
  const steps = [
    { id: 1, name: "Customer Profile", detail: "Input" },
    { id: 2, name: "Stage 1", detail: "Eligibility Filter" },
    { id: 3, name: "Stage 2", detail: "ML Ranking" },
    { id: 4, name: "RAG", detail: "Retrieve Facts" },
    { id: 5, name: "Gemini", detail: "Explanation" },
    { id: 6, name: "Output", detail: "Top Cards" }
  ];

  return (
    <div className="pipeline-visualizer">
      {steps.map((step, idx) => (
        <React.Fragment key={step.id}>
          <div className={`pipeline-step ${currentStep >= step.id ? 'active' : ''}`}>
            <div className="step-number">{step.id}</div>
            <div className="step-name">{step.name}</div>
            <div className="step-detail">{step.detail}</div>
          </div>
          {idx < steps.length - 1 && (
            <div className={`pipeline-arrow ${currentStep > step.id ? 'active' : ''}`}>→</div>
          )}
        </React.Fragment>
      ))}
    </div>
  );
}

// ── Stage 1: Eligibility Results ──
function Stage1Results({ data }) {
  const [showRejected, setShowRejected] = useState(false);
  const eligibleCount = data.eligible_count || data.eligibleCount || 0;
  const totalCards = data.total_cards || data.totalCards || 0;
  const rejectedCount = totalCards - eligibleCount;
  const rejections = data.rejection_reasons || data.rejectionReasons || [];

  return (
    <div className="stage-section stage1">
      <div className="stage-header">
        <h2>Stage 1: Eligibility Filtering</h2>
        <span className="stage-badge">Deterministic Rules</span>
      </div>
      <div className="stage1-stats">
        <div className="stat-box">
          <div className="stat-value">{totalCards}</div>
          <div className="stat-label">Total Cards Evaluated</div>
        </div>
        <div className="stat-box eligible">
          <div className="stat-value">{eligibleCount}</div>
          <div className="stat-label">Eligible Cards</div>
        </div>
        <div className="stat-box rejected">
          <div className="stat-value">{rejectedCount}</div>
          <div className="stat-label">Rejected Cards</div>
        </div>
      </div>

      {rejections.length > 0 && (
        <div className="rejected-cards-section">
          <button className="toggle-btn" onClick={() => setShowRejected(!showRejected)}>
            {showRejected ? 'Hide' : 'View'} Rejected Cards Breakdown
          </button>
          
          {showRejected && (
            <table className="rejection-table">
              <thead>
                <tr>
                  <th>Card Name</th>
                  <th>Status</th>
                  <th>Reason(s)</th>
                </tr>
              </thead>
              <tbody>
                {rejections.map((rej, idx) => (
                  <tr key={idx}>
                    <td><strong>{rej.card_name || rej.cardName}</strong></td>
                    <td><EligibilityBadge status="INELIGIBLE" /></td>
                    <td>
                      <ul className="reason-list">
                        {(rej.reasons || []).map((reason, j) => (
                          <li key={j}>{reason}</li>
                        ))}
                      </ul>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}

// ── Stage 2: ML Ranking Breakdown ──
function Stage2Ranking({ data }) {
  const [showRanking, setShowRanking] = useState(false);
  const recommendations = data.recommendations || [];
  if (recommendations.length === 0) return null;

  return (
    <div className="stage-section stage2">
      <div className="stage-header">
        <h2>Stage 2: ML Ranking Pipeline</h2>
        <span className="stage-badge">Gradient Boosted Trees</span>
      </div>
      <p className="formula-text">Hybrid Scoring: {data.scoring_formula || data.scoringFormula}</p>
      
      <button 
        className="toggle-details-btn" 
        onClick={() => setShowRanking(!showRanking)}
        style={{ marginTop: '1rem', background: 'transparent', border: '1px solid var(--accent-primary)', color: 'var(--accent-primary)', padding: '0.5rem 1rem', borderRadius: '4px', cursor: 'pointer' }}
      >
        {showRanking ? 'Hide ML Ranking Details' : 'View ML Ranking Details'}
      </button>

      {showRanking && (
      <div className="table-responsive" style={{ marginTop: '1.5rem' }}>
        <table className="ranking-table">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Card</th>
              <th>ML Suitability</th>
              <th>Preference Match</th>
              <th>Benefit Match</th>
              <th>RAG Relevance</th>
              <th>Final Score</th>
            </tr>
          </thead>
          <tbody>
            {recommendations.map((rec, idx) => (
              <tr key={idx} className={idx === 0 ? 'top-rank' : ''}>
                <td className="rank-cell">#{idx + 1}</td>
                <td><strong>{rec.card_name || rec.cardName}</strong></td>
                <td>{(rec.ml_score || rec.mlScore || 0).toFixed(4)}</td>
                <td>{(rec.preference_match || rec.preferenceMatch || 0).toFixed(4)}</td>
                <td>{(rec.benefit_match || rec.benefitMatch || 0).toFixed(4)}</td>
                <td>{(rec.rag_score || rec.ragScore || 0).toFixed(4)}</td>
                <td className="final-score">{(rec.ranking_score || rec.rankingScore || 0).toFixed(4)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      )}
    </div>
  );
}

// ── SHAP Feature Importance Component ──
function ShapExplainer({ shapValues }) {
  if (!shapValues || Object.keys(shapValues).length === 0) return null;
  
  const entries = Object.entries(shapValues).sort((a, b) => b[1] - a[1]);
  
  return (
    <div className="shap-container">
      <h4>Why did the ML model score this card highly?</h4>
      <p className="shap-subtitle">Top contributing customer features (SHAP-based model explanation):</p>
      <div className="shap-bars">
        {entries.map(([feature, value], idx) => (
          <div key={idx} className="shap-row">
            <div className="shap-label">{feature.replace(/_/g, ' ')}</div>
            <div className="shap-bar-container">
              <div className="shap-bar-fill" style={{ width: `${Math.min(value, 100)}%` }}></div>
            </div>
            <div className="shap-value">{value.toFixed(1)}%</div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ── AI Explanation Component (Gemini/RAG) ──
function AIExplanation({ recommendation }) {
  const [showRAG, setShowRAG] = useState(false);
  const rec = recommendation;
  if (!rec.explanation) return null;
  
  const isGemini = (rec.explanation_method || rec.explanationMethod || '').toLowerCase().includes('gemini');
  
  return (
    <div className={`ai-explanation-box ${isGemini ? 'gemini' : 'fallback'}`}>
      <div className="explanation-header">
        <h3>{isGemini ? '🤖 Gemini Grounded Explanation' : '⚙️ Deterministic Fallback'}</h3>
        <div className="explanation-meta">
          <span className="meta-badge source">Source: Card Knowledge Base</span>
          <span className="meta-badge model">Model: {isGemini ? 'Gemini 1.5' : 'Deterministic'}</span>
          <span className="meta-badge grounding">Grounding: RAG Verified</span>
        </div>
      </div>
      
      <div className="explanation-content">
        <h4>Why #{rec.card_name || rec.cardName}?</h4>
        <p>{rec.explanation}</p>
      </div>
      
      {(rec.retrieved_facts || rec.retrievedFacts || []).length > 0 && (
        <div className="verified-facts-section">
          <button 
            className="toggle-details-btn" 
            onClick={() => setShowRAG(!showRAG)}
            style={{ marginTop: '1rem', background: 'transparent', border: '1px solid var(--accent-primary)', color: 'var(--accent-primary)', padding: '0.5rem 1rem', borderRadius: '4px', cursor: 'pointer' }}
          >
            {showRAG ? 'Hide RAG Evidence' : 'View RAG Evidence'}
          </button>
          
          {showRAG && (
            <div className="verified-facts" style={{ marginTop: '1rem' }}>
              <h4>Verified facts used:</h4>
              <ul>
                {(rec.retrieved_facts || rec.retrievedFacts).map((fact, idx) => (
                  <li key={idx}>✓ {fact}</li>
                ))}
              </ul>
              <div style={{ marginTop: '1rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                <strong>Source URL:</strong> {rec.source_url || rec.sourceUrl || "Official Card Documentation"}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ── Top Recommendation Hero Card ──
function TopRecommendationCard({ recommendation }) {
  const [showSHAP, setShowSHAP] = useState(false);
  const rec = recommendation;
  return (
    <div className="stage-section hero-card">
      <div className="stage-header">
        <h2>Final Recommendation</h2>
        <span className="stage-badge success">#1 Ranked Match</span>
      </div>
      
      <div className="card-header">
        <div className="card-title-section">
          <h3>{rec.card_name || rec.cardName}</h3>
          <span className="card-issuer">{rec.issuer}</span>
        </div>
        <div className="card-metrics">
          <div className="metric">
            <span className="metric-label">Annual Fee</span>
            <span className="metric-value">Rs. {rec.annual_fee || rec.annualFee || 0}</span>
          </div>
          <div className="metric">
            <span className="metric-label">Reward Type</span>
            <span className="metric-value">{rec.reward_type || rec.rewardType}</span>
          </div>
          <div className="metric">
            <span className="metric-label">Suitability</span>
            <span className="metric-value">{(rec.ranking_score || rec.rankingScore || 0).toFixed(2)}</span>
          </div>
        </div>
      </div>

      <button 
        className="toggle-details-btn" 
        onClick={() => setShowSHAP(!showSHAP)}
        style={{ marginTop: '1rem', background: 'transparent', border: '1px solid var(--accent-primary)', color: 'var(--accent-primary)', padding: '0.5rem 1rem', borderRadius: '4px', cursor: 'pointer' }}
      >
        {showSHAP ? 'Hide SHAP Explanation' : 'View SHAP Explanation'}
      </button>

      {showSHAP && <ShapExplainer shapValues={rec.shap_values || rec.shapValues} />}
      
      <AIExplanation recommendation={rec} />
    </div>
  );
}

// ── Customer Profile Form Component ──
function CustomerProfileForm({ onSubmit, isLoading }) {
  const [formData, setFormData] = useState({
    age: 28,
    monthly_income: 55000,
    employment_type: 'salaried',
    credit_score: 740,
    monthly_spending: 30000,
    grocery_spending: 5000,
    travel_spending: 5000,
    dining_spending: 5000,
    fuel_spending: 3000,
    online_spending: 7000,
    existing_loans: 5000,
    preferred_reward_type: 'cashback',
    annual_fee_preference: 'low',
  });

  const handleChange = (e) => {
    const { name, value, type } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'number' ? parseInt(value, 10) || 0 : value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <div className="form-container">
      <h2>Section 1 — Customer Profile</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-grid">
          <div className="form-group">
            <label>Age</label>
            <input type="number" name="age" value={formData.age}
                   onChange={handleChange} min="18" max="100" />
          </div>
          <div className="form-group">
            <label>Monthly Income (Rs.)</label>
            <input type="number" name="monthly_income" value={formData.monthly_income}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Employment Type</label>
            <select name="employment_type" value={formData.employment_type}
                    onChange={handleChange}>
              <option value="salaried">Salaried</option>
              <option value="self_employed">Self-Employed</option>
              <option value="freelancer">Freelancer</option>
              <option value="business_owner">Business Owner</option>
              <option value="student">Student</option>
              <option value="retired">Retired</option>
            </select>
          </div>
          <div className="form-group">
            <label>Credit Score</label>
            <input type="number" name="credit_score" value={formData.credit_score}
                   onChange={handleChange} min="300" max="900" />
          </div>
          <div className="form-group">
            <label>Monthly Spending (Rs.)</label>
            <input type="number" name="monthly_spending" value={formData.monthly_spending}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Grocery Spending (Rs.)</label>
            <input type="number" name="grocery_spending" value={formData.grocery_spending}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Travel Spending (Rs.)</label>
            <input type="number" name="travel_spending" value={formData.travel_spending}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Dining Spending (Rs.)</label>
            <input type="number" name="dining_spending" value={formData.dining_spending}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Fuel Spending (Rs.)</label>
            <input type="number" name="fuel_spending" value={formData.fuel_spending}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Online Shopping (Rs.)</label>
            <input type="number" name="online_spending" value={formData.online_spending}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Existing Loans (Rs.)</label>
            <input type="number" name="existing_loans" value={formData.existing_loans}
                   onChange={handleChange} min="0" />
          </div>
          <div className="form-group">
            <label>Preferred Reward</label>
            <select name="preferred_reward_type" value={formData.preferred_reward_type}
                    onChange={handleChange}>
              <option value="cashback">Cashback</option>
              <option value="travel">Travel</option>
              <option value="dining">Dining</option>
              <option value="fuel">Fuel</option>
              <option value="shopping">Shopping</option>
              <option value="lifestyle">Lifestyle</option>
              <option value="rewards_points">Rewards Points</option>
            </select>
          </div>
          <div className="form-group">
            <label>Fee Preference</label>
            <select name="annual_fee_preference" value={formData.annual_fee_preference}
                    onChange={handleChange}>
              <option value="zero_fee">Zero Fee</option>
              <option value="low">Low (Up to Rs. 1,000)</option>
              <option value="medium">Medium (Up to Rs. 3,000)</option>
              <option value="high">High (Premium)</option>
            </select>
          </div>
        </div>
        <button type="submit" className="submit-btn" disabled={isLoading}>
          {isLoading ? 'Processing Pipeline...' : 'Run Recommendation Pipeline'}
        </button>
      </form>
    </div>
  );
}

// ── Main App ──
function App() {
  const [results, setResults] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [step, setStep] = useState(1);

  const handleSubmit = async (profileData) => {
    setIsLoading(true);
    setError(null);
    setResults(null);
    setStep(1);
    
    // Simulate pipeline progression visually
    const timers = [];
    timers.push(setTimeout(() => setStep(2), 300));
    timers.push(setTimeout(() => setStep(3), 600));
    timers.push(setTimeout(() => setStep(4), 900));
    timers.push(setTimeout(() => setStep(5), 1200));

    try {
      let response;
      try {
        response = await fetch(`${API_BASE}/api/recommendations`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(profileData),
        });
        if (!response || !response.ok) {
          throw new Error('Gateway fallback');
        }
      } catch {
        response = await fetch('http://localhost:8000/recommend', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(profileData),
        });
      }

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
          errorData.message || errorData.detail || `HTTP ${response.status}`
        );
      }

      const data = await response.json();
      timers.forEach(t => clearTimeout(t));
      setStep(6);
      setResults(data);
    } catch (err) {
      timers.forEach(t => clearTimeout(t));
      setError(err.message || 'Failed to execute recommendation pipeline.');
      setStep(1);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI Credit Card Recommendation Engine</h1>
        <p className="subtitle">Two-Stage Eligibility Filtering + ML Ranking + RAG-Grounded Gemini Explanations</p>
        <span className="badge">Data Note: Synthetic customer profiles. Real credit card attributes.</span>
      </header>

      {/* Section 1 */}
      <CustomerProfileForm onSubmit={handleSubmit} isLoading={isLoading} />

      {/* Section 2: Pipeline */}
      {(step > 1 || results) && (
        <div className="section-container">
          <h2>Section 2 — Recommendation Pipeline</h2>
          <PipelineVisualizer currentStep={results ? 6 : step} />
          {isLoading && (
            <div style={{ textAlign: 'center', marginTop: '2rem' }}>
              <div className="spinner" style={{ 
                width: '40px', 
                height: '40px', 
                border: '3px solid var(--border-color)', 
                borderTop: '3px solid var(--accent-primary)', 
                borderRadius: '50%', 
                animation: 'spin 1s linear infinite', 
                margin: '0 auto 1rem' 
              }}></div>
              <p style={{ color: 'var(--text-secondary)' }}>Processing through AI Pipeline...</p>
              <style>{`
                @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
              `}</style>
            </div>
          )}
        </div>
      )}

      {error && (
        <div className="error-container">
          <h3>Pipeline Execution Error</h3>
          <p>{error}</p>
        </div>
      )}

      {/* Sections 3, 4, 5 */}
      {results && (
        <>
          {results.status === 'NO_ELIGIBLE_CARDS' ? (
            <div className="section-container">
              <Stage1Results data={results} />
              <div className="error-container" style={{ marginTop: '2rem' }}>
                <h3>Pipeline Halted</h3>
                <p>No cards passed Stage 1 Eligibility Filtering. ML Ranking and Explanations were not executed.</p>
              </div>
            </div>
          ) : (
            <>
              <div className="section-container">
                <Stage1Results data={results} />
              </div>
              
              <div className="section-container">
                <Stage2Ranking data={results} />
              </div>

              <div className="section-container">
                <TopRecommendationCard recommendation={results.recommendations[0]} />
              </div>
            </>
          )}
        </>
      )}
    </div>
  );
}

export default App;
