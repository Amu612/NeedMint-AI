import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../api/client';

export const Dashboard = () => {
  const { jobId } = useParams();
  const navigate = useNavigate();
  const [opportunities, setOpportunities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState('score_desc');

  useEffect(() => {
    const fetchOpportunities = async () => {
      try {
        setLoading(true);
        const data = await api.listOpportunities(jobId);
        setOpportunities(data.opportunities || []);
      } catch (err) {
        setError(err.message || 'Failed to fetch opportunities.');
      } finally {
        setLoading(false);
      }
    };

    fetchOpportunities();
  }, [jobId]);

  // Compute quick stats
  const totalOpps = opportunities.length;
  const avgScore = totalOpps
    ? Math.round(opportunities.reduce((acc, curr) => acc + (curr.score?.total || 0), 0) / totalOpps)
    : 0;
  const totalSignals = opportunities.reduce((acc, curr) => acc + (curr.signal_count || 0), 0);

  const strongestOpp = totalOpps
    ? [...opportunities].sort((a, b) => (b.score?.total || 0) - (a.score?.total || 0))[0]
    : null;

  // Filter & Sort
  const filteredOpportunities = opportunities
    .filter((opp) => {
      const query = searchQuery.toLowerCase();
      return (
        opp.title.toLowerCase().includes(query) ||
        opp.description.toLowerCase().includes(query) ||
        opp.keywords.some((kw) => kw.toLowerCase().includes(query))
      );
    })
    .sort((a, b) => {
      if (sortBy === 'score_desc') return (b.score?.total || 0) - (a.score?.total || 0);
      if (sortBy === 'score_asc') return (a.score?.total || 0) - (b.score?.total || 0);
      if (sortBy === 'signals_desc') return (b.signal_count || 0) - (a.signal_count || 0);
      if (sortBy === 'title') return a.title.localeCompare(b.title);
      return 0;
    });

  const getVerdictStyle = (verdict) => {
    switch (verdict?.toLowerCase()) {
      case 'accept':
      case 'verified':
      case 'strong_evidence':
      case 'supporting':
        return 'badge-success';
      case 'reject':
      case 'contradicted':
      case 'contradicting':
      case 'rejected':
        return 'badge-error';
      default:
        return 'badge-warning';
    }
  };

  const getTrendIcon = (trend) => {
    switch (trend?.toLowerCase()) {
      case 'rising':
      case 'growing':
      case 'up':
        return '↑';
      case 'falling':
      case 'declining':
      case 'down':
        return '↓';
      default:
        return '→';
    }
  };

  const getTrendColor = (trend) => {
    switch (trend?.toLowerCase()) {
      case 'rising':
      case 'growing':
      case 'up':
        return 'var(--success)';
      case 'falling':
      case 'declining':
      case 'down':
        return 'var(--error)';
      default:
        return 'var(--bronze)';
    }
  };

  /* ── Loading State ── */
  if (loading) {
    return (
      <div
        className="flex flex-col items-center justify-center animate-fade-in"
        style={{ minHeight: '420px', gap: '1.25rem' }}
      >
        {/* Skeleton shimmer cards */}
        <div style={{ width: '100%', maxWidth: '800px' }}>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            {[...Array(4)].map((_, i) => (
              <div
                key={i}
                className="stat-card"
                style={{ height: '100px', background: 'linear-gradient(90deg, rgba(214,194,154,0.08) 25%, rgba(214,194,154,0.15) 50%, rgba(214,194,154,0.08) 75%)', backgroundSize: '200% 100%', animation: `shimmer 1.8s ease infinite ${i * 0.15}s` }}
              />
            ))}
          </div>
          <div
            className="flex flex-col items-center gap-4"
            style={{ paddingTop: '2rem' }}
          >
            <div
              className="h-10 w-10 rounded-full border-2 animate-spin"
              style={{ borderColor: 'rgba(39,64,58,0.15)', borderTopColor: 'var(--forest)' }}
            />
            <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)' }}>
              Loading opportunity intelligence…
            </p>
          </div>
        </div>
      </div>
    );
  }

  /* ── Error State ── */
  if (error) {
    return (
      <div
        className="animate-fade-slide-up"
        style={{
          maxWidth: '480px',
          margin: '4rem auto 0',
          background: 'var(--error-light)',
          border: '1px solid rgba(192,57,43,0.2)',
          borderRadius: 'var(--radius-xl)',
          padding: '2.5rem',
          textAlign: 'center',
        }}
      >
        <svg width="40" height="40" viewBox="0 0 40 40" fill="none" style={{ margin: '0 auto 1rem' }}>
          <circle cx="20" cy="20" r="18" stroke="#C0392B" strokeWidth="2"/>
          <path d="M20 12v10M20 30v-2" stroke="#C0392B" strokeWidth="2" strokeLinecap="round"/>
        </svg>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.375rem', fontWeight: 600, color: 'var(--charcoal)', marginBottom: '0.5rem' }}>
          Error Loading Dashboard
        </h3>
        <p style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--error)', background: 'rgba(255,255,255,0.6)', border: '1px solid rgba(192,57,43,0.15)', borderRadius: 'var(--radius-sm)', padding: '0.75rem', marginBottom: '1.5rem', wordBreak: 'break-word' }}>
          {error}
        </p>
        <div className="flex justify-center gap-3">
          <button onClick={() => window.location.reload()} className="btn-primary" id="retry-dashboard-btn">
            Retry
          </button>
          <button onClick={() => navigate('/')} className="btn-secondary" id="go-home-dashboard-btn">
            Go Home
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>

      {/* ── Dashboard Header ── */}
      <div
        className="flex flex-col md:flex-row justify-between items-start md:items-end gap-5 animate-fade-slide-up"
      >
        <div>
          <div className="flex items-center gap-2 mb-2">
            <span className="badge badge-forest" style={{ fontSize: '0.625rem', letterSpacing: '0.1em' }}>
              ✦ Intelligence Report
            </span>
          </div>
          <h1
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(1.75rem, 4vw, 2.75rem)',
              fontWeight: 700,
              color: 'var(--charcoal)',
              letterSpacing: '-0.02em',
              lineHeight: 1.1,
              marginBottom: '0.5rem',
            }}
          >
            Market Demand Intelligence
          </h1>
          <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)' }}>
            Job{' '}
            <code
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.8125rem',
                color: 'var(--forest)',
                fontWeight: 600,
                background: 'rgba(39,64,58,0.08)',
                border: '1px solid rgba(39,64,58,0.18)',
                borderRadius: '6px',
                padding: '1px 8px',
              }}
            >
              {jobId}
            </code>
          </p>
        </div>

        {/* Action buttons */}
        <div className="flex flex-wrap gap-2.5">
          <Link
            to={`/job/${jobId}/report`}
            id="exec-report-link"
            className="btn-secondary"
            style={{ fontSize: '0.875rem', textDecoration: 'none' }}
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
              <rect x="2" y="1" width="10" height="12" rx="2" stroke="currentColor" strokeWidth="1.3"/>
              <path d="M4 4h6M4 7h6M4 10h4" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round"/>
            </svg>
            Executive Report
          </Link>
          <Link
            to={`/job/${jobId}/qa`}
            id="ask-dataset-link"
            className="btn-primary"
            style={{ fontSize: '0.875rem', textDecoration: 'none' }}
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
              <path d="M7 1C3.69 1 1 3.46 1 6.5c0 1.53.67 2.91 1.75 3.9L2 13l2.75-1.3C5.46 11.89 6.22 12 7 12c3.31 0 6-2.46 6-5.5S10.31 1 7 1z" stroke="currentColor" strokeWidth="1.3" fill="none"/>
            </svg>
            Ask Dataset (RAG)
          </Link>
        </div>
      </div>

      {/* ── KPI Stat Cards ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 animate-fade-slide-up delay-100">
        {/* Opportunities Found */}
        <div className="stat-card">
          <p className="text-label" style={{ marginBottom: '0.75rem' }}>Opportunities</p>
          <p
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: '2.75rem',
              fontWeight: 700,
              color: 'var(--charcoal)',
              lineHeight: 1,
              letterSpacing: '-0.02em',
            }}
          >
            {totalOpps}
          </p>
          <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.75rem', color: 'var(--bronze)', marginTop: '0.375rem' }}>
            discovered
          </p>
        </div>

        {/* Avg Demand Score */}
        <div className="stat-card">
          <p className="text-label" style={{ marginBottom: '0.75rem' }}>Avg. Score</p>
          <div className="flex items-baseline gap-1">
            <p
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: '2.75rem',
                fontWeight: 700,
                color: 'var(--forest)',
                lineHeight: 1,
                letterSpacing: '-0.02em',
              }}
            >
              {avgScore}
            </p>
            <span style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--bronze)' }}>
              / 100
            </span>
          </div>
          <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.75rem', color: 'var(--bronze)', marginTop: '0.375rem' }}>
            demand score
          </p>
        </div>

        {/* Total Pain Signals */}
        <div className="stat-card">
          <p className="text-label" style={{ marginBottom: '0.75rem' }}>Pain Signals</p>
          <p
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: '2.75rem',
              fontWeight: 700,
              color: 'var(--champagne-dark)',
              lineHeight: 1,
              letterSpacing: '-0.02em',
            }}
          >
            {totalSignals}
          </p>
          <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.75rem', color: 'var(--bronze)', marginTop: '0.375rem' }}>
            extracted
          </p>
        </div>

        {/* Top Opportunity */}
        <div className="stat-card">
          <p className="text-label" style={{ marginBottom: '0.75rem' }}>Top Opportunity</p>
          {strongestOpp ? (
            <>
              <p
                style={{
                  fontFamily: 'var(--font-sans)',
                  fontWeight: 700,
                  fontSize: '0.875rem',
                  color: 'var(--charcoal)',
                  lineHeight: 1.35,
                  display: '-webkit-box',
                  WebkitLineClamp: 2,
                  WebkitBoxOrient: 'vertical',
                  overflow: 'hidden',
                  marginBottom: '0.5rem',
                }}
                title={strongestOpp.title}
              >
                {strongestOpp.title}
              </p>
              <span className="badge badge-champagne" style={{ fontSize: '0.625rem' }}>
                Score {Math.round(strongestOpp.score?.total || 0)}
              </span>
            </>
          ) : (
            <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)' }}>None</p>
          )}
        </div>
      </div>

      {/* ── Search & Sort Toolbar ── */}
      <div
        className="flex flex-col sm:flex-row gap-3 justify-between items-stretch sm:items-center animate-fade-slide-up delay-200"
        style={{
          background: 'rgba(252,252,250,0.8)',
          border: '1px solid var(--border)',
          borderRadius: 'var(--radius-lg)',
          padding: '0.875rem 1.25rem',
          boxShadow: 'var(--shadow-sm)',
        }}
      >
        {/* Search */}
        <div style={{ position: 'relative', flex: 1, maxWidth: '440px' }}>
          <svg
            width="14" height="14" viewBox="0 0 14 14" fill="none"
            style={{ position: 'absolute', left: '0.875rem', top: '50%', transform: 'translateY(-50%)', pointerEvents: 'none' }}
          >
            <circle cx="6" cy="6" r="4.5" stroke="#8A7460" strokeWidth="1.3"/>
            <path d="M9.5 9.5l2.5 2.5" stroke="#8A7460" strokeWidth="1.3" strokeLinecap="round"/>
          </svg>
          <input
            type="text"
            placeholder="Search opportunities…"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            id="opportunity-search"
            className="input-warm"
            style={{ paddingLeft: '2.25rem' }}
          />
        </div>

        {/* Sort */}
        <div className="flex items-center gap-2.5">
          <span className="text-label">Sort</span>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            id="opportunity-sort"
            className="select-warm"
          >
            <option value="score_desc">Score: High → Low</option>
            <option value="score_asc">Score: Low → High</option>
            <option value="signals_desc">Pain Signals</option>
            <option value="title">Alphabetical</option>
          </select>
        </div>
      </div>

      {/* ── Opportunity Cards Grid ── */}
      <div className="animate-fade-slide-up delay-300">
        {filteredOpportunities.length === 0 ? (
          <div className="empty-state" style={{ background: 'rgba(252,252,250,0.7)', border: '1px solid var(--border)', borderRadius: 'var(--radius-xl)' }}>
            <div
              style={{
                width: '56px', height: '56px', borderRadius: '50%',
                background: 'rgba(214,194,154,0.15)',
                border: '1px solid rgba(214,194,154,0.3)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
              }}
            >
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <circle cx="10" cy="10" r="7" stroke="#B8C4A7" strokeWidth="1.5"/>
                <path d="M15.5 15.5L20 20" stroke="#B8C4A7" strokeWidth="1.5" strokeLinecap="round"/>
                <path d="M7 10h6M10 7v6" stroke="#B8C4A7" strokeWidth="1.5" strokeLinecap="round"/>
              </svg>
            </div>
            <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.25rem', fontWeight: 600, color: 'var(--charcoal)' }}>
              No Opportunities Match
            </h3>
            <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.875rem', color: 'var(--bronze)', maxWidth: '360px', lineHeight: 1.65 }}>
              Try adjusting your search query, or upload a dataset with more explicit pain signals.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {filteredOpportunities.map((opp, cardIdx) => {
              const scoreTotal = Math.round(opp.score?.total || 0);
              const scoreColor =
                scoreTotal >= 70 ? 'var(--forest)' :
                scoreTotal >= 45 ? 'var(--warning)' :
                'var(--bronze)';

              return (
                <div
                  key={opp.opportunity_id}
                  onClick={() => navigate(`/job/${jobId}/opportunity/${opp.opportunity_id}`)}
                  className="opp-card animate-fade-slide-up"
                  style={{ animationDelay: `${cardIdx * 60}ms` }}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => e.key === 'Enter' && navigate(`/job/${jobId}/opportunity/${opp.opportunity_id}`)}
                >
                  {/* Card top — title + score badge */}
                  <div className="flex items-start justify-between gap-4 mb-4">
                    <div style={{ flex: 1 }}>
                      <h3
                        style={{
                          fontFamily: 'var(--font-display)',
                          fontSize: '1.1875rem',
                          fontWeight: 600,
                          color: 'var(--charcoal)',
                          lineHeight: 1.3,
                          marginBottom: '0.625rem',
                          letterSpacing: '-0.01em',
                        }}
                      >
                        {opp.title}
                      </h3>

                      {/* Keywords */}
                      <div className="flex flex-wrap gap-1.5">
                        {opp.keywords.slice(0, 4).map((kw) => (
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

                    {/* Score badge */}
                    <div
                      style={{
                        flexShrink: 0,
                        width: '52px',
                        height: '52px',
                        borderRadius: '50%',
                        border: `2px solid ${scoreColor}`,
                        background: `${scoreColor}12`,
                        display: 'flex',
                        flexDirection: 'column',
                        alignItems: 'center',
                        justifyContent: 'center',
                        boxShadow: `0 0 0 4px ${scoreColor}0A`,
                      }}
                    >
                      <span
                        style={{ fontFamily: 'var(--font-sans)', fontSize: '0.9375rem', fontWeight: 800, color: scoreColor, lineHeight: 1 }}
                      >
                        {scoreTotal}
                      </span>
                      <span
                        style={{ fontFamily: 'var(--font-sans)', fontSize: '0.5rem', fontWeight: 700, color: scoreColor, opacity: 0.7, letterSpacing: '0.06em', textTransform: 'uppercase', marginTop: '1px' }}
                      >
                        score
                      </span>
                    </div>
                  </div>

                  {/* Description */}
                  <p
                    style={{
                      fontFamily: 'var(--font-sans)',
                      fontSize: '0.875rem',
                      color: 'var(--bronze)',
                      lineHeight: 1.65,
                      display: '-webkit-box',
                      WebkitLineClamp: 3,
                      WebkitBoxOrient: 'vertical',
                      overflow: 'hidden',
                      marginBottom: '1.125rem',
                    }}
                  >
                    {opp.description}
                  </p>

                  {/* Footer */}
                  <div
                    className="flex items-center justify-between"
                    style={{
                      borderTop: '1px solid var(--border)',
                      paddingTop: '0.875rem',
                    }}
                  >
                    <div className="flex items-center gap-4">
                      <span
                        style={{
                          fontFamily: 'var(--font-sans)',
                          fontSize: '0.8125rem',
                          color: 'var(--bronze)',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '0.3rem',
                        }}
                      >
                        <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
                          <circle cx="6" cy="6" r="5" stroke="#8A7460" strokeWidth="1.2"/>
                          <path d="M6 3v3.5L8.5 8" stroke="#8A7460" strokeWidth="1.2" strokeLinecap="round"/>
                        </svg>
                        <span style={{ fontWeight: 600, color: 'var(--charcoal)' }}>
                          {opp.signal_count}
                        </span>{' '}signals
                      </span>
                      <span
                        style={{
                          fontFamily: 'var(--font-sans)',
                          fontSize: '0.8125rem',
                          color: getTrendColor(opp.trend),
                          fontWeight: 600,
                        }}
                      >
                        {getTrendIcon(opp.trend)} {opp.trend}
                      </span>
                    </div>

                    {opp.verdict && (
                      <span className={`badge ${getVerdictStyle(opp.verdict)}`}>
                        {opp.verdict.replace(/_/g, ' ')}
                      </span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
