import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../api/client';

export const Report = () => {
  const { jobId } = useParams();
  const navigate = useNavigate();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        setLoading(true);
        const data = await api.getReport(jobId);
        setReport(data);
      } catch (err) {
        setError(err.message || 'Failed to fetch executive report.');
      } finally {
        setLoading(false);
      }
    };

    fetchReport();
  }, [jobId]);

  /* ── Loading ── */
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center animate-fade-in" style={{ minHeight: '420px', gap: '1rem' }}>
        <div className="h-10 w-10 rounded-full border-2 animate-spin" style={{ borderColor: 'rgba(39,64,58,0.15)', borderTopColor: 'var(--forest)' }} />
        <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)' }}>
          Compiling executive report…
        </p>
      </div>
    );
  }

  /* ── Error ── */
  if (error || !report) {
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
          Error Loading Report
        </h3>
        <p style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--error)', background: 'rgba(255,255,255,0.6)', border: '1px solid rgba(192,57,43,0.15)', borderRadius: 'var(--radius-sm)', padding: '0.75rem', marginBottom: '1.5rem' }}>
          {error || 'Report not found.'}
        </p>
        <button onClick={() => navigate(`/job/${jobId}/dashboard`)} className="btn-primary" id="back-to-dashboard-report-err-btn">
          Back to Dashboard
        </button>
      </div>
    );
  }

  const getVerdictColor = (verdict) => {
    switch (verdict?.toLowerCase()) {
      case 'accept':
      case 'verified':
      case 'strong_evidence':
        return 'var(--success)';
      case 'reject':
      case 'rejected':
        return 'var(--error)';
      default:
        return 'var(--warning)';
    }
  };

  return (
    <div style={{ maxWidth: '860px', margin: '0 auto' }} className="print:bg-white print:text-black">

      {/* ── Navigation & Print Controls ── */}
      <div
        className="flex items-center justify-between pb-4 mb-6 print:hidden animate-fade-in"
        style={{ borderBottom: '1px solid var(--border)' }}
      >
        <Link
          to={`/job/${jobId}/dashboard`}
          id="back-to-dashboard-report-link"
          className="btn-ghost"
          style={{ textDecoration: 'none', fontSize: '0.875rem' }}
        >
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <path d="M9 2L4 7l5 5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
          Dashboard
        </Link>
        <button
          onClick={() => window.print()}
          className="btn-secondary"
          id="print-report-btn"
          style={{ fontSize: '0.875rem' }}
        >
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <rect x="2" y="4" width="10" height="8" rx="1.5" stroke="currentColor" strokeWidth="1.3"/>
            <path d="M4 4V2h6v2M4 10v2h6v-2" stroke="currentColor" strokeWidth="1.3"/>
          </svg>
          Print Report
        </button>
      </div>

      {/* ── Main Report Document ── */}
      <div
        className="animate-fade-slide-up"
        style={{
          background: 'var(--surface-raised)',
          border: '1px solid var(--border)',
          borderRadius: 'var(--radius-xl)',
          boxShadow: 'var(--shadow-xl)',
          overflow: 'hidden',
        }}
      >
        {/* ── Report Header Block ── */}
        <div
          style={{
            background: 'linear-gradient(160deg, rgba(39,64,58,0.06) 0%, rgba(214,194,154,0.08) 50%, rgba(248,247,242,0) 100%)',
            borderBottom: '1px solid var(--border)',
            padding: '3.5rem 3rem 3rem',
            textAlign: 'center',
          }}
        >
          {/* NeedMint leaf mark */}
          <div
            className="print:hidden"
            style={{
              width: '52px',
              height: '52px',
              borderRadius: '50%',
              background: 'rgba(39,64,58,0.08)',
              border: '1.5px solid rgba(39,64,58,0.2)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1.5rem',
            }}
          >
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path d="M12 3C12 3 8 3 5.5 6.5C3 10 3 15 3 15C3 15 7 14 10 11C13 8 16 3.5 16 3.5" fill="#27403A" fillOpacity="0.7"/>
              <path d="M12 3C12 3 16 3 18.5 6.5C21 10 21 15 21 15C21 15 17 14 14 11C11 8 8 3.5 8 3.5" fill="#B8C4A7" fillOpacity="0.6"/>
              <path d="M12 15V21" stroke="#27403A" strokeWidth="1.8" strokeLinecap="round"/>
            </svg>
          </div>

          <h1
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(1.75rem, 5vw, 2.75rem)',
              fontWeight: 700,
              color: 'var(--charcoal)',
              letterSpacing: '-0.025em',
              lineHeight: 1.1,
              marginBottom: '0.75rem',
            }}
          >
            NeedMint Demand Intelligence
          </h1>

          <span
            className="badge badge-forest"
            style={{ fontSize: '0.6875rem', letterSpacing: '0.1em', margin: '0 auto' }}
          >
            Executive Summary
          </span>

          <div
            style={{
              marginTop: '1.25rem',
              fontFamily: 'var(--font-mono)',
              fontSize: '0.75rem',
              color: 'var(--bronze)',
              opacity: 0.7,
              lineHeight: 1.7,
            }}
          >
            <p>Job ID: {jobId}</p>
            <p>Generated: {new Date(report.created_at).toLocaleString()}</p>
          </div>
        </div>

        <div style={{ padding: '3rem', display: 'flex', flexDirection: 'column', gap: '2.5rem' }}>

          {/* ── Stats Block ── */}
          <div>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-2">
              {[
                { label: 'Total Rows',    val: report.total_rows },
                { label: 'Cleaned Rows', val: report.cleaned_rows },
                { label: 'Pain Signals', val: report.signals_extracted },
                { label: 'Clusters',     val: report.clusters_found },
                { label: 'Opportunities',val: report.opportunities_found },
              ].map((stat) => (
                <div
                  key={stat.label}
                  style={{
                    background: 'rgba(248,247,242,0.9)',
                    border: '1px solid var(--border)',
                    borderRadius: 'var(--radius-md)',
                    padding: '1rem',
                    textAlign: 'center',
                  }}
                >
                  <span className="text-label" style={{ display: 'block', marginBottom: '0.5rem' }}>{stat.label}</span>
                  <span
                    style={{
                      fontFamily: 'var(--font-display)',
                      fontSize: '1.875rem',
                      fontWeight: 700,
                      color: 'var(--charcoal)',
                      letterSpacing: '-0.02em',
                      lineHeight: 1,
                      display: 'block',
                    }}
                  >
                    {stat.val}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <hr className="divider" />

          {/* ── Executive Overview ── */}
          <div>
            <div className="flex items-center gap-3 mb-4">
              <span
                style={{
                  fontFamily: 'var(--font-display)',
                  fontWeight: 600,
                  fontSize: '0.875rem',
                  color: 'var(--champagne-dark)',
                  letterSpacing: '-0.01em',
                }}
              >
                01
              </span>
              <h2
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: '1.5rem',
                  fontWeight: 700,
                  color: 'var(--charcoal)',
                  letterSpacing: '-0.015em',
                }}
              >
                Executive Overview
              </h2>
            </div>
            <p
              style={{
                fontFamily: 'var(--font-sans)',
                fontSize: '0.9375rem',
                color: 'var(--bronze)',
                lineHeight: 1.75,
                whiteSpace: 'pre-wrap',
              }}
            >
              {report.summary}
            </p>
          </div>

          <hr className="divider" />

          {/* ── Top Opportunities ── */}
          <div>
            <div className="flex items-center gap-3 mb-5">
              <span style={{ fontFamily: 'var(--font-display)', fontWeight: 600, fontSize: '0.875rem', color: 'var(--champagne-dark)', letterSpacing: '-0.01em' }}>
                02
              </span>
              <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', fontWeight: 700, color: 'var(--charcoal)', letterSpacing: '-0.015em' }}>
                Discovered Opportunity Rankings
              </h2>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {report.top_opportunities?.length === 0 ? (
                <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)', fontStyle: 'italic' }}>
                  No validated opportunities were generated for this dataset.
                </p>
              ) : (
                report.top_opportunities?.map((opp, idx) => (
                  <div
                    key={opp.opportunity_id}
                    style={{
                      background: 'rgba(248,247,242,0.9)',
                      border: '1px solid var(--border)',
                      borderRadius: 'var(--radius-lg)',
                      padding: '1.5rem 1.75rem',
                      transition: 'background 0.2s',
                    }}
                    onMouseEnter={e => { e.currentTarget.style.background = 'rgba(252,252,250,1)'; }}
                    onMouseLeave={e => { e.currentTarget.style.background = 'rgba(248,247,242,0.9)'; }}
                  >
                    <div className="flex justify-between items-start flex-col sm:flex-row gap-4 mb-3">
                      <div style={{ flex: 1 }}>
                        {/* Rank + Title */}
                        <div className="flex items-start gap-2.5">
                          <span
                            style={{
                              fontFamily: 'var(--font-display)',
                              fontSize: '1.125rem',
                              fontWeight: 700,
                              color: 'var(--champagne-dark)',
                              flexShrink: 0,
                              lineHeight: 1.3,
                            }}
                          >
                            #{idx + 1}
                          </span>
                          <h3
                            style={{
                              fontFamily: 'var(--font-display)',
                              fontSize: '1.25rem',
                              fontWeight: 700,
                              color: 'var(--charcoal)',
                              lineHeight: 1.3,
                              letterSpacing: '-0.01em',
                            }}
                          >
                            {opp.title}
                          </h3>
                        </div>

                        {/* Keywords */}
                        <div className="flex flex-wrap gap-1.5 mt-2">
                          {opp.keywords.map((kw) => (
                            <span
                              key={kw}
                              style={{
                                fontFamily: 'var(--font-mono)',
                                fontSize: '0.6875rem',
                                color: 'var(--bronze)',
                                background: 'rgba(138,116,96,0.07)',
                                border: '1px solid rgba(138,116,96,0.18)',
                                borderRadius: 'var(--radius-sm)',
                                padding: '0.15rem 0.5rem',
                              }}
                            >
                              #{kw}
                            </span>
                          ))}
                        </div>
                      </div>

                      {/* Score chip */}
                      <div
                        style={{
                          flexShrink: 0,
                          background: 'rgba(248,247,242,0.8)',
                          border: '1px solid var(--border)',
                          borderRadius: 'var(--radius-md)',
                          padding: '0.75rem 1rem',
                          textAlign: 'center',
                          minWidth: '90px',
                          alignSelf: 'flex-start',
                        }}
                      >
                        <span className="text-label" style={{ display: 'block', marginBottom: '0.25rem' }}>Score</span>
                        <span
                          style={{
                            fontFamily: 'var(--font-display)',
                            fontSize: '1.625rem',
                            fontWeight: 700,
                            color: 'var(--forest)',
                            letterSpacing: '-0.02em',
                            lineHeight: 1,
                            display: 'block',
                          }}
                        >
                          {Math.round(opp.score?.total || 0)}
                        </span>
                        <span style={{ fontFamily: 'var(--font-sans)', fontSize: '0.6875rem', color: 'var(--bronze)' }}>/ 100</span>
                      </div>
                    </div>

                    <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.9rem', color: 'var(--bronze)', lineHeight: 1.7, marginBottom: '1rem' }}>
                      {opp.description}
                    </p>

                    <div
                      className="flex items-center gap-5"
                      style={{ borderTop: '1px solid var(--border)', paddingTop: '0.875rem', fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--bronze)' }}
                    >
                      <span>
                        <span style={{ color: 'var(--charcoal)', fontWeight: 600 }}>{opp.signal_count}</span> feedback signals
                      </span>
                      <span>
                        Verdict:{' '}
                        <span style={{ fontWeight: 700, color: getVerdictColor(opp.verdict), textTransform: 'uppercase', fontSize: '0.75rem', letterSpacing: '0.06em' }}>
                          {opp.verdict?.replace(/_/g, ' ')}
                        </span>
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* ── Limitations ── */}
          {report.limitations?.length > 0 && (
            <>
              <hr className="divider" />
              <div>
                <div className="flex items-center gap-3 mb-4">
                  <span style={{ fontFamily: 'var(--font-display)', fontWeight: 600, fontSize: '0.875rem', color: 'var(--champagne-dark)', letterSpacing: '-0.01em' }}>
                    03
                  </span>
                  <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', fontWeight: 700, color: 'var(--charcoal)', letterSpacing: '-0.015em' }}>
                    Scope & Data Constraints
                  </h2>
                </div>
                <ul
                  style={{
                    margin: 0,
                    paddingLeft: '1.25rem',
                    listStyle: 'disc',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.625rem',
                  }}
                >
                  {report.limitations.map((lim, idx) => (
                    <li
                      key={idx}
                      style={{
                        fontFamily: 'var(--font-sans)',
                        fontSize: '0.9rem',
                        color: 'var(--bronze)',
                        lineHeight: 1.65,
                      }}
                    >
                      {lim}
                    </li>
                  ))}
                </ul>
              </div>
            </>
          )}

        </div>
      </div>
    </div>
  );
};

export default Report;
