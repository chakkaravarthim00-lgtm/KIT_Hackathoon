import React, { useState, useRef, useEffect } from 'react';
import { chatAPI } from '../services/api';

const QUICK_ACTIONS = [
  'Check my leave balance',
  'Apply for leave',
  'Maternity leave policy',
  'What documents do I need for onboarding?',
  'How do I update my bank details?',
];

const BOT_INTRO = `👋 Hi! I'm your AI HR Assistant. I can help you with:
• Leave requests & balance checks
• HR policy questions
• Onboarding guidance
• General HR queries

How can I help you today?`;

export default function Chatbot({ employeeId }) {
  const [messages, setMessages]   = useState([{ role: 'assistant', content: BOT_INTRO }]);
  const [input, setInput]         = useState('');
  const [sessionId, setSessionId] = useState('');
  const [loading, setLoading]     = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    const id = 'sess-' + Math.random().toString(36).slice(2, 10);
    setSessionId(id);
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const sendMessage = async (text) => {
    const userText = (text || input).trim();
    if (!userText) return;

    const userMsg = { role: 'user', content: userText };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const history = messages.slice(-10).map(m => ({ role: m.role, content: m.content }));
      const res = await chatAPI.sendMessage(sessionId, userText, employeeId, history);
      const reply = res.data?.reply || "I'm sorry, I couldn't process that. Please try again.";
      setMessages(prev => [...prev, { role: 'assistant', content: reply, intent: res.data?.intent }]);
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: '⚠️ I\'m having trouble connecting right now. Please check if the backend is running or contact HR directly at hr@company.com.',
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="chatbot-wrapper">
      {/* Header */}
      <div className="chatbot-header">
        <div className="bot-avatar">🤖</div>
        <div>
          <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>HR AI Assistant</div>
          <div style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.5)', display: 'flex', alignItems: 'center', gap: 6 }}>
            <span style={{ width: 7, height: 7, borderRadius: '50%', background: '#00C9B1', display: 'inline-block' }} />
            Online — Powered by Claude
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="chatbot-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role === 'user' ? 'user' : 'bot'}`}>
            {msg.role === 'assistant' && (
              <div style={{ width: 32, height: 32, borderRadius: '50%', background: 'linear-gradient(135deg,#00C9B1,#1E3A5F)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem', flexShrink: 0 }}>
                🤖
              </div>
            )}
            <div className="message-bubble">{msg.content}</div>
          </div>
        ))}

        {loading && (
          <div className="message bot">
            <div style={{ width: 32, height: 32, borderRadius: '50%', background: 'linear-gradient(135deg,#00C9B1,#1E3A5F)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem', flexShrink: 0 }}>🤖</div>
            <div className="typing-indicator">
              <span /><span /><span />
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Quick Actions */}
      <div className="quick-actions">
        {QUICK_ACTIONS.map(q => (
          <button key={q} className="quick-action-chip" onClick={() => sendMessage(q)}>
            {q}
          </button>
        ))}
      </div>

      {/* Input */}
      <div className="chatbot-input-area">
        <textarea
          className="chatbot-input"
          placeholder="Ask about leave, policies, onboarding..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={1}
        />
        <button className="chatbot-send-btn" onClick={() => sendMessage()} disabled={loading || !input.trim()}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <line x1="22" y1="2" x2="11" y2="13" /><polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </div>
    </div>
  );
}
