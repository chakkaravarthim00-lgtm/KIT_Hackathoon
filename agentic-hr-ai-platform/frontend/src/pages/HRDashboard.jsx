import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Dashboard from '../components/Dashboard';

const NAV_ITEMS = [
  { id: 'dashboard',  label: 'Dashboard',        icon: '📊' },
  { id: 'employees',  label: 'Employees',         icon: '👥' },
  { id: 'leaves',     label: 'Leave Requests',    icon: '🏖️' },
  { id: 'onboarding', label: 'Onboarding',        icon: '🚀' },
  { id: 'workflows',  label: 'Workflows',         icon: '🔄' },
];

const MOCK_LEAVES = [
  { id: 'LVR-00011234', employee: 'Priya Sharma',  type: 'Annual',    dates: 'Mar 20–22, 2025', days: 3, status: 'pending' },
  { id: 'LVR-00011235', employee: 'Karthik Iyer',  type: 'Sick',      dates: 'Mar 13, 2025',    days: 1, status: 'approved' },
  { id: 'LVR-00011236', employee: 'Rahul Mehta',   type: 'Emergency', dates: 'Mar 14, 2025',    days: 1, status: 'pending' },
  { id: 'LVR-00011237', employee: 'Sita Raman',    type: 'Annual',    dates: 'Apr 1–5, 2025',   days: 5, status: 'rejected' },
];

const MOCK_EMPLOYEES = [
  { id: 'EMP-001001', name: 'Priya Sharma',  dept: 'Engineering', title: 'Senior SWE',         status: 'active',      leave: 14 },
  { id: 'EMP-001002', name: 'Rahul Mehta',   dept: 'HR',          title: 'HR Manager',          status: 'active',      leave: 21 },
  { id: 'EMP-001003', name: 'Ananya Nair',   dept: 'Marketing',   title: 'Marketing Executive', status: 'onboarding',  leave: 21 },
  { id: 'EMP-001004', name: 'Karthik Iyer',  dept: 'Finance',     title: 'Financial Analyst',   status: 'active',      leave: 7.5 },
];

const STATUS_BADGE = {
  active:     { cls: 'badge-success', label: 'Active' },
  onboarding: { cls: 'badge-info',    label: 'Onboarding' },
  inactive:   { cls: 'badge-warning', label: 'Inactive' },
  pending:    { cls: 'badge-warning', label: 'Pending' },
  approved:   { cls: 'badge-success', label: 'Approved' },
  rejected:   { cls: 'badge-error',   label: 'Rejected' },
};

