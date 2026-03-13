import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Chatbot from '../components/Chatbot';
import LeaveRequest from '../components/LeaveRequest';
import OnboardingForm from '../components/OnboardingForm';

const NAV = [
  { id: 'chatbot',    label: 'AI Assistant',    icon: '🤖' },
  { id: 'leave',      label: 'Apply Leave',      icon: '🏖️' },
  { id: 'onboarding', label: 'My Onboarding',    icon: '🚀' },
  { id: 'balance',    label: 'Leave Balance',    icon: '📊' },
  { id: 'profile',    label: 'My Profile',       icon: '👤' },
];

const LEAVE_BALANCE = [
  { type: 'Annual Leave',    used: 7,  total: 21, color: '#3B82F6' },
  { type: 'Sick Leave',      used: 2,  total: 10, color: '#10B981' },
  { type: 'Emergency Leave', used: 0,  total: 3,  color: '#F59E0B' },
];

export default function EmployeePortal() {
  const navigate = useNavigate();
  const [tab, setTab] = useState('chatbot');
  const user = JSON.parse(localStorage.getItem('hr_user') || '{}');
  const initials = (user.name || 'U').slice(0, 2).toUpperCase();

  return (
    <div className="app-layout">
      {/* Topbar */}
      <header className="topbar">
        <div className="topbar-brand">
          <div className="brand-dot" />
          HR AI Platform
          <span style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.3)', marginLeft: 8 }}>Employee Portal</span>
        </div>
        <div className="topbar-user">
          <span>{user.email || 'employee@company.com'}</span>
          <div className="avatar">{initials}</div>
          <button onClick={() => navigate('/login')} style={{ background: 'none', border: 'none', color: 'rgba(255,255,255,0.4)', cursor: 'pointer', fontSize: '0.8rem', marginLeft: 8 }}>Sign out</button>
        </div>
      </header>

      {/* Sidebar */}
      <nav className="sidebar">
        <div style={{ padding: '16px 20px 24px' }}>
          <div style={{ width: 48, height: 48, borderRadius: '50%', background: 'linear-gradient(135deg, var(--teal-500), var(--navy-700))', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontWeight: 700, fontSize: '1.1rem', marginBottom: 12 }}>
            {initials}
          </div>
          <div style={{ color: 'white', fontWeight: 600, fontSize: '0.9rem' }}>{user.name || 'Employee'}</div>
          <div style={{ color: 'rgba(255,255,255,0.4)', fontSize: '0.75rem', marginTop: 2 }}>Software Engineer</div>
        </div>

        <div className="sidebar-section-label">My HR Portal</div>
        {NAV.map(item => (
          <div key={item.id}
            className={`sidebar-item ${tab === item.id ? 'active' : ''}`}
            onClick={() => setTab(item.id)}>
            <span>{item.icon}</span> {item.label}
          </div>
        ))}

        <div className="sidebar-section-label" style={{ marginTop: 24 }}>Quick Links</div>
        <div className="sidebar-item" onClick={() => navigate('/home')}><span>🏠</span> Home</div>
      </nav>

      {/* Main */}
      <main className="main-content">

        {/* AI Chatbot */}
        {tab === 'chatbot' && (
          <div>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 4 }}>AI HR Assistant</h1>
            <p style={{ color: 'var(--gray-400)', fontSize: '0.875rem', marginBottom: 20 }}>Ask me anything about leave, policies, or HR processes.</p>
            <Chatbot employeeId={1} />
          </div>
        )}

        {/* Leave Request */}
        {tab === 'leave' && (
          <div style={{ maxWidth: 560 }}>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 4 }}>Apply for Leave</h1>
            <p style={{ color: 'var(--gray-400)', fontSize: '0.875rem', marginBottom: 24 }}>Your request will be sent to your manager for approval.</p>
            <div className="card"><div className="card-body"><LeaveRequest employeeId={1} /></div></div>
          </div>
        )}

        {/* Onboarding */}
        {tab === 'onboarding' && (
          <div>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 4 }}>My Onboarding</h1>
            <p style={{ color: 'var(--gray-400)', fontSize: '0.875rem', marginBottom: 24 }}>Complete all tasks to finish your onboarding journey.</p>
            <OnboardingForm employeeId={1} />
          </div>
        )}

        {/* Leave Balance */}
        {tab === 'balance' && (
          <div>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 24 }}>Leave Balance</h1>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: 20, marginBottom: 28 }}>
              {LEAVE_BALANCE.map(lb => {
                const remaining = lb.total - lb.used;
                const pct = Math.round((lb.used / lb.total) * 100);
                return (
                  <div key={lb.type} className="card" style={{ padding: '24px' }}>
                    <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--gray-400)', textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 14 }}>{lb.type}</div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: 14 }}>
                      <div style={{ fontSize: '2.4rem', fontWeight: 800, letterSpacing: '-0.05em', color: 'var(--navy-900)', lineHeight: 1 }}>{remaining}</div>
                      <div style={{ textAlign: 'right', fontSize: '0.8rem', color: 'var(--gray-400)' }}>
                        <div>{lb.used} used</div>
                        <div>{lb.total} total</div>
                      </div>
                    </div>
                    <div className="progress-bar">
                      <div style={{ height: '100%', width: `${pct}%`, background: lb.color, borderRadius: 999, transition: 'width 0.6s ease' }} />
                    </div>
                    <div style={{ marginTop: 8, fontSize: '0.75rem', color: 'var(--gray-400)' }}>{pct}% used</div>
                  </div>
                );
              })}
            </div>

            {/* Leave history */}
            <div className="card">
              <div className="card-header"><span className="card-title">Recent Leave History</span></div>
              <div className="table-wrapper">
                <table className="table">
                  <thead><tr><th>Request ID</th><th>Type</th><th>Dates</th><th>Days</th><th>Status</th></tr></thead>
                  <tbody>
                    {[
                      { id: 'LVR-00009901', type: 'Annual',    dates: 'Dec 23–27, 2024', days: 5, status: 'approved' },
                      { id: 'LVR-00009732', type: 'Sick',      dates: 'Nov 12, 2024',    days: 1, status: 'approved' },
                      { id: 'LVR-00009521', type: 'Annual',    dates: 'Oct 14–18, 2024', days: 5, status: 'approved' },
                    ].map(lr => (
                      <tr key={lr.id}>
                        <td><span className="font-mono" style={{ fontSize: '0.8rem', color: 'var(--teal-500)' }}>{lr.id}</span></td>
                        <td>{lr.type}</td>
                        <td>{lr.dates}</td>
                        <td>{lr.days}</td>
                        <td><span className="badge badge-success">{lr.status}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* Profile */}
        {tab === 'profile' && (
          <div style={{ maxWidth: 540 }}>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 24 }}>My Profile</h1>
            <div className="card">
              <div style={{ padding: '28px', borderBottom: '1px solid var(--gray-100)', display: 'flex', alignItems: 'center', gap: 18 }}>
                <div style={{ width: 64, height: 64, borderRadius: '50%', background: 'linear-gradient(135deg,var(--teal-500),var(--navy-700))', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontSize: '1.5rem', fontWeight: 700 }}>{initials}</div>
                <div>
                  <div style={{ fontWeight: 700, fontSize: '1.1rem', color: 'var(--navy-900)' }}>{user.name || 'Priya Sharma'}</div>
                  <div style={{ color: 'var(--gray-400)', fontSize: '0.875rem' }}>Senior Software Engineer · Engineering</div>
                  <span className="badge badge-success" style={{ marginTop: 6 }}>Active</span>
                </div>
              </div>
              <div className="card-body">
                {[
                  { label: 'Employee ID',  value: 'EMP-001001' },
                  { label: 'Email',        value: user.email || 'priya@company.com' },
                  { label: 'Department',   value: 'Engineering' },
                  { label: 'Manager',      value: 'Rahul Mehta' },
                  { label: 'Hire Date',    value: 'March 15, 2022' },
                ].map(f => (
                  <div key={f.label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 0', borderBottom: '1px solid var(--gray-100)' }}>
                    <span style={{ fontSize: '0.85rem', color: 'var(--gray-400)', fontWeight: 500 }}>{f.label}</span>
                    <span style={{ fontSize: '0.875rem', color: 'var(--navy-900)', fontWeight: 500 }}>{f.value}</span>
                  </div>
                ))}
                <button className="btn btn-outline" style={{ marginTop: 20, width: '100%', justifyContent: 'center' }}>Edit Profile</button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
