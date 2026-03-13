import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('employee');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    // Demo login — replace with real API auth
    await new Promise((r) => setTimeout(r, 800));

    if (!email || !password) {
      setError('Please enter your email and password.');
      setLoading(false);
      return;
    }

    localStorage.setItem('hr_user', JSON.stringify({ email, role, name: email.split('@')[0] }));
    navigate(role === 'hr' ? '/dashboard' : '/portal');
  };

  return (
    <div className="login-page">
      {/* Left panel */}
      <div className="login-left">
        <div className="login-left-content">
          <div className="login-logo">
            <div style={{ width: 36, height: 36, borderRadius: 10, background: 'linear-gradient(135deg,#00C9B1,#1E3A5F)', display:'flex',alignItems:'center',justifyContent:'center', fontSize: '1.2rem' }}>🤖</div>
            HR AI Platform
          </div>
          <h1 className="login-tagline">
            Smarter HR,<br />
            <span>Powered by AI.</span>
          </h1>
          <p className="login-sub">
            An agentic AI platform that automates onboarding, leave management, and HR queries — so your team can focus on what matters.
          </p>

          <div style={{ marginTop: 48, display: 'flex', flexDirection: 'column', gap: 16 }}>
            {['✅ 24/7 AI HR Assistant', '🏖️ Automated Leave Management', '🚀 Smart Onboarding Workflows'].map(f => (
              <div key={f} style={{ display: 'flex', alignItems: 'center', gap: 10, color: 'rgba(255,255,255,0.7)', fontSize: '0.9rem' }}>{f}</div>
            ))}
          </div>
        </div>
      </div>

      {/* Right panel */}
      <div className="login-right">
        <div className="login-form-box">
          <h2 className="login-form-title">Welcome back</h2>
          <p className="login-form-sub">Sign in to your HR portal</p>

          <form onSubmit={handleLogin}>
            <div className="form-group">
              <label className="form-label">Role</label>
              <div style={{ display: 'flex', gap: 10 }}>
                {['employee', 'hr'].map(r => (
                  <button
                    key={r}
                    type="button"
                    onClick={() => setRole(r)}
                    style={{
                      flex: 1, padding: '10px', borderRadius: 8, cursor: 'pointer', fontFamily: 'inherit',
                      fontSize: '0.875rem', fontWeight: 500, transition: 'all 0.18s',
                      background: role === r ? 'var(--teal-500)' : 'var(--gray-100)',
                      color: role === r ? 'var(--navy-900)' : 'var(--gray-600)',
                      border: role === r ? '1.5px solid var(--teal-500)' : '1.5px solid var(--gray-200)',
                    }}
                  >
                    {r === 'hr' ? '👔 HR Staff' : '👤 Employee'}
                  </button>
                ))}
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input
                type="email"
                className="form-input"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Password</label>
              <input
                type="password"
                className="form-input"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>

            {error && (
              <div style={{ background: '#FEE2E2', color: '#991B1B', padding: '10px 14px', borderRadius: 8, fontSize: '0.85rem', marginBottom: 16 }}>
                {error}
              </div>
            )}

            <button type="submit" className="btn btn-primary btn-lg" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
              {loading ? 'Signing in...' : 'Sign In →'}
            </button>
          </form>

          <p style={{ marginTop: 20, textAlign: 'center', fontSize: '0.8rem', color: 'var(--gray-400)' }}>
            Demo credentials: any email + any password
          </p>
        </div>
      </div>
    </div>
  );
}
