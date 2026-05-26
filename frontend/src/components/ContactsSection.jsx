import { useState, useEffect } from 'react';
import { Users, Search, RefreshCw, UserPlus, Filter } from 'lucide-react';
import { useToast } from './ToastContext';

export default function ContactsSection() {
  const { addToast } = useToast();
  const [contacts, setContacts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  const fetchContacts = async () => {
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/contacts/');
      const data = await res.json();
      if (res.ok) {
        setContacts(data.contacts || []);
      } else {
        addToast('Error fetching contacts', data.detail, 'error');
      }
    } catch (err) {
      addToast('Network Error', err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchContacts();
  }, []);

  const filteredContacts = contacts.filter(c => 
    (c.email?.toLowerCase().includes(searchTerm.toLowerCase())) ||
    (c.name?.toLowerCase().includes(searchTerm.toLowerCase())) ||
    (c.company?.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="animate-fade-in flex-col gap-6">
      
      {/* Header & Controls */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-xl font-bold flex items-center gap-2"><Users size={24} className="text-indigo-500"/> Address Book</h2>
          <p className="text-sm text-secondary mt-1">Manage your contacts, subscribers, and blacklists.</p>
        </div>
        <div className="flex gap-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-muted" size={16} />
            <input 
              type="text" 
              placeholder="Search contacts..." 
              className="form-input pl-10 py-2 w-64"
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
            />
          </div>
          <button className="btn btn-secondary" onClick={fetchContacts}><RefreshCw size={16}/></button>
          <button className="btn btn-primary" onClick={() => addToast('Not Implemented', 'Add contact slide-out coming soon!', 'info')}><UserPlus size={16}/> Add Contact</button>
        </div>
      </div>

      {/* Data Grid */}
      <div className="glass-panel overflow-hidden" style={{ borderRadius: '12px' }}>
        {loading ? (
          <div className="flex justify-center items-center py-12">
            <RefreshCw className="animate-spin text-indigo-500" size={32} />
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-color)', backgroundColor: 'rgba(0,0,0,0.2)' }}>
                  <th style={{ padding: '16px', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Name</th>
                  <th style={{ padding: '16px', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Email</th>
                  <th style={{ padding: '16px', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Company</th>
                  <th style={{ padding: '16px', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Tags</th>
                  <th style={{ padding: '16px', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Status</th>
                </tr>
              </thead>
              <tbody>
                {filteredContacts.length === 0 ? (
                  <tr>
                    <td colSpan="5" className="text-center py-8 text-secondary">No contacts found.</td>
                  </tr>
                ) : (
                  filteredContacts.map((c, i) => (
                    <tr key={c.email} style={{ borderBottom: i === filteredContacts.length - 1 ? 'none' : '1px solid var(--border-color)', transition: 'background 0.2s' }} className="hover:bg-white/5">
                      <td style={{ padding: '16px', fontWeight: 500 }}>{c.name || '—'}</td>
                      <td style={{ padding: '16px', color: 'var(--text-secondary)' }}>{c.email}</td>
                      <td style={{ padding: '16px', color: 'var(--text-secondary)' }}>{c.company || '—'}</td>
                      <td style={{ padding: '16px' }}>
                        {c.tags ? c.tags.split(',').map(tag => (
                          <span key={tag} className="badge badge-info" style={{ marginRight: '6px', fontSize: '0.7rem' }}>{tag.trim()}</span>
                        )) : '—'}
                      </td>
                      <td style={{ padding: '16px' }}>
                        {c.is_blacklisted ? (
                          <span className="badge badge-error">Blacklisted</span>
                        ) : c.is_unsubscribed ? (
                          <span className="badge badge-warning">Unsubscribed</span>
                        ) : (
                          <span className="badge badge-success">Active</span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
