import { useState } from 'react';
import { CalendarRange, Clock } from 'lucide-react';
import { useToast } from './ToastContext';

export default function EventsSection() {
  const { addToast } = useToast();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    to: '',
    user_name: '',
    event_name: 'SyncRivo Masterclass',
    location: 'Zoom / Online',
    time_left: '24 Hours'
  });

  const handleSend = async (type) => {
    setLoading(true);
    try {
      const isInvite = type === 'invite';
      const endpoint = isInvite ? '/events/invite' : '/events/countdown';
      
      const payload = {
        to: formData.to,
        user_name: formData.user_name || 'Event Guest',
        event_name: formData.event_name,
        join_url: 'https://zoom.us/j/123456789'
      };

      if (isInvite) {
        payload.description = 'Learn how to master SyncRivo email flows.';
        payload.location = formData.location;
        payload.start_time_iso = '2026-10-15T14:00:00Z';
        payload.end_time_iso = '2026-10-15T15:00:00Z';
      } else {
        payload.time_left = formData.time_left;
      }

      if (!payload.to) {
        addToast('Validation Error', 'Please provide a recipient email address.', 'error');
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
        addToast('Event Email Sent', `${isInvite ? 'Invite' : 'Countdown'} sent successfully!`, 'success');
      } else {
        addToast('Error', data.detail || 'Failed to send event email', 'error');
      }
    } catch (err) {
      addToast('Network Error', err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="form-panel glass-panel">
      <div className="flex items-center gap-2 mb-6">
        <CalendarRange size={24} color="#f59e0b" />
        <h3 className="page-title">Events Management</h3>
      </div>
      
      <div className="form-group mb-6">
        <label className="form-label">Recipient Email</label>
        <input 
          type="email" 
          className="form-input" 
          placeholder="guest@example.com"
          value={formData.to}
          onChange={e => setFormData({...formData, to: e.target.value})}
        />
      </div>

      <div className="form-row mb-6">
        <div className="form-group">
          <label className="form-label">Guest Name</label>
          <input 
            type="text" 
            className="form-input" 
            placeholder="Jane Doe"
            value={formData.user_name}
            onChange={e => setFormData({...formData, user_name: e.target.value})}
          />
        </div>
        <div className="form-group">
          <label className="form-label">Event Name</label>
          <input 
            type="text" 
            className="form-input" 
            value={formData.event_name}
            onChange={e => setFormData({...formData, event_name: e.target.value})}
          />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mt-8 pt-6" style={{ borderTop: '1px solid var(--border-color)' }}>
        <button 
          onClick={() => handleSend('invite')} 
          className="btn btn-secondary w-full" 
          disabled={loading}
        >
          <CalendarRange size={16} /> Send Formal Invite
        </button>
        <button 
          onClick={() => handleSend('countdown')} 
          className="btn btn-primary w-full" 
          disabled={loading}
        >
          <Clock size={16} /> Send 24Hr Countdown
        </button>
      </div>
    </div>
  );
}
