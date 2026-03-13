import React, { useState, useEffect } from 'react';
import { onboardingAPI } from '../services/api';

const MOCK_TASKS = [
  { id: 1, order_index: 1,  task_name: 'Submit Government-Issued ID',      is_completed: true,  completed_at: '2025-01-10', description: 'Passport or national ID card.' },
  { id: 2, order_index: 2,  task_name: 'Submit Proof of Address',           is_completed: true,  completed_at: '2025-01-10', description: 'Utility bill or bank statement (within 3 months).' },
  { id: 3, order_index: 3,  task_name: 'Complete Tax Registration Form',    is_completed: false, completed_at: null,          description: 'Fill out your tax/withholding form in the employee portal.' },
  { id: 4, order_index: 4,  task_name: 'Sign Employment Contract',          is_completed: false, completed_at: null,          description: 'Review and e-sign your offer letter and employment agreement.' },
  { id: 5, order_index: 5,  task_name: 'Set Up Company Email',              is_completed: false, completed_at: null,          description: 'IT will send credentials. Set up 2FA immediately.' },
  { id: 6, order_index: 6,  task_name: 'Complete Security Awareness Training', is_completed: false, completed_at: null,       description: 'Mandatory 30-min online module. Must be done within 48h.' },
  { id: 7, order_index: 7,  task_name: 'Review Employee Handbook',          is_completed: false, completed_at: null,          description: 'Read and acknowledge the employee handbook policies.' },
  { id: 8, order_index: 8,  task_name: 'Enroll in Health Benefits',         is_completed: false, completed_at: null,          description: 'Select your health, dental, and vision plan within 30 days.' },
  { id: 9, order_index: 9,  task_name: 'Set Up Payroll / Direct Deposit',   is_completed: false, completed_at: null,          description: 'Add your bank account details in the payroll portal.' },
  { id: 10, order_index: 10, task_name: 'Schedule Manager Orientation',     is_completed: false, completed_at: null,          description: 'Book a 1:1 with your manager in your first week.' },
];

export default function OnboardingForm({ employeeId }) {
  const [tasks, setTasks]       = useState(MOCK_TASKS);
  const [loading, setLoading]   = useState(false);
  const [completing, setCompleting] = useState(null);

  const completed = tasks.filter(t => t.is_completed).length;
  const total     = tasks.length;
  const pct       = Math.round((completed / total) * 100);

  const handleComplete = async (taskId) => {
    setCompleting(taskId);
    try {
      await onboardingAPI.completeTask(employeeId || 1, taskId);
      setTasks(prev => prev.map(t =>
        t.id === taskId ? { ...t, is_completed: true, completed_at: new Date().toISOString().split('T')[0] } : t
      ));
    } catch {
      // Demo: update local state even if API fails
      setTasks(prev => prev.map(t =>
        t.id === taskId ? { ...t, is_completed: true, completed_at: new Date().toISOString().split('T')[0] } : t
      ));
    } finally {
      setCompleting(null);
    }
  };

  return (
    <div>
      {/* Progress Summary */}
      <div style={{ background: 'var(--navy-900)', borderRadius: 'var(--radius-md)', padding: '24px', marginBottom: 24, color: 'white' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: 16 }}>
          <div>
            <div style={{ fontSize: '0.8rem', color: 'rgba(255,255,255,0.5)', fontWeight: 600, letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: 4 }}>Onboarding Progress</div>
            <div style={{ fontSize: '2.2rem', fontWeight: 700, letterSpacing: '-0.04em' }}>{pct}%</div>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ fontSize: '1.4rem', fontWeight: 700, color: 'var(--teal-400)' }}>{completed}/{total}</div>
            <div style={{ fontSize: '0.8rem', color: 'rgba(255,255,255,0.4)' }}>tasks complete</div>
          </div>
        </div>
        <div className="progress-bar" style={{ height: 10 }}>
          <div className="progress-fill" style={{ width: `${pct}%` }} />
        </div>
        {pct === 100 && (
          <div style={{ marginTop: 14, fontSize: '0.875rem', color: 'var(--teal-300)', fontWeight: 500 }}>
            🎉 Onboarding complete! Welcome to the team.
          </div>
        )}
      </div>

      {/* Task List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {tasks.map((task) => (
          <div key={task.id} style={{
            display: 'flex', alignItems: 'flex-start', gap: 14,
            padding: '16px 18px',
            borderRadius: 'var(--radius-md)',
            background: task.is_completed ? 'var(--gray-50)' : 'var(--white)',
            border: `1.5px solid ${task.is_completed ? 'var(--gray-200)' : 'var(--gray-200)'}`,
            transition: 'all 0.2s',
            opacity: task.is_completed ? 0.75 : 1,
          }}>
            {/* Checkbox / Status */}
            <div style={{
              width: 24, height: 24, borderRadius: 6, flexShrink: 0, marginTop: 2,
              background: task.is_completed ? 'var(--green-500)' : 'var(--gray-100)',
              border: task.is_completed ? 'none' : '2px solid var(--gray-300)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              color: 'white', fontSize: '0.8rem',
            }}>
              {task.is_completed ? '✓' : task.order_index}
            </div>

            {/* Task Info */}
            <div style={{ flex: 1 }}>
              <div style={{
                fontWeight: 600, fontSize: '0.9rem',
                color: task.is_completed ? 'var(--gray-400)' : 'var(--navy-900)',
                textDecoration: task.is_completed ? 'line-through' : 'none',
              }}>
                {task.task_name}
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--gray-400)', marginTop: 2 }}>
                {task.description}
              </div>
              {task.is_completed && task.completed_at && (
                <div style={{ fontSize: '0.75rem', color: 'var(--green-500)', marginTop: 4, fontWeight: 500 }}>
                  ✓ Completed {task.completed_at}
                </div>
              )}
            </div>

            {/* Action */}
            {!task.is_completed && (
              <button
                className="btn btn-sm btn-primary"
                style={{ flexShrink: 0 }}
                disabled={completing === task.id}
                onClick={() => handleComplete(task.id)}
              >
                {completing === task.id ? '...' : 'Mark Done'}
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