export default function HRDashboard() {
  const navigate   = useNavigate();
  const [tab, setTab] = useState('dashboard');

  const handleLeaveAction = (id, action) => {
    alert(`Leave ${id} → ${action} (connect to /api/leave/${id}/approve)`);
  };

  return (
    <div className="app-layout">
      {/* Topbar */}
      <header className="topbar">
        <div className="topbar-brand">
          <div className="brand-dot" />
          HR AI Platform
          <span style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.3)', marginLeft: 8 }}>HR Dashboard</span>
        </div>
        <div className="topbar-user">
          <span>Rahul Mehta · HR Manager</span>
          <div className="avatar">RM</div>
          <button onClick={() => navigate('/login')} style={{ background: 'none', border: 'none', color: 'rgba(255,255,255,0.4)', cursor: 'pointer', fontSize: '0.8rem', marginLeft: 8 }}>Sign out</button>
        </div>
      </header>

      {/* Sidebar */}
      <nav className="sidebar">
        <div className="sidebar-section-label">Main Menu</div>
        {NAV_ITEMS.map(item => (
          <div key={item.id}
            className={`sidebar-item ${tab === item.id ? 'active' : ''}`}
            onClick={() => setTab(item.id)}>
            <span>{item.icon}</span>
            {item.label}
          </div>
        ))}
        <div className="sidebar-section-label" style={{ marginTop: 24 }}>Navigation</div>
        <div className="sidebar-item" onClick={() => navigate('/portal')}>
          <span>👤</span> Employee Portal
        </div>
        <div className="sidebar-item" onClick={() => navigate('/home')}>
          <span>🏠</span> Home
        </div>
      </nav>

      {/* Main */}
      <main className="main-content">
        {/* Dashboard */}
        {tab === 'dashboard' && (
          <div>
            <h1 style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 4 }}>HR Overview</h1>
            <p style={{ color: 'var(--gray-400)', fontSize: '0.875rem', marginBottom: 28 }}>
              {new Date().toLocaleDateString('en-IN', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
            </p>
            <Dashboard />
          </div>
        )}

        {/* Employees */}
        {tab === 'employees' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
              <h1 style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--navy-900)' }}>Employees</h1>
              <button className="btn btn-primary">+ Add Employee</button>
            </div>
            <div className="card">
              <div className="table-wrapper">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Employee ID</th><th>Name</th><th>Department</th><th>Job Title</th><th>Leave Balance</th><th>Status</th><th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {MOCK_EMPLOYEES.map(emp => {
                      const badge = STATUS_BADGE[emp.status] || {};
                      return (
                        <tr key={emp.id}>
                          <td><span className="font-mono" style={{ fontSize: '0.8rem', color: 'var(--teal-500)' }}>{emp.id}</span></td>
                          <td><strong style={{ color: 'var(--navy-900)' }}>{emp.name}</strong></td>
                          <td>{emp.dept}</td>
                          <td>{emp.title}</td>
                          <td><strong>{emp.leave}</strong> days</td>
                          <td><span className={`badge ${badge.cls}`}>{badge.label}</span></td>
                          <td>
                            <button className="btn btn-sm btn-outline" style={{ marginRight: 6 }}>View</button>
                            <button className="btn btn-sm btn-outline">Edit</button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* Leave Requests */}
        {tab === 'leaves' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
              <h1 style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--navy-900)' }}>Leave Requests</h1>
              <span className="badge badge-warning">{MOCK_LEAVES.filter(l => l.status === 'pending').length} Pending</span>
            </div>
            <div className="card">
              <div className="table-wrapper">
                <table className="table">
                  <thead>
                    <tr><th>Request ID</th><th>Employee</th><th>Type</th><th>Dates</th><th>Days</th><th>Status</th><th>Actions</th></tr>
                  </thead>
                  <tbody>
                    {MOCK_LEAVES.map(lr => {
                      const badge = STATUS_BADGE[lr.status] || {};
                      return (
                        <tr key={lr.id}>
                          <td><span className="font-mono" style={{ fontSize: '0.8rem', color: 'var(--teal-500)' }}>{lr.id}</span></td>
                          <td><strong style={{ color: 'var(--navy-900)' }}>{lr.employee}</strong></td>
                          <td>{lr.type}</td>
                          <td>{lr.dates}</td>
                          <td>{lr.days}</td>
                          <td><span className={`badge ${badge.cls}`}>{badge.label}</span></td>
                          <td>
                            {lr.status === 'pending' && (
                              <>
                                <button className="btn btn-sm" style={{ background: '#D1FAE5', color: '#065F46', marginRight: 6 }} onClick={() => handleLeaveAction(lr.id, 'approve')}>✅ Approve</button>
                                <button className="btn btn-sm btn-danger" onClick={() => handleLeaveAction(lr.id, 'reject')}>❌ Reject</button>
                              </>
                            )}
                            {lr.status !== 'pending' && <span style={{ color: 'var(--gray-400)', fontSize: '0.8rem' }}>Actioned</span>}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* Onboarding */}
        {tab === 'onboarding' && (
          <div>
            <h1 style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 24 }}>Active Onboarding</h1>
            {[{ name: 'Ananya Nair', dept: 'Marketing', progress: 20, days: 3 }].map(emp => (
              <div key={emp.name} className="card" style={{ marginBottom: 16, padding: '20px 24px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
                  <div>
                    <div style={{ fontWeight: 700, color: 'var(--navy-900)' }}>{emp.name}</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--gray-400)' }}>{emp.dept} · Day {emp.days} of onboarding</div>
                  </div>
                  <span className="badge badge-info">{emp.progress}% Complete</span>
                </div>
                <div className="progress-bar"><div className="progress-fill" style={{ width: `${emp.progress}%` }} /></div>
              </div>
            ))}
          </div>
        )}

        {/* Workflows */}
        {tab === 'workflows' && (
          <div>
            <h1 style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 24 }}>Workflow Engine</h1>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 20 }}>
              {[
                { name: 'Onboarding Workflow',   icon: '🚀', status: 'active',  runs: 7,   desc: 'Automates new hire setup from Day 1.' },
                { name: 'Leave Request Workflow', icon: '🏖️', status: 'active',  runs: 34,  desc: 'Balance check → approval → calendar update.' },
                { name: 'Offboarding Workflow',  icon: '👋', status: 'paused',  runs: 2,   desc: 'Requires human approval before execution.' },
                { name: 'Policy Q&A Agent',      icon: '📋', status: 'active',  runs: 120, desc: 'Answers HR policy queries from knowledge base.' },
              ].map(wf => (
                <div key={wf.name} className="card" style={{ padding: '22px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 12 }}>
                    <div style={{ fontSize: '2rem' }}>{wf.icon}</div>
                    <span className={`badge ${wf.status === 'active' ? 'badge-success' : 'badge-warning'}`}>
                      {wf.status === 'active' ? '● Active' : '⏸ Paused'}
                    </span>
                  </div>
                  <div style={{ fontWeight: 700, color: 'var(--navy-900)', marginBottom: 6 }}>{wf.name}</div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--gray-400)', marginBottom: 14 }}>{wf.desc}</div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--teal-500)', fontWeight: 600 }}>{wf.runs} runs this month</div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
