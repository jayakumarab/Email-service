import { useState } from 'react';
import { Star, MessageCircleHeart } from 'lucide-react';
import { useToast } from './ToastContext';

export default function FeedbackSection() {
  const { addToast } = useToast();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    to: '',
    user_name: '',
    user_id: 'USR_12345'
  });

  const handleSend = async (type) => {
    setLoading(true);
    try {
      const endpoint = type === 'nps' ? '/feedback/nps' : '/feedback/review';
      
      const payload = {
        to: formData.to,
        user_name: formData.user_name || 'Customer',
        user_id: formData.user_id,
        webhook_url: 'http://localhost:8000/feedback/submit'
      };

      if (!payload.to) {
        addToast('Validation Error', 'Please provide a recipient email address.', 'warning');
        setLoading(false);
        return;
      }

      const res = await fetch(`http://localhost:8000${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      
      const data = await res.json();
      if (res.ok) {
        addToast('Feedback Request Sent', `Successfully dispatched ${type.toUpperCase()} email!`, 'success');
      } else {
        addToast('Error', data.detail || 'Failed to send feedback email', 'error');
      }
    } catch (err) {
      addToast('Network Error', err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card-grid">
      <div className="dashboard-card glass-panel flex-col items-center justify-center text-center">
        <Star size={48} color="#8b5cf6" className="mb-4" />
        <h3 className="card-title text-gradient">NPS Survey</h3>
        <p className="stat-label mb-6">Gauge customer loyalty and satisfaction with a standard 0-10 Net Promoter Score survey.</p>
        
        <input 
          type="email" 
          className="form-input mb-4" 
          placeholder="Recipient Email"
          value={formData.to}
          onChange={e => setFormData({...formData, to: e.target.value})}
        />
        <button onClick={() => handleSend('nps')} className="btn btn-primary w-full" disabled={loading}>
          Send NPS Email
        </button>
      </div>

      <div className="dashboard-card glass-panel flex-col items-center justify-center text-center">
        <MessageCircleHeart size={48} color="#f43f5e" className="mb-4" />
        <h3 className="card-title text-gradient">Product Review</h3>
        <p className="stat-label mb-6">Ask active users to drop a review on G2, Capterra, or ProductHunt.</p>
        
        <input 
          type="text" 
          className="form-input mb-4" 
          placeholder="Customer Name"
          value={formData.user_name}
          onChange={e => setFormData({...formData, user_name: e.target.value})}
        />
        <button onClick={() => handleSend('review')} className="btn btn-secondary w-full" disabled={loading}>
          Request Review
        </button>
      </div>
    </div>
  );
}
