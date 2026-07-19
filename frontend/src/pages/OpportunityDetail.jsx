import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../api/client';

export const OpportunityDetail = () => {
  const { jobId, opportunityId } = useParams();
  const navigate = useNavigate();

  const [opportunity, setOpportunity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Tab states for evidence
  const [activeTab, setActiveTab] = useState('supporting');

  // Q&A chatbot state
  const [qaInput, setQaInput] = useState('');
  const [qaLoading, setQaLoading] = useState(false);
  const [qaHistory, setQaHistory] = useState([
    { role: 'assistant', text: 'Hi! Ask me anything about this opportunity, the matching user feedback, workarounds, or agent reasoning.' }
  ]);
  const chatEndRef = useRef(null);

  useEffect(() => {
    const fetchDetail = async () => {
      try {
        setLoading(true);
        const data = await api.getOpportunityDetail(jobId, opportunityId);
        setOpportunity(data);
      } catch (err) {
        setError(err.message || 'Failed to load opportunity details.');
      } finally {
        setLoading(false);
      }
    };

    fetchDetail();
  }, [jobId, opportunityId]);

  useEffect(() => {
    // Auto-scroll chat to bottom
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
      const response = await api.askRAG(jobId, userMessage, opportunityId);
      setQaHistory((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: response.answer,
          evidence: response.evidence || [],
          limitations: response.limitations || [],
        },
      ]);
    } catch (err) {
      setQaHistory((prev) => [
        ...prev,
        { role: 'assistant', text: `Sorry, I encountered an error: ${err.message}` },
      ]);
    } finally {
      setQaLoading(false);
    }
  };

  const getVerdictBadgeClass = (verdict) => {
    switch (verdict?.toLowerCase()) {
      case 'accept':
      case 'verified':
      case 'strong_evidence':
      case 'supporting':
      case 'pass':
      case 'segment_identified':
      case 'mvp_proposed':
      case 'identified':
        return 'badge-success';
      case 'reject':
      case 'contradicted':
      case 'contradicting':
      case 'rejected':
      case 'fail':
        return 'badge-error';
      default:
        return 'badge-warning';
    }
  };

  /* ── Loading ── */
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center animate-fade-in" style={{ minHeight: '420px', gap: '1rem' }}>
        <div className="h-10 w-10 rounded-full border-2 animate-spin" style={{ borderColor: 'rgba(39,64,58,0.15)', borderTopColor: 'var(--forest)' }} />
        <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)' }}>
          Loading opportunity intelligence…
        </p>
      </div>
    );
  }

  /* ── Error ── */
  if (error || !opportunity) {
    return (
      <div
        className="animate-fade-slide-up"
        style={{ maxWidth: '480px', margin: '4rem auto 0', background: 'var(--error-light)', border: '1px solid rgba(192,57,43,0.2)', borderRadius: 'var(--radius-xl)', padding: '2.5rem', textAlign: 'center' }}
      >
        <svg width="40" height="40" viewBox="0 0 40 40" fill="none" style={{ margin: '0 auto 1rem' }}>
          <circle cx="20" cy="20" r="18" stroke="#C0392B" strokeWidth="2"/>
          <path d="M20 12v10M20 30v-2" stroke="#C0392B" strokeWidth="2" strokeLinecap="round"/>
        </svg>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.375rem', fontWeight: 600, color: 'var(--charcoal)', marginBottom: '0.5rem' }}>
          Error Loading Details
        </h3>
        <p style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--error)', background: 'rgba(255,255,255,0.6)', border: '1px solid rgba(192,57,43,0.15)', borderRadius: 'var(--radius-sm)', padding: '0.75rem', marginBottom: '1.5rem' }}>
          {error}
        </p>
        <button onClick={() => navigate(`/job/${jobId}/dashboard`)} className="btn-primary" id="back-to-dashboard-err-btn">
          Back to Dashboard
        </button>
      </div>
    );
  }

  const scoreTotal = Math.round(opportunity.score?.total || 0);
  const scoreDetails = opportunity.score || {};
  const supportEvidence = opportunity.evidence?.supporting || [];
  const contradictEvidence = opportunity.evidence?.contradicting || [];
  const agentVerdictsMap = opportunity.agent_verdicts || {};

  const scoreColor =
    scoreTotal >= 70 ? 'var(--forest)' :
    scoreTotal >= 45 ? 'var(--warning)' :
    'var(--bronze)';

  const trendLabel =
    opportunity.trend === 'rising' || opportunity.trend === 'growing' ? 'Rising ↑' :
    opportunity.trend === 'falling' || opportunity.trend === 'declining' ? 'Falling ↓' :
    'Stable →';

  const getAgentName = (key) => {
    if (key === 'pain_miner') return 'Pain Miner Agent';
    if (key === 'demand') return 'Demand Analyst Agent';
    if (key === 'competition') return 'Competition Verifier Agent';
    if (key === 'contradiction') return 'Adversarial Contradiction Agent';
    if (key === 'market') return 'Target Market Agent';
    if (key === 'mvp') return 'MVP Validation Agent';
    if (key === 'evidence_judge') return 'Consensus Evidence Judge';
    return key.replace(/_/g, ' ');
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>

      {/* ── Breadcrumb ── */}
      <div className="flex items-center justify-between animate-fade-in">
        <Link
          to={`/job/${jobId}/dashboard`}
          id="back-to-dashboard-link"
          className="btn-ghost"
          style={{ textDecoration: 'none', fontSize: '0.875rem' }}
        >
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <path d="M9 2L4 7l5 5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
          Dashboard
        </Link>
        <span
          style={{
            fontFamily: 'var(--font-mono)',
            fontSize: '0.6875rem',
            color: 'var(--bronze)',
            opacity: 0.6,
          }}
        >
          {opportunityId}
        </span>
      </div>

      {/* ── Main Header Panel ── */}
      <div
        className="surface animate-fade-slide-up"
        style={{ padding: '2rem 2.25rem' }}
      >
        <div className="flex flex-col md:flex-row gap-6 justify-between items-start">
          {/* Title & meta */}
          <div className="flex-1 space-y-4">
            <h1
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: 'clamp(1.5rem, 4vw, 2.25rem)',
                fontWeight: 700,
                color: 'var(--charcoal)',
                lineHeight: 1.2,
                letterSpacing: '-0.02em',
              }}
            >
              {opportunity.title}
            </h1>

            <div className="flex flex-wrap gap-2">
              {opportunity.keywords.map((kw) => (
                <span
                  key={kw}
                  style={{
                    fontFamily: 'var(--font-mono)',
                    fontSize: '0.6875rem',
                    color: 'var(--bronze)',
                    background: 'rgba(138,116,96,0.07)',
                    border: '1px solid rgba(138,116,96,0.18)',
                    borderRadius: 'var(--radius-sm)',
                    padding: '0.2rem 0.55rem',
                  }}
                >
                  #{kw}
                </span>
              ))}
              <span className="badge badge-neutral" style={{ fontSize: '0.6875rem' }}>
                Trend: {trendLabel}
              </span>
            </div>

            <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.9375rem', color: 'var(--bronze)', lineHeight: 1.7 }}>
              {opportunity.description}
            </p>
          </div>

          {/* Score Ring */}
          <div
            style={{
              flexShrink: 0,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: '0.75rem',
              padding: '1.5rem 2rem',
              background: 'rgba(248,247,242,0.95)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius-lg)',
              boxShadow: 'var(--shadow-sm)',
              minWidth: '140px',
              alignSelf: 'flex-start',
            }}
          >
            <div
              style={{
                width: '96px',
                height: '96px',
                borderRadius: '50%',
                border: `4px solid ${scoreColor}`,
                background: `${scoreColor}10`,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: `0 0 0 8px ${scoreColor}0A, 0 4px 20px ${scoreColor}20`,
              }}
            >
              <span
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: '2.25rem',
                  fontWeight: 700,
                  color: scoreColor,
                  lineHeight: 1,
                  letterSpacing: '-0.02em',
                }}
              >
                {scoreTotal}
              </span>
            </div>
            <span
              className="text-label"
              style={{ textAlign: 'center' }}
            >
              Demand Score
            </span>
          </div>
        </div>
      </div>

      {/* ── Two-Column Layout ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">

        {/* LEFT — Score Breakdown + Agents + Evidence */}
        <div className="lg:col-span-2 space-y-5">

          {/* Score Breakdown */}
          <div className="surface animate-fade-slide-up delay-100" style={{ padding: '1.75rem 2rem' }}>
            <h2
              style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '0.9375rem', color: 'var(--charcoal)', marginBottom: '1.25rem' }}
            >
              Scoring Breakdown
            </h2>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {[
                { label: 'Frequency',       val: scoreDetails.frequency,              max: 20.0 },
                { label: 'Urgency',         val: scoreDetails.urgency,                max: 15.0 },
                { label: 'Willingness Pay', val: scoreDetails.willingness_to_pay,     max: 10.0 },
                { label: 'Growth Trend',    val: scoreDetails.growth_trend,           max: 15.0 },
                { label: 'Solution Gap',    val: scoreDetails.solution_gap,           max: 10.0 },
                { label: 'Evidence Divers.',val: scoreDetails.evidence_diversity,     max: 10.0 },
                { label: 'Geographic',      val: scoreDetails.geographic_concentration, max: 5.0 },
                { label: 'Anomaly',         val: scoreDetails.anomaly_emergence,      max: 5.0 },
                { label: 'Coherence',       val: scoreDetails.cluster_coherence,      max: 10.0 },
              ].map((comp) => {
                const pct = comp.max > 0 ? Math.min((comp.val / comp.max) * 100, 100) : 0;
                const fillColor =
                  pct >= 70 ? 'var(--forest)' :
                  pct >= 40 ? 'var(--champagne-dark)' :
                  'var(--bronze-light)';

                return (
                  <div
                    key={comp.label}
                    style={{
                      background: 'rgba(248,247,242,0.95)',
                      border: '1px solid var(--border)',
                      borderRadius: 'var(--radius-md)',
                      padding: '0.875rem',
                    }}
                  >
                    <div className="flex justify-between items-center mb-2">
                      <span style={{ fontFamily: 'var(--font-sans)', fontSize: '0.6875rem', fontWeight: 600, color: 'var(--bronze)', letterSpacing: '0.04em' }}>
                        {comp.label.toUpperCase()}
                      </span>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', fontWeight: 600, color: 'var(--charcoal)' }}>
                        {(comp.val || 0).toFixed(1)}
                        <span style={{ color: 'var(--bronze)', fontWeight: 400 }}> / {comp.max}</span>
                      </span>
                    </div>
                    <div className="progress-track" style={{ height: '5px' }}>
                      <div
                        style={{
                          height: '100%',
                          width: `${pct}%`,
                          background: fillColor,
                          borderRadius: 'var(--radius-pill)',
                          transition: 'width 0.8s var(--ease-spring)',
                        }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>

            {scoreDetails.explanation && (
              <div
                style={{
                  marginTop: '1.25rem',
                  background: 'rgba(39,64,58,0.04)',
                  border: '1px solid rgba(39,64,58,0.12)',
                  borderRadius: 'var(--radius-md)',
                  padding: '0.875rem 1rem',
                  fontFamily: 'var(--font-sans)',
                  fontSize: '0.875rem',
                  color: 'var(--bronze)',
                  lineHeight: 1.65,
                }}
              >
                <strong style={{ color: 'var(--forest)' }}>Scoring Insight: </strong>
                {scoreDetails.explanation}
              </div>
            )}
          </div>

          {/* Multi-Agent Verdicts */}
          <div className="surface animate-fade-slide-up delay-200" style={{ padding: '1.75rem 2rem' }}>
            <h2 style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '0.9375rem', color: 'var(--charcoal)', marginBottom: '1.25rem' }}>
              Multi-Agent Verdicts
            </h2>

            <div className="space-y-3">
              {Object.keys(agentVerdictsMap).length === 0 ? (
                <p style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8125rem', color: 'var(--bronze)', fontStyle: 'italic' }}>
                  No agent validations available.
                </p>
              ) : (
                Object.keys(agentVerdictsMap).map((agentKey) => {
                  const agentData = agentVerdictsMap[agentKey] || {};
                  const isJudge = agentKey === 'evidence_judge';

                  return (
                    <div
                      key={agentKey}
                      style={{
                        background: isJudge ? 'rgba(214,194,154,0.07)' : 'rgba(248,247,242,0.9)',
                        border: isJudge ? '1px solid rgba(214,194,154,0.45)' : '1px solid var(--border)',
                        borderRadius: 'var(--radius-md)',
                        padding: '1rem 1.125rem',
                        transition: 'background 0.2s',
                      }}
                      onMouseEnter={e => { e.currentTarget.style.background = isJudge ? 'rgba(214,194,154,0.12)' : 'rgba(248,247,242,1)'; }}
                      onMouseLeave={e => { e.currentTarget.style.background = isJudge ? 'rgba(214,194,154,0.07)' : 'rgba(248,247,242,0.9)'; }}
                    >
                      <div className="flex justify-between items-start sm:items-center flex-col sm:flex-row gap-2 mb-2.5">
                        <div>
                          <h4 style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '0.875rem', color: 'var(--charcoal)' }}>
                            {getAgentName(agentKey)}
                          </h4>
                          <p style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6875rem', color: 'var(--bronze)', opacity: 0.7, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                            {agentKey}
                          </p>
                        </div>
                        <div className="flex items-center gap-2.5">
                          {agentData.confidence !== undefined && (
                            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--bronze)' }}>
                              {Math.round(agentData.confidence * 100)}% confidence
                            </span>
                          )}
                          {agentData.verdict && (
                            <span className={`badge ${getVerdictBadgeClass(agentData.verdict)}`}>
                              {agentData.verdict.replace(/_/g, ' ')}
                            </span>
                          )}
                        </div>
                      </div>

                      {agentData.reasoning && (
                        <p
                          style={{
                            fontFamily: 'var(--font-sans)',
                            fontSize: '0.8125rem',
                            color: 'var(--bronze)',
                            lineHeight: 1.65,
                            paddingLeft: '0.875rem',
                            borderLeft: '2px solid rgba(214,194,154,0.5)',
                          }}
                        >
                          {agentData.reasoning}
                        </p>
                      )}

                      {agentData.findings && Object.keys(agentData.findings).length > 0 && (
                        <div
                          style={{
                            marginTop: '0.875rem',
                            background: 'rgba(248,247,242,0.8)',
                            border: '1px solid var(--border)',
                            borderRadius: 'var(--radius-sm)',
                            padding: '0.75rem 1rem',
                          }}
                        >
                          <strong style={{ fontFamily: 'var(--font-sans)', fontSize: '0.6875rem', fontWeight: 700, color: 'var(--bronze)', letterSpacing: '0.07em', textTransform: 'uppercase', display: 'block', marginBottom: '0.5rem' }}>
                            Key Findings
                          </strong>
                          <ul style={{ margin: 0, paddingLeft: '1.25rem', listStyle: 'disc' }}>
                            {Object.entries(agentData.findings).map(([k, v]) => (
                              <li
                                key={k}
                                style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--bronze)', lineHeight: 1.6, marginBottom: '0.25rem' }}
                              >
                                <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 500, color: 'var(--charcoal)', textTransform: 'capitalize' }}>
                                  {k.replace(/_/g, ' ')}:
                                </span>{' '}
                                {Array.isArray(v) ? v.join(', ') : String(v)}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  );
                })
              )}
            </div>
          </div>

          {/* Evidence Records */}
          <div className="surface animate-fade-slide-up delay-300" style={{ padding: '1.75rem 2rem' }}>
            <div className="flex justify-between items-center mb-5" style={{ borderBottom: '1px solid var(--border)', paddingBottom: '1rem' }}>
              <h2 style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '0.9375rem', color: 'var(--charcoal)' }}>
                Dataset Evidence
              </h2>

              {/* Tabs */}
              <div
                style={{
                  display: 'flex',
                  gap: '2px',
                  background: 'rgba(248,247,242,0.9)',
                  border: '1px solid var(--border)',
                  borderRadius: 'var(--radius-md)',
                  padding: '3px',
                }}
              >
                {[
                  { key: 'supporting', label: `Supporting (${supportEvidence.length})` },
                  { key: 'contradicting', label: `Contradicting (${contradictEvidence.length})` },
                ].map(tab => (
                  <button
                    key={tab.key}
                    onClick={() => setActiveTab(tab.key)}
                    id={`evidence-tab-${tab.key}`}
                    style={{
                      fontFamily: 'var(--font-sans)',
                      fontSize: '0.75rem',
                      fontWeight: 600,
                      padding: '0.4rem 0.875rem',
                      borderRadius: 'var(--radius-sm)',
                      border: 'none',
                      cursor: 'pointer',
                      transition: 'all 0.2s',
                      background: activeTab === tab.key
                        ? (tab.key === 'supporting' ? 'rgba(39,64,58,0.1)' : 'var(--error-light)')
                        : 'transparent',
                      color: activeTab === tab.key
                        ? (tab.key === 'supporting' ? 'var(--forest)' : 'var(--error)')
                        : 'var(--bronze)',
                    }}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
            </div>

            <div style={{ maxHeight: '450px', overflowY: 'auto', paddingRight: '4px', display: 'flex', flexDirection: 'column', gap: '0.875rem' }}>
              {activeTab === 'supporting' ? (
                supportEvidence.length === 0 ? (
                  <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--bronze)', fontStyle: 'italic', textAlign: 'center', padding: '2rem 0' }}>
                    No supporting feedback records found.
                  </p>
                ) : (
                  supportEvidence.map((item, idx) => (
                    <div
                      key={item.signal_id || idx}
                      style={{
                        background: 'rgba(248,247,242,0.9)',
                        border: '1px solid var(--border)',
                        borderRadius: 'var(--radius-md)',
                        padding: '1rem 1.125rem',
                        transition: 'background 0.2s',
                      }}
                      onMouseEnter={e => { e.currentTarget.style.background = 'rgba(248,247,242,1)'; }}
                      onMouseLeave={e => { e.currentTarget.style.background = 'rgba(248,247,242,0.9)'; }}
                    >
                      <div className="flex justify-between items-center mb-2">
                        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6875rem', color: 'var(--bronze)', opacity: 0.7 }}>
                          ROW {item.source_row_id}
                        </span>
                        {item.similarity_score !== undefined && (
                          <span className="badge badge-success" style={{ fontSize: '0.625rem' }}>
                            {Math.round(item.similarity_score * 100)}% relevant
                          </span>
                        )}
                      </div>
                      <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--charcoal)', lineHeight: 1.65, fontStyle: 'italic' }}>
                        "{item.text}"
                      </p>
                    </div>
                  ))
                )
              ) : (
                contradictEvidence.length === 0 ? (
                  <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--bronze)', fontStyle: 'italic', textAlign: 'center', padding: '2rem 0' }}>
                    No contradicting feedback records found.
                  </p>
                ) : (
                  contradictEvidence.map((item, idx) => (
                    <div
                      key={item.signal_id || idx}
                      style={{
                        background: 'rgba(248,247,242,0.9)',
                        border: '1px solid rgba(192,57,43,0.15)',
                        borderRadius: 'var(--radius-md)',
                        padding: '1rem 1.125rem',
                        transition: 'background 0.2s',
                      }}
                      onMouseEnter={e => { e.currentTarget.style.background = 'rgba(248,247,242,1)'; }}
                      onMouseLeave={e => { e.currentTarget.style.background = 'rgba(248,247,242,0.9)'; }}
                    >
                      <div className="flex justify-between items-center mb-2">
                        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6875rem', color: 'var(--bronze)', opacity: 0.7 }}>
                          ROW {item.source_row_id}
                        </span>
                        {item.similarity_score !== undefined && (
                          <span className="badge badge-error" style={{ fontSize: '0.625rem' }}>
                            {Math.round(item.similarity_score * 100)}% relevant
                          </span>
                        )}
                      </div>
                      <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--charcoal)', lineHeight: 1.65, fontStyle: 'italic' }}>
                        "{item.text}"
                      </p>
                    </div>
                  ))
                )
              )}
            </div>
          </div>
        </div>

        {/* RIGHT — Opportunity Copilot Chat */}
        <div className="animate-fade-slide-up delay-200">
          <div
            className="surface"
            style={{ padding: '1.5rem', height: '670px', display: 'flex', flexDirection: 'column' }}
          >
            {/* Chat header */}
            <div style={{ borderBottom: '1px solid var(--border)', paddingBottom: '1rem', marginBottom: '1rem' }}>
              <h2 style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '0.9375rem', color: 'var(--charcoal)', marginBottom: '0.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
                  <path d="M7 1C3.69 1 1 3.46 1 6.5c0 1.53.67 2.91 1.75 3.9L2 13l2.75-1.3C5.46 11.89 6.22 12 7 12c3.31 0 6-2.46 6-5.5S10.31 1 7 1z" stroke="#27403A" strokeWidth="1.3"/>
                </svg>
                Opportunity Copilot
              </h2>
              <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.75rem', color: 'var(--bronze)', lineHeight: 1.55 }}>
                Ask about feedback, workarounds, and agent reasoning inside this cluster.
              </p>
            </div>

            {/* Messages */}
            <div
              style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.875rem', paddingRight: '4px' }}
            >
              {qaHistory.map((msg, idx) => (
                <div key={idx} className={msg.role === 'user' ? 'bubble-user' : 'bubble-assistant'}>
                  <p style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{msg.text}</p>

                  {msg.evidence && msg.evidence.length > 0 && (
                    <div style={{ borderTop: '1px solid rgba(214,194,154,0.3)', marginTop: '0.75rem', paddingTop: '0.75rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                      <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.6875rem', fontWeight: 700, color: 'var(--bronze)', letterSpacing: '0.07em', textTransform: 'uppercase', margin: 0 }}>
                        Retrieved Citations
                      </p>
                      {msg.evidence.slice(0, 2).map((ev, eidx) => (
                        <div
                          key={eidx}
                          style={{
                            background: 'rgba(248,247,242,0.7)',
                            border: '1px solid var(--border)',
                            borderRadius: 'var(--radius-sm)',
                            padding: '0.5rem 0.625rem',
                            fontFamily: 'var(--font-sans)',
                            fontSize: '0.75rem',
                            color: 'var(--bronze)',
                            fontStyle: 'italic',
                            lineHeight: 1.5,
                          }}
                        >
                          "{ev.text.substring(0, 100)}…"
                          <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--bronze)', opacity: 0.5, fontStyle: 'normal', marginLeft: '4px' }}>
                            [{ev.source_row_id}]
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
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

            {/* Input form */}
            <form
              onSubmit={handleSendQA}
              style={{ marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid var(--border)', display: 'flex', gap: '0.5rem' }}
            >
              <input
                type="text"
                value={qaInput}
                onChange={(e) => setQaInput(e.target.value)}
                placeholder="Ask about this opportunity…"
                disabled={qaLoading}
                id="copilot-input"
                className="input-warm"
                style={{ flex: 1 }}
              />
              <button
                type="submit"
                disabled={qaLoading || !qaInput.trim()}
                id="copilot-send-btn"
                className="btn-primary"
                style={{ padding: '0.625rem 1rem', fontSize: '0.875rem' }}
              >
                Send
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OpportunityDetail;
