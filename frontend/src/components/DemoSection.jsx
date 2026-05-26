import { useState } from 'react';
import { Send, Calendar } from 'lucide-react';

export default function DemoSection() {
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    date: '',
    time: ''
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResponse(null);
    try {
      const res = await fetch('http://localhost:8000/demo/booking', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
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
        <Calendar size={24} color="#6366f1" />
        <h3 className="page-title">Book a Demo</h3>
      </div>
      
      <form onSubmit={handleSubmit}>
        <div className="form-row">
          <div className="form-group">
            <label className="form-label">Prospect Name</label>
            <input 
              type="text" 
              className="form-input" 
              placeholder="John Doe"
              value={formData.name}
              onChange={e => setFormData({...formData, name: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Email Address</label>
            <input 
              type="email" 
              className="form-input" 
              placeholder="john@example.com"
              value={formData.email}
              onChange={e => setFormData({...formData, email: e.target.value})}
              required
            />
          </div>
        </div>

        <div className="form-row mt-4">
          <div className="form-group">
            <label className="form-label">Date</label>
            <input 
              type="date" 
              className="form-input"
              value={formData.date}
              onChange={e => setFormData({...formData, date: e.target.value})}
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Time</label>
            <input 
              type="time" 
              className="form-input"
              value={formData.time}
              onChange={e => setFormData({...formData, time: e.target.value})}
              required
            />
          </div>
        </div>

        <button type="submit" className="btn btn-primary w-full mt-6" disabled={loading}>
          {loading ? 'Sending...' : (
            <>
              <Send size={16} />
              Send Booking Confirmation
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
