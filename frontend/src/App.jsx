import { useState, useEffect } from 'react';
import { Mail, LayoutDashboard, Calendar, BarChart2, MessageSquare, Megaphone, Lock, Ticket, Star, Activity, Layers, Users, Sun, Moon } from 'lucide-react';
import './App.css';
import Overview from './components/Overview';
import DemoSection from './components/DemoSection';
import MarketingSection from './components/MarketingSection';
import BulkSection from './components/BulkSection';
import SupportSection from './components/SupportSection';
import AuthSection from './components/AuthSection';
import EventsSection from './components/EventsSection';
import FeedbackSection from './components/FeedbackSection';
import AnalyticsSection from './components/AnalyticsSection';
import CampaignsSection from './components/CampaignsSection';
import ContactsSection from './components/ContactsSection';
import { useTheme } from './components/ThemeContext';

function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [healthData, setHealthData] = useState(null);
  const { theme, toggleTheme } = useTheme();

  useEffect(() => {
    // Fetch initial health data
    fetch('http://localhost:8000/health')
      .then(res => res.json())
      .then(data => setHealthData(data))
      .catch(err => console.error('Failed to fetch health', err));
  }, []);

  const navItems = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'analytics', label: 'Analytics', icon: Activity },
    { id: 'contacts', label: 'Address Book', icon: Users },
    { id: 'demo', label: 'Demo Booking', icon: Calendar },
    { id: 'campaigns', label: 'Campaigns', icon: Layers },
    { id: 'marketing', label: 'Marketing', icon: Megaphone },
    { id: 'auth', label: 'Authentication', icon: Lock },
    { id: 'events', label: 'Events', icon: Ticket },
    { id: 'feedback', label: 'Feedback', icon: Star },
    { id: 'bulk', label: 'Bulk Jobs', icon: BarChart2 },
    { id: 'support', label: 'Support', icon: MessageSquare },
  ];

  return (
    <div className="dashboard-layout">
      {/* Sidebar */}
      <aside className="sidebar glass-panel">
        <div className="sidebar-header">
          <div className="logo-container">
            <Mail size={24} color="#a855f7" />
            <h1 className="logo-text">Sync<span className="text-gradient">Rivo</span></h1>
          </div>
          <p className="subtitle">Email Command Center</p>
        </div>
        
        <nav className="sidebar-nav">
          {navItems.map(item => {
            const Icon = item.icon;
            return (
              <button
                key={item.id}
                className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
                onClick={() => setActiveTab(item.id)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            )
          })}
        </nav>

        <div className="sidebar-footer">
          <div className="status-indicator">
            <span className={`status-dot ${healthData?.status === 'ok' ? 'bg-emerald' : 'bg-rose'}`}></span>
            <span className="status-text">{healthData?.status === 'ok' ? 'System Healthy' : 'Connecting...'}</span>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        <header className="top-header glass-panel">
          <h2 className="page-title">
            {navItems.find(i => i.id === activeTab)?.label}
          </h2>
          <div className="header-actions flex gap-4 items-center">
            <button onClick={toggleTheme} className="btn btn-secondary" style={{padding: '8px', borderRadius: '50%'}}>
              {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            <div className="badge badge-info">v2.0.0</div>
          </div>
        </header>

        <div className="content-area animate-fade-in" key={activeTab}>
          {activeTab === 'overview' && <Overview healthData={healthData} />}
          {activeTab === 'analytics' && <AnalyticsSection />}
          {activeTab === 'contacts' && <ContactsSection />}
          {activeTab === 'demo' && <DemoSection />}
          {activeTab === 'campaigns' && <CampaignsSection />}
          {activeTab === 'marketing' && <MarketingSection />}
          {activeTab === 'auth' && <AuthSection />}
          {activeTab === 'events' && <EventsSection />}
          {activeTab === 'feedback' && <FeedbackSection />}
          {activeTab === 'bulk' && <BulkSection />}
          {activeTab === 'support' && <SupportSection />}
        </div>
      </main>
    </div>
  );
}

export default App;
