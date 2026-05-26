import { useState } from 'react';
import { Megaphone, Send } from 'lucide-react';

export default function MarketingSection() {
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  
  const [formData, setFormData] = useState({
    subject: '',
    recipient: '',
    message: ''
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResponse(null);
    try {
      const res = await fetch('http://localhost:8000/marketing/newsletter', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          to_email: formData.recipient,
          subject: formData.subject,
          content: formData.message,
          content_type: 'html'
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
        <Megaphone size={24} color="#f43f5e" />
        <h3 className="page-title">Send Marketing Newsletter</h3>
      </div>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label">Recipient Email</label>
          <input 
            type="email" 
            className="form-input" 
            placeholder="subscriber@example.com"
            value={formData.recipient}
            onChange={e => setFormData({...formData, recipient: e.target.value})}
            required
          />
        </div>

        <div className="form-group mt-4">
          <label className="form-label">Subject Line</label>
          <input 
            type="text" 
            className="form-input" 
            placeholder="Big Updates from SyncRivo! 🚀"
            value={formData.subject}
            onChange={e => setFormData({...formData, subject: e.target.value})}
            required
          />
        </div>

        <div className="form-group mt-4">
          <label className="form-label">Email Content (HTML)</label>
          <textarea 
            className="form-textarea" 
            placeholder="<h1>Hello!</h1><p>Check out our latest features...</p>"
            value={formData.message}
            onChange={e => setFormData({...formData, message: e.target.value})}
            required
          />
        </div>

        <button type="submit" className="btn btn-primary w-full mt-6" disabled={loading}>
          {loading ? 'Sending...' : (
            <>
              <Send size={16} />
              Dispatch Newsletter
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
