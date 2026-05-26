import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, CartesianGrid } from 'recharts';
import { Activity, Mail, RefreshCw } from 'lucide-react';

const COLORS = ['#6366f1', '#8b5cf6', '#ec4899', '#10b981', '#f59e0b', '#3b82f6'];

export default function AnalyticsSection() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchAnalytics = async () => {
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/tracking/analytics/summary');
      const json = await res.json();
      setData(json);
    } catch (err) {
      console.error('Failed to fetch analytics', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-full pt-12">
        <RefreshCw className="animate-spin text-indigo-500" size={32} />
      </div>
    );
  }

  if (!data || !data.by_module) return <div>No data available.</div>;

  // Transform data for BarChart (Sent vs Failed by Module)
  const moduleData = Object.keys(data.by_module).map(mod => ({
    name: mod.charAt(0).toUpperCase() + mod.slice(1),
    sent: data.by_module[mod].sent,
    opens: data.by_module[mod].opens,
    clicks: data.by_module[mod].clicks
  }));

  // Aggregate Opens vs Clicks
  const totalOpens = moduleData.reduce((acc, curr) => acc + curr.opens, 0);
  const totalClicks = moduleData.reduce((acc, curr) => acc + curr.clicks, 0);
  const engagementData = [
    { name: 'Opens', value: totalOpens },
    { name: 'Clicks', value: totalClicks }
  ];

  return (
    <div className="animate-fade-in flex-col gap-6">
      
      {/* Top Stats */}
      <div className="card-grid mb-6">
        <div className="dashboard-card glass-panel">
          <h3 className="card-title text-gradient"><Mail size={20}/> Total Processed</h3>
          <p className="stat-value">{data.total_emails}</p>
          <p className="stat-label">Total emails processed by SyncRivo</p>
        </div>
        <div className="dashboard-card glass-panel">
          <h3 className="card-title text-gradient" style={{backgroundImage: 'var(--gradient-glow)'}}><Activity size={20}/> Global Engagement</h3>
          <p className="stat-value">{totalOpens + totalClicks}</p>
          <p className="stat-label">Total combined opens and clicks</p>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="card-grid">
        {/* Module Performance Chart */}
        <div className="dashboard-card glass-panel" style={{ gridColumn: 'span 2', minHeight: '360px' }}>
          <h3 className="card-title mb-4">Module Delivery Performance</h3>
          <div style={{ width: '100%', height: '300px' }}>
            <ResponsiveContainer>
              <BarChart data={moduleData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip 
                  contentStyle={{ backgroundColor: 'rgba(18,18,22,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px', color: '#fff' }}
                  itemStyle={{ color: '#fff' }}
                />
                <Bar dataKey="sent" name="Emails Sent" fill="#6366f1" radius={[4, 4, 0, 0]} />
                <Bar dataKey="opens" name="Unique Opens" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Engagement Pie Chart */}
        <div className="dashboard-card glass-panel" style={{ minHeight: '360px' }}>
          <h3 className="card-title mb-4">Opens vs Clicks</h3>
          <div style={{ width: '100%', height: '300px' }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={engagementData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {engagementData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ backgroundColor: 'rgba(18,18,22,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px', color: '#fff' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex justify-center gap-4 mt-2">
            <div className="flex items-center gap-2"><div style={{width:12, height:12, borderRadius:6, backgroundColor: COLORS[0]}}></div> <span className="text-sm">Opens</span></div>
            <div className="flex items-center gap-2"><div style={{width:12, height:12, borderRadius:6, backgroundColor: COLORS[1]}}></div> <span className="text-sm">Clicks</span></div>
          </div>
        </div>
      </div>
    </div>
  );
}
