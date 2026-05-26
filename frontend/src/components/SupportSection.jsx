import { useState } from 'react';
import { MessageSquare, AlertTriangle } from 'lucide-react';

export default function SupportSection() {
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    severity: 'P3'
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResponse(null);
    try {
      const res = await fetch('http://localhost:8000/support/incident', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          to: ["ops@syncrivo.ai"],
          incident_title: formData.title,
          incident_id: "INC-" + Math.floor(Math.random() * 10000),
          severity: formData.severity,
          description: formData.description,
          affected_service: "API Gateway",
          status: "investigating",
          started_at: new Date().toISOString().replace('T', ' ').substring(0, 16) + ' UTC'
        })
      });
      const data = await res.json();
      setResponse(JSON.stringify(data, null, 2));
    } catch (err) {
      setResponse(JSON.stringify({ error: err.message }, null, 2));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="form-panel glass-panel">
      <div className="flex items-center gap-2 mb-6">
        <MessageSquare size={24} color="#10b981" />
        <h3 className="page-title">Simulate Support Incident</h3>
      </div>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label">Incident Title</label>
          <input 
            type="text" 
            className="form-input" 
            placeholder="API Gateway Down"
            value={formData.title}
            onChange={e => setFormData({...formData, title: e.target.value})}
            required
          />
        </div>

        <div className="form-group mt-4">
          <label className="form-label">Severity Level</label>
          <select 
            className="form-select"
            value={formData.severity}
            onChange={e => setFormData({...formData, severity: e.target.value})}
          >
            <option value="P1">P1 - Critical</option>
            <option value="P2">P2 - High</option>
            <option value="P3">P3 - Medium</option>
            <option value="P4">P4 - Low</option>
          </select>
        </div>

        <div className="form-group mt-4">
          <label className="form-label">Description</label>
          <textarea 
            className="form-textarea" 
            placeholder="Details about the incident..."
            value={formData.description}
            onChange={e => setFormData({...formData, description: e.target.value})}
            required
          />
        </div>

        <button type="submit" className="btn btn-primary w-full mt-6" disabled={loading}>
          {loading ? 'Submitting...' : (
            <>
              <AlertTriangle size={16} />
              Raise Incident
            </>
          )}
        </button>
      </form>

      {response && (
        <div className="response-box animate-fade-in">
          {response}
        </div>
      )}
    </div>
  );
}
