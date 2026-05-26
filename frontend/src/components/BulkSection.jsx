import { useState } from 'react';
import { BarChart2, Play } from 'lucide-react';

export default function BulkSection() {
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  
  const [formData, setFormData] = useState({
    subject: '',
    list_size: 1000
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResponse(null);
    try {
      // Create a mock list of emails
      const recipients = Array.from({length: formData.list_size}, (_, i) => `user${i}@example.com`);
      
      const res = await fetch('http://localhost:8000/bulk/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          subject: formData.subject,
          recipients: recipients,
          content: "This is a bulk email test from SyncRivo."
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
        <BarChart2 size={24} color="#8b5cf6" />
        <h3 className="page-title">Trigger Bulk Job</h3>
      </div>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label">Campaign Subject</label>
          <input 
            type="text" 
            className="form-input" 
            placeholder="Important update for all users"
            value={formData.subject}
            onChange={e => setFormData({...formData, subject: e.target.value})}
            required
          />
        </div>

        <div className="form-group mt-4">
          <label className="form-label">List Size (Mock data generation)</label>
          <input 
            type="number" 
            className="form-input" 
            min="10"
            max="10000"
            value={formData.list_size}
            onChange={e => setFormData({...formData, list_size: parseInt(e.target.value)})}
            required
          />
          <span className="text-secondary" style={{fontSize: '0.75rem'}}>
            This will generate {formData.list_size} mock recipient emails for the bulk engine.
          </span>
        </div>

        <button type="submit" className="btn btn-primary w-full mt-6" disabled={loading}>
          {loading ? 'Initializing Job...' : (
            <>
              <Play size={16} />
              Start Bulk Campaign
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
