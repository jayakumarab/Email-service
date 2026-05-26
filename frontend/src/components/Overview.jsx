import { useState, useEffect } from 'react';
import { Activity, Server, Users, Zap, Clock, MailOpen, AlertCircle } from 'lucide-react';

export default function Overview({ healthData }) {
  const [recentActivity, setRecentActivity] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/tracking/analytics?limit=8')
      .then(res => res.json())
      .then(data => {
        setRecentActivity(data.emails || []);
        setLoading(false);
      })
      .catch(err => {
        console.error('Failed to fetch activity', err);
        setLoading(false);
      });
  }, []);

  const formatTimeAgo = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const seconds = Math.floor((now - date) / 1000);
    if (seconds < 60) return `${seconds}s ago`;
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}m ago`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `${hours}h ago`;
    return `${Math.floor(hours / 24)}d ago`;
  };

  return (
    <div className="flex-col gap-6 animate-fade-in">
      <div className="card-grid mb-6">
        <div className="dashboard-card glass-panel">
          <h3 className="card-title">
            <Activity size={20} color="#10b981" />
            System Health
          </h3>
          <div className="stat-value">{healthData?.status === 'ok' ? 'Online' : 'Offline'}</div>
          <div className="stat-label">Environment: {healthData?.environment || 'unknown'}</div>
        </div>

        <div className="dashboard-card glass-panel">
          <h3 className="card-title">
            <Server size={20} color="#6366f1" />
            Bulk Accounts
          </h3>
          <div className="stat-value">{healthData?.bulk_accounts || 0}</div>
          <div className="stat-label">Configured SMTP nodes</div>
        </div>

        <div className="dashboard-card glass-panel">
          <h3 className="card-title">
            <Zap size={20} color="#f59e0b" />
            Integrations
          </h3>
          <div className="stat-value">
            {healthData?.imap_configured ? 'Active' : 'Inactive'}
          </div>
          <div className="stat-label">
            IMAP Monitor: {healthData?.imap_configured ? 'Yes' : 'No'} | 
            Teams: {healthData?.teams_configured ? 'Yes' : 'No'}
          </div>
        </div>

        <div className="dashboard-card glass-panel">
          <h3 className="card-title">
            <Users size={20} color="#a855f7" />
            Inbox Poll Rate
          </h3>
          <div className="stat-value">{healthData?.inbox_poll_sec || 0}s</div>
          <div className="stat-label">Frequency of critical alerts check</div>
        </div>
      </div>

      {/* Live Activity Feed */}
      <div className="glass-panel p-6" style={{ borderRadius: '16px' }}>
        <div className="flex items-center gap-2 mb-6 border-b border-white/10 pb-4">
          <Clock size={20} className="text-indigo-400" />
          <h3 className="text-lg font-bold">Recent Activity</h3>
        </div>

        {loading ? (
          <div className="text-center py-8 text-secondary">Loading activity...</div>
        ) : recentActivity.length === 0 ? (
          <div className="text-center py-8 text-secondary">No recent activity found.</div>
        ) : (
          <div className="flex flex-col gap-4">
            {recentActivity.map((log) => (
              <div key={log.id} className="flex items-start gap-4 p-4 rounded-xl hover:bg-white/5 border border-transparent hover:border-white/10 transition-all">
                <div className="mt-1">
                  {log.status === 'SENT' ? (
                     <div style={{width: 32, height: 32, borderRadius: 16, background: 'rgba(16, 185, 129, 0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                       <Activity size={16} color="#10b981" />
                     </div>
                  ) : (
                     <div style={{width: 32, height: 32, borderRadius: 16, background: 'rgba(244, 63, 94, 0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                       <AlertCircle size={16} color="#f43f5e" />
                     </div>
                  )}
                </div>
                
                <div className="flex-1">
                  <div className="flex justify-between items-start mb-1">
                    <p className="font-semibold text-primary m-0" style={{ fontSize: '0.95rem' }}>
                      {log.module.charAt(0).toUpperCase() + log.module.slice(1)} Event
                    </p>
                    <span className="text-xs text-muted font-medium">{formatTimeAgo(log.created_at)}</span>
                  </div>
                  
                  <p className="text-sm text-secondary m-0 mb-2">
                    {log.status === 'SENT' ? 'Successfully queued email to ' : 'Failed delivery to '}
                    <span className="text-primary opacity-80">{log.to}</span>
                  </p>
                  
                  <div className="flex items-center gap-3">
                    <span className="badge badge-info" style={{fontSize: '0.65rem'}}>Subject: {log.subject.length > 30 ? log.subject.substring(0,30) + '...' : log.subject}</span>
                    
                    {log.open_count > 0 && (
                      <span className="flex items-center gap-1 text-xs text-emerald-400 font-medium">
                        <MailOpen size={12} /> {log.open_count} Opens
                      </span>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
