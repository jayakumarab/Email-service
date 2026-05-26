import { useState } from 'react';
import { Lock, ShieldAlert, UserPlus, KeyRound } from 'lucide-react';
import { useToast } from './ToastContext';

export default function AuthSection() {
  const { addToast } = useToast();
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('signup');
  const [formData, setFormData] = useState({
    to: '',
    user_name: '',
    otp_code: '845921',
    device_name: 'Windows PC',
    location: 'New York, USA'
  });

  const endpoints = {
    signup: { url: '/auth/signup', method: 'POST', name: 'Signup Verification' },
    login: { url: '/auth/login', method: 'POST', name: 'Login Magic Link/OTP' },
    alert: { url: '/auth/security-alert', method: 'POST', name: 'Security Alert' }
  };

  const handleSubmit = async (e, type) => {
    e.preventDefault();
    setLoading(true);
    try {
      const endpoint = endpoints[type];
      let payload = {
        to: formData.to,
        user_name: formData.user_name || 'Valued User'
      };

      if (type === 'signup') {
        payload.verification_url = `https://syncrivo.ai/verify?t=${Math.random().toString(36).substring(7)}`;
      } else if (type === 'login') {
        payload.otp_code = formData.otp_code;
        payload.magic_link = `https://syncrivo.ai/magic?t=${Math.random().toString(36).substring(7)}`;
      } else if (type === 'alert') {
        payload.device_name = formData.device_name;
        payload.browser = 'Chrome 114';
        payload.ip_address = '192.168.1.100';
        payload.location = formData.location;
        payload.secure_account_url = 'https://syncrivo.ai/secure';
      }

      const res = await fetch(`http://localhost:8000${endpoint.url}`, {
        method: endpoint.method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      
      const data = await res.json();
      
      if (res.ok) {
        addToast(`${endpoint.name} Sent`, 'Email has been successfully sent out.', 'success');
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
      {/* Signup Card */}
      <div className="dashboard-card glass-panel">
        <h3 className="card-title text-gradient"><UserPlus size={20} /> User Signup</h3>
        <p className="stat-label">Send a verification email to a new user.</p>
        <form onSubmit={(e) => handleSubmit(e, 'signup')} className="mt-4">
          <div className="form-group">
            <input type="email" className="form-input" placeholder="User Email" value={formData.to} onChange={e => setFormData({...formData, to: e.target.value})} required />
          </div>
          <div className="form-group">
            <input type="text" className="form-input" placeholder="User Name" value={formData.user_name} onChange={e => setFormData({...formData, user_name: e.target.value})} />
          </div>
          <button type="submit" className="btn btn-primary w-full" disabled={loading}>Send Verification</button>
        </form>
      </div>

      {/* Login Card */}
      <div className="dashboard-card glass-panel">
        <h3 className="card-title text-gradient"><KeyRound size={20} /> Login OTP & Magic Link</h3>
        <p className="stat-label">Send a login link and OTP code.</p>
        <form onSubmit={(e) => handleSubmit(e, 'login')} className="mt-4">
          <div className="form-group">
            <input type="email" className="form-input" placeholder="User Email" value={formData.to} onChange={e => setFormData({...formData, to: e.target.value})} required />
          </div>
          <div className="form-group">
            <input type="text" className="form-input" placeholder="OTP Code" value={formData.otp_code} onChange={e => setFormData({...formData, otp_code: e.target.value})} />
          </div>
          <button type="submit" className="btn btn-primary w-full" disabled={loading}>Send Magic Link</button>
        </form>
      </div>

      {/* Security Alert Card */}
      <div className="dashboard-card glass-panel">
        <h3 className="card-title text-gradient"><ShieldAlert size={20} /> Security Alert</h3>
        <p className="stat-label">Notify users of suspicious logins.</p>
        <form onSubmit={(e) => handleSubmit(e, 'alert')} className="mt-4">
          <div className="form-group">
            <input type="email" className="form-input" placeholder="User Email" value={formData.to} onChange={e => setFormData({...formData, to: e.target.value})} required />
          </div>
          <div className="form-row">
            <div className="form-group">
              <input type="text" className="form-input" placeholder="Device" value={formData.device_name} onChange={e => setFormData({...formData, device_name: e.target.value})} />
            </div>
            <div className="form-group">
              <input type="text" className="form-input" placeholder="Location" value={formData.location} onChange={e => setFormData({...formData, location: e.target.value})} />
            </div>
          </div>
          <button type="submit" className="btn btn-primary w-full" disabled={loading}>Send Security Alert</button>
        </form>
      </div>
    </div>
  );
}
