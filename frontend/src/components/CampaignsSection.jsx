import { useState } from 'react';
import { Mailbox, Send, KeyRound, ShoppingCart } from 'lucide-react';
import { useToast } from './ToastContext';

export default function CampaignsSection() {
  const { addToast } = useToast();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    to: '',
    user_name: '',
    login_url: 'https://syncrivo.ai/dashboard',
    reset_url: 'https://syncrivo.ai/reset?t=abc',
    item_name: 'SyncRivo Enterprise License',
    checkout_url: 'https://syncrivo.ai/checkout/123'
  });

  const endpoints = {
    welcome: { url: '/campaigns/welcome', method: 'POST', name: 'Welcome Series' },
    password: { url: '/campaigns/password-reset', method: 'POST', name: 'Password Reset' },
    cart: { url: '/campaigns/abandoned-cart', method: 'POST', name: 'Abandoned Cart' }
  };

  const handleSubmit = async (e, type) => {
    e.preventDefault();
    setLoading(true);
    try {
      const endpoint = endpoints[type];
      let payload = {
        to: formData.to,
        user_name: formData.user_name || 'Customer'
      };

      if (type === 'welcome') payload.login_url = formData.login_url;
      if (type === 'password') payload.reset_url = formData.reset_url;
      if (type === 'cart') {
        payload.item_name = formData.item_name;
        payload.checkout_url = formData.checkout_url;
      }

      if (!payload.to) {
        addToast('Validation Error', 'Recipient email is required.', 'warning');
        setLoading(false);
        return;
      }

      const res = await fetch(`http://localhost:8000${endpoint.url}`, {
        method: endpoint.method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      
      const data = await res.json();
      
      if (res.ok) {
        addToast(`${endpoint.name} Queued`, 'Email has been successfully placed in the background queue.', 'success');
      } else {
        addToast('Error Sending Email', data.detail || 'Server error', 'error');
      }
    } catch (err) {
      addToast('Network Error', err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card-grid">
      {/* Welcome Campaign */}
      <div className="dashboard-card glass-panel">
        <h3 className="card-title text-gradient"><Mailbox size={20} /> Welcome Series</h3>
        <p className="stat-label">Trigger the onboarding welcome email flow.</p>
        <form onSubmit={(e) => handleSubmit(e, 'welcome')} className="mt-4">
          <div className="form-group">
            <input type="email" className="form-input" placeholder="Recipient Email" value={formData.to} onChange={e => setFormData({...formData, to: e.target.value})} required />
          </div>
          <div className="form-group">
            <input type="text" className="form-input" placeholder="User Name" value={formData.user_name} onChange={e => setFormData({...formData, user_name: e.target.value})} />
          </div>
          <button type="submit" className="btn btn-primary w-full" disabled={loading}><Send size={16}/> Queue Welcome</button>
        </form>
      </div>

      {/* Password Reset */}
      <div className="dashboard-card glass-panel">
        <h3 className="card-title text-gradient"><KeyRound size={20} /> Password Reset</h3>
        <p className="stat-label">Send a secure password reset link.</p>
        <form onSubmit={(e) => handleSubmit(e, 'password')} className="mt-4">
          <div className="form-group">
            <input type="email" className="form-input" placeholder="Recipient Email" value={formData.to} onChange={e => setFormData({...formData, to: e.target.value})} required />
          </div>
          <div className="form-group">
            <input type="text" className="form-input" placeholder="User Name" value={formData.user_name} onChange={e => setFormData({...formData, user_name: e.target.value})} />
          </div>
          <button type="submit" className="btn btn-secondary w-full" disabled={loading}><Send size={16}/> Queue Reset</button>
        </form>
      </div>

      {/* Abandoned Cart */}
      <div className="dashboard-card glass-panel">
        <h3 className="card-title text-gradient"><ShoppingCart size={20} /> Abandoned Cart</h3>
        <p className="stat-label">Remind users about items left in their cart.</p>
        <form onSubmit={(e) => handleSubmit(e, 'cart')} className="mt-4">
          <div className="form-group">
            <input type="email" className="form-input" placeholder="Recipient Email" value={formData.to} onChange={e => setFormData({...formData, to: e.target.value})} required />
          </div>
          <div className="form-row">
            <div className="form-group">
              <input type="text" className="form-input" placeholder="User Name" value={formData.user_name} onChange={e => setFormData({...formData, user_name: e.target.value})} />
            </div>
            <div className="form-group">
              <input type="text" className="form-input" placeholder="Item Name" value={formData.item_name} onChange={e => setFormData({...formData, item_name: e.target.value})} />
            </div>
          </div>
          <button type="submit" className="btn btn-primary w-full" disabled={loading}><Send size={16}/> Queue Cart Reminder</button>
        </form>
      </div>
    </div>
  );
}
