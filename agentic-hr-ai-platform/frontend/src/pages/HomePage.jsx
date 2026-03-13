import React from 'react';
import { useNavigate } from 'react-router-dom';

const FEATURES = [
  { icon: '🤖', title: 'AI HR Chatbot',          desc: 'Natural language queries answered instantly, 24/7.' },
  { icon: '🚀', title: 'Smart Onboarding',        desc: 'Guided task-based onboarding for every new hire.' },
  { icon: '🏖️', title: 'Leave Automation',        desc: 'Apply, track, and approve leave without manual effort.' },
  { icon: '📋', title: 'Policy Knowledge Base',   desc: 'Instant answers to any HR policy question.' },
  { icon: '🔄', title: 'Workflow Engine',          desc: 'Multi-step HR workflows orchestrated automatically.' },
  { icon: '👤', title: 'Human-in-the-Loop',       desc: 'Sensitive actions always require human approval.' },
];

export default function HomePage() {
  const navigate  = useNavigate();
  const user      = JSON.parse(localStorage.getItem('hr_user') || '{}');

  return (
    <div style={{ minHeight: '100vh', background: 'var(--gray-50)', fontFamily: 'var(--font-display)' }}>
      {/* Topbar */}
      <nav style={{
        position: 'sticky', top: 0, zIndex: 100,
        background: 'var(--navy-900)',
        padding: '0 40px', height: 64,
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        borderBottom: '1px solid rgba(255,255,255,0.08)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, color: 'white', fontWeight: 700, fontSize: '1.05rem' }}>
          <span style={{ fontSize: '1.4rem' }}>🤖</span>
          HR AI Platform
        </div>
        <div style={{ display: 'flex', gap: 12 }}>
          <button className="btn btn-outline" style={{ color: 'rgba(255,255,255,0.7)', borderColor: 'rgba(255,255,255,0.15)' }}
            onClick={() => navigate('/portal')}>Employee Portal</button>
          <button className="btn btn-primary" onClick={() => navigate('/dashboard')}>HR Dashboard →</button>
        </div>
      </nav>

      {/* Hero */}
      <div style={{
        background: 'linear-gradient(160deg, var(--navy-900) 0%, var(--navy-800) 60%, #1A4F6E 100%)',
        padding: '100px 40px 80px',
        textAlign: 'center',
        position: 'relative',
        overflow: 'hidden',
      }}>
        <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 80%, rgba(0,201,177,0.12) 0%, transparent 60%)' }} />
        <div style={{ position: 'relative', maxWidth: 720, margin: '0 auto' }}>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8, background: 'rgba(0,201,177,0.12)', border: '1px solid rgba(0,201,177,0.25)', borderRadius: 999, padding: '6px 16px', marginBottom: 28 }}>
            <span style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--teal-500)', display: 'inline-block' }} />
            <span style={{ fontSize: '0.8rem', color: 'var(--teal-400)', fontWeight: 500 }}>Powered by Claude AI</span>
          </div>
          <h1 style={{ fontSize: 'clamp(2.2rem, 5vw, 3.5rem)', fontWeight: 800, color: 'white', lineHeight: 1.15, letterSpacing: '-0.04em', marginBottom: 20 }}>
            HR Automation,<br />
            <span style={{ color: 'var(--teal-400)' }}>Powered by AI Agents</span>
          </h1>
          <p style={{ fontSize: '1.1rem', color: 'rgba(255,255,255,0.55)', lineHeight: 1.7, marginBottom: 40, maxWidth: 520, margin: '0 auto 40px' }}>
            Automate onboarding, leave management, and HR queries with intelligent AI agents that understand natural language and execute workflows autonomously.
          </p>
          <div style={{ display: 'flex', gap: 14, justifyContent: 'center', flexWrap: 'wrap' }}>
            <button className="btn btn-primary btn-lg" onClick={() => navigate('/portal')}>
              🚀 Get Started as Employee
            </button>
            <button className="btn btn-secondary btn-lg" onClick={() => navigate('/dashboard')}>
              📊 HR Dashboard
            </button>
          </div>
        </div>
      </div>

      {/* Features */}
      <div style={{ maxWidth: 1100, margin: '0 auto', padding: '80px 40px' }}>
        <h2 style={{ textAlign: 'center', fontSize: '2rem', fontWeight: 700, color: 'var(--navy-900)', letterSpacing: '-0.03em', marginBottom: 56 }}>
          Everything HR teams need
        </h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 24 }}>
          {FEATURES.map(f => (
            <div key={f.title} className="card" style={{ padding: '28px', transition: 'transform 0.2s, box-shadow 0.2s' }}
              onMouseEnter={e => e.currentTarget.style.transform = 'translateY(-4px)'}
              onMouseLeave={e => e.currentTarget.style.transform = 'translateY(0)'}>
              <div style={{ fontSize: '2rem', marginBottom: 14 }}>{f.icon}</div>
              <div style={{ fontWeight: 700, fontSize: '1.05rem', color: 'var(--navy-900)', marginBottom: 8 }}>{f.title}</div>
              <div style={{ fontSize: '0.875rem', color: 'var(--gray-400)', lineHeight: 1.6 }}>{f.desc}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Footer */}
      <footer style={{ borderTop: '1px solid var(--gray-200)', padding: '32px 40px', textAlign: 'center', color: 'var(--gray-400)', fontSize: '0.85rem' }}>
        Agentic HR AI Platform — Built with React + FastAPI + Claude API
      </footer>
    </div>
  );
}
