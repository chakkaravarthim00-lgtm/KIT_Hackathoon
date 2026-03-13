import React from 'react';

export default function Dashboard({ stats = {}, recentActivity = [] }) {
  const defaultStats = {
    totalEmployees:    stats.totalEmployees    ?? 124,
    activeOnboarding:  stats.activeOnboarding  ?? 7,
    pendingLeaves:     stats.pendingLeaves      ?? 12,
    queriesResolved:   stats.queriesResolved    ?? 98,
  };

  const statCards = [
    { label: 'Total Employees',   value: defaultStats.totalEmployees,   icon: '👥', color: '#DBEAFE', iconColor: '#1E40AF' },
    { label: 'Active Onboarding', value: defaultStats.activeOnboarding,  icon: '🚀', color: '#D1FAE5', iconColor: '#065F46' },
    { label: 'Pending Leaves',    value: defaultStats.pendingLeaves,     icon: '🏖️', color: '#FEF3C7', iconColor: '#92400E' },
    { label: 'Queries Resolved',  value: `${defaultStats.queriesResolved}%`, icon: '🤖', color: 'rgba(0,201,177,0.12)', iconColor: '#00C9B1' },
  ];

  const defaultActivity = recentActivity.length > 0 ? recentActivity : [
    { type: 'leave',      text: 'Priya Sharma applied for annual leave (3 days)',      time: '2 min ago',  status: 'pending' },
    { type: 'onboarding', text: 'Ananya Nair completed "Submit Government ID" task',    time: '15 min ago', status: 'success' },
    { type: 'query',      text: 'HR Bot answered: "What is the maternity leave policy?"', time: '32 min ago', status: 'info' },
    { type: 'leave',      text: 'Karthik Iyer\'s sick leave was approved',               time: '1 hr ago',   status: 'success' },
    { type: 'onboarding', text: 'Raj Kumar started onboarding workflow',                time: '2 hr ago',   status: 'info' },
  ];

  const statusColor = { pending: '#F59E0B', success: '#10B981', info: '#3B82F6', error: '#EF4444' };
  const typeIcon    = { leave: '🏖️', onboarding: '🚀', query: '💬', policy: '📋' };

  return (
    <div>
      {/* Stat Cards */}
      <div className="stat-grid">
        {statCards.map(card => (
          <div key={card.label} className="stat-card">
            <div className="stat-icon" style={{ background: card.color }}>
              <span style={{ fontSize: '1.3rem' }}>{card.icon}</span>
            </div>
            <div className="stat-value">{card.value}</div>
            <div className="stat-label">{card.label}</div>
          </div>
        ))}
      </div>

      {/* Activity Feed */}
      <div className="card">
        <div className="card-header">
          <span className="card-title">Recent Activity</span>
          <span className="badge badge-teal">Live</span>
        </div>
        <div className="card-body" style={{ padding: 0 }}>
          {defaultActivity.map((item, i) => (
            <div key={i} style={{
              display: 'flex', alignItems: 'flex-start', gap: 14,
              padding: '16px 24px',
              borderBottom: i < defaultActivity.length - 1 ? '1px solid var(--gray-100)' : 'none',
            }}>
              <div style={{
                width: 36, height: 36, borderRadius: 10,
                background: 'var(--gray-100)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: '1rem', flexShrink: 0,
              }}>
                {typeIcon[item.type] || '📌'}
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: '0.875rem', color: 'var(--gray-900)', lineHeight: 1.4 }}>{item.text}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--gray-400)', marginTop: 3 }}>{item.time}</div>
              </div>
              <div style={{
                width: 8, height: 8, borderRadius: '50%',
                background: statusColor[item.status] || '#94A3B8',
                marginTop: 6, flexShrink: 0,
              }} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
