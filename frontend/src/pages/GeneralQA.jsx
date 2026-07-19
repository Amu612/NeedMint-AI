import React, { useState, useRef, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api/client';

export const GeneralQA = () => {
  const { jobId } = useParams();
  const [qaInput, setQaInput] = useState('');
  const [qaLoading, setQaLoading] = useState(false);
  const [qaHistory, setQaHistory] = useState([
    {
      role: 'assistant',
      text: 'Hello! I am your NeedMint AI dataset assistant. Ask me anything about the customer reviews, complaints, features, or pain points in the dataset.'
    }
  ]);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [qaHistory]);

  const handleSendQA = async (e) => {
    e.preventDefault();
    if (!qaInput.trim() || qaLoading) return;

    const userMessage = qaInput;
    setQaInput('');
    setQaHistory((prev) => [...prev, { role: 'user', text: userMessage }]);
    setQaLoading(true);

    try {
      const response = await api.askRAG(jobId, userMessage, '');
      setQaHistory((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: response.answer,
          evidence: response.evidence || [],
          limitations: response.limitations || []
        }
      ]);
    } catch (err) {
      setQaHistory((prev) => [
        ...prev,
        { role: 'assistant', text: `Sorry, I encountered an error: ${err.message}` }
      ]);
    } finally {
      setQaLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: '860px', margin: '0 auto' }} className="space-y-6">
      {/* Navigation & Header */}
      <div className="flex items-center justify-between pb-4 mb-4 border-b" style={{ borderColor: 'var(--border)' }}>
        <div className="space-y-1">
          <Link
            to={`/job/${jobId}/dashboard`}
            className="btn-ghost"
            style={{ textDecoration: 'none', fontSize: '0.875rem' }}
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
              <path d="M9 2L4 7l5 5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            Dashboard
          </Link>
          <h1
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(1.5rem, 4vw, 2.25rem)',
              fontWeight: 700,
              color: 'var(--charcoal)',
              letterSpacing: '-0.02em',
              lineHeight: 1.2
            }}
          >
            Dataset Explorer Q&A
          </h1>
        </div>
        <span className="badge badge-forest" style={{ fontSize: '0.6875rem', letterSpacing: '0.1em' }}>
          RAG Search Active
        </span>
      </div>

      {/* Main Chat Interface */}
      <div
        className="surface"
        style={{
          padding: '1.5rem 1.75rem',
          height: '620px',
          display: 'flex',
          flexDirection: 'column',
          background: 'rgba(252, 252, 250, 0.8)',
          boxShadow: 'var(--shadow-lg)'
        }}
      >
        {/* Messages list */}
        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1rem', paddingRight: '4px' }}>
          {qaHistory.map((msg, idx) => (
            <div key={idx} className="space-y-1">
              <div className={msg.role === 'user' ? 'bubble-user' : 'bubble-assistant'}>
                <p style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{msg.text}</p>

                {/* References */}
                {msg.evidence && msg.evidence.length > 0 && (
                  <div style={{ borderTop: '1px solid rgba(214, 194, 154, 0.3)', marginTop: '0.75rem', paddingTop: '0.75rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.6875rem', fontWeight: 700, color: 'var(--bronze)', letterSpacing: '0.07em', textTransform: 'uppercase', margin: 0 }}>
                      Supporting Dataset Citations
                    </p>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                      {msg.evidence.slice(0, 3).map((ev, eidx) => (
                        <div
                          key={eidx}
                          style={{
                            background: 'rgba(248, 247, 242, 0.7)',
                            border: '1px solid var(--border)',
                            borderRadius: 'var(--radius-sm)',
                            padding: '0.625rem 0.875rem',
                            fontFamily: 'var(--font-sans)',
                            fontSize: '0.75rem',
                            color: 'var(--bronze)',
                            fontStyle: 'italic',
                            lineHeight: 1.5
                          }}
                        >
                          "{ev.text}"
                          <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--forest)', fontWeight: 600, fontSize: '0.6875rem', marginLeft: '6px' }}>
                            [{ev.source_row_id}]
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
          {qaLoading && (
            <div className="bubble-assistant">
              <div className="dot-loader flex gap-1.5" style={{ padding: '0.25rem 0' }}>
                <span /><span /><span />
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* Input box */}
        <form
          onSubmit={handleSendQA}
          style={{
            marginTop: '1rem',
            paddingTop: '1rem',
            borderTop: '1px solid var(--border)',
            display: 'flex',
            gap: '0.75rem'
          }}
        >
          <input
            type="text"
            value={qaInput}
            onChange={(e) => setQaInput(e.target.value)}
            placeholder="Ask questions (e.g., 'What are the main performance issues people mention?')"
            disabled={qaLoading}
            id="general-qa-input"
            className="input-warm"
            style={{ flex: 1 }}
          />
          <button
            type="submit"
            disabled={qaLoading || !qaInput.trim()}
            id="general-qa-send-btn"
            className="btn-primary"
            style={{ padding: '0.75rem 1.5rem', fontSize: '0.875rem' }}
          >
            Ask AI
          </button>
        </form>
      </div>
    </div>
  );
};

export default GeneralQA;
