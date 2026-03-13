import React, { useState } from 'react';
import { leaveAPI } from '../services/api';

const LEAVE_TYPES = [
  { value: 'annual',    label: '🌴 Annual Leave' },
  { value: 'sick',      label: '🤒 Sick Leave' },
  { value: 'maternity', label: '👶 Maternity Leave' },
  { value: 'paternity', label: '👨‍👶 Paternity Leave' },
  { value: 'emergency', label: '🚨 Emergency Leave' },
  { value: 'unpaid',    label: '📋 Unpaid Leave' },
];

export default function LeaveRequest({ employeeId, onSuccess }) {
  const [form, setForm] = useState({
    leave_type: 'annual',
    start_date: '',
    end_date: '',
    reason: '',
  });
  const [loading, setLoading]     = useState(false);
  const [success, setSuccess]     = useState(false);
  const [error, setError]         = useState('');
  const [requestId, setRequestId] = useState('');

  const handleChange = (field, value) => {
    setForm(prev => ({ ...prev, [field]: value }));
    setError('');
  };

  const calcDays = () => {
    if (!form.start_date || !form.end_date) return 0;
    const start = new Date(form.start_date);
    const end   = new Date(form.end_date);
    if (end < start) return 0;
    let days = 0;
    const cur = new Date(start);
    while (cur <= end) {
      if (cur.getDay() !== 0 && cur.getDay() !== 6) days++;
      cur.setDate(cur.getDate() + 1);
    }
    return days;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.start_date || !form.end_date) { setError('Please select start and end dates.'); return; }
    if (new Date(form.end_date) < new Date(form.start_date)) { setError('End date must be after start date.'); return; }

    setLoading(true);
    setError('');
    try {
      const res = await leaveAPI.request({ ...form, employee_id: employeeId || 1 });
      setRequestId(res.data.request_id);
      setSuccess(true);
      if (onSuccess) onSuccess(res.data);
    } catch (err) {
      setError(err.message || 'Failed to submit leave request. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div style={{ textAlign: 'center', padding: '40px 24px' }}>
        <div style={{ fontSize: '3.5rem', marginBottom: 16 }}>✅</div>
        <h3 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--navy-900)', marginBottom: 8 }}>
          Leave Request Submitted!
        </h3>
        <p style={{ color: 'var(--gray-400)', fontSize: '0.9rem', marginBottom: 24 }}>
          Your request <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--teal-500)' }}>{requestId}</strong> is pending manager approval. You'll receive an email notification.
        </p>
        <button className="btn btn-outline" onClick={() => { setSuccess(false); setForm({ leave_type: 'annual', start_date: '', end_date: '', reason: '' }); }}>
          Submit Another Request
        </button>
      </div>
    );
  }

  const days = calcDays();

  return (
    <form onSubmit={handleSubmit}>
      <div className="form-group">
        <label className="form-label">Leave Type</label>
        <select className="form-select" value={form.leave_type} onChange={e => handleChange('leave_type', e.target.value)}>
          {LEAVE_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
        </select>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <div className="form-group">
          <label className="form-label">Start Date</label>
          <input
            type="date"
            className="form-input"
            value={form.start_date}
            min={new Date().toISOString().split('T')[0]}
            onChange={e => handleChange('start_date', e.target.value)}
          />
        </div>
        <div className="form-group">
          <label className="form-label">End Date</label>
          <input
            type="date"
            className="form-input"
            value={form.end_date}
            min={form.start_date || new Date().toISOString().split('T')[0]}
            onChange={e => handleChange('end_date', e.target.value)}
          />
        </div>
      </div>

      {days > 0 && (
        <div style={{ background: 'rgba(0,201,177,0.08)', border: '1px solid rgba(0,201,177,0.2)', borderRadius: 8, padding: '10px 16px', marginBottom: 20, display: 'flex', alignItems: 'center', gap: 8 }}>
          <span>📅</span>
          <span style={{ fontSize: '0.875rem', color: 'var(--teal-500)', fontWeight: 500 }}>
            {days} working day{days !== 1 ? 's' : ''} requested
          </span>
        </div>
      )}

      <div className="form-group">
        <label className="form-label">Reason (Optional)</label>
        <textarea
          className="form-textarea"
          placeholder="Briefly describe the reason for your leave..."
          value={form.reason}
          onChange={e => handleChange('reason', e.target.value)}
        />
      </div>

      {error && (
        <div style={{ background: '#FEE2E2', color: '#991B1B', padding: '10px 14px', borderRadius: 8, fontSize: '0.85rem', marginBottom: 16 }}>
          {error}
        </div>
      )}

      <button type="submit" className="btn btn-primary" style={{ width: '100%', justifyContent: 'center' }} disabled={loading}>
        {loading ? 'Submitting...' : '🏖️ Submit Leave Request'}
      </button>
    </form>
  );
}
