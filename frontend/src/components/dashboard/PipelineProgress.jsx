import React from 'react';

export const PipelineProgress = ({ stagesCompleted, currentStage, error }) => {
  const allStages = [
    { key: 'preprocessing',       label: 'Data Cleaning & Preprocessing',         desc: 'Removing nulls, duplicates, and normalising whitespaces' },
    { key: 'signal_extraction',   label: 'Structured Signal Extraction',           desc: 'Mining explicit complaints, workarounds, and urgency scores via parallel LLMs' },
    { key: 'embedding',           label: 'Vector Embedding Generation',            desc: 'Converting text blocks to semantic high-dimensional vectors' },
    { key: 'clustering',          label: 'Demand Clustering (K-Means/DBSCAN)',     desc: 'Grouping similar problem statements automatically' },
    { key: 'anomaly_detection',   label: 'Emergent Anomaly Scanning',              desc: 'Detecting novel or outlier complaints via Isolation Forest' },
    { key: 'trend_analysis',      label: 'Temporal Trend Modeling',                desc: 'Evaluating trend slope if timestamps exist' },
    { key: 'scoring',             label: 'Opportunity Candidate Scoring',          desc: 'Calculating score components from 0 to 100' },
    { key: 'evidence_collection', label: 'Evidence Separation',                    desc: 'Sorting supporting and contradicting feedback records' },
    { key: 'rag_indexing',        label: 'RAG Vector Index Indexing',              desc: 'Indexing cleaned text for QA retrieval' },
    { key: 'agent_evaluation',    label: 'Multi-Agent Validation',                 desc: 'Orchestrating specialized agents and Judge reviews in parallel' },
    { key: 'report_generation',   label: 'Final Report Compilation',               desc: 'Creating comprehensive business analysis overview' },
  ];

  const getStageStatus = (stageKey, index) => {
    if (error && currentStage === stageKey) return 'failed';
    if (stagesCompleted.includes(stageKey)) return 'completed';
    if (currentStage === stageKey) return 'active';

    // Fallback lookahead check if stagesCompleted is out of sync
    const activeIndex = allStages.findIndex((s) => s.key === currentStage);
    if (activeIndex > index) return 'completed';

    return 'pending';
  };

  const progressPct = (stagesCompleted.length / allStages.length) * 100;

  return (
    <div className="space-y-6">
      <div
        className="surface"
        style={{ padding: '1.75rem 2rem' }}
      >
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <h3
            style={{
              fontFamily: 'var(--font-sans)',
              fontWeight: 700,
              fontSize: '0.9375rem',
              color: 'var(--charcoal)',
            }}
          >
            Discovery Pipeline
          </h3>
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.6875rem',
              fontWeight: 600,
              color: error ? 'var(--error)' : 'var(--forest)',
              background: error ? 'var(--error-light)' : 'rgba(39,64,58,0.07)',
              border: `1px solid ${error ? 'rgba(192,57,43,0.2)' : 'rgba(39,64,58,0.18)'}`,
              borderRadius: 'var(--radius-pill)',
              padding: '0.25rem 0.75rem',
              letterSpacing: '0.05em',
              textTransform: 'uppercase',
            }}
          >
            {stagesCompleted.length} / {allStages.length} stages
          </span>
        </div>

        {/* Progress bar */}
        <div className="progress-track mb-8">
          <div
            className={`progress-fill ${error ? 'progress-fill-error' : ''}`}
            style={{ width: `${progressPct}%` }}
          />
        </div>

        {/* Vertical Timeline */}
        <div
          className="relative pl-10"
          style={{
            borderLeft: '1.5px solid rgba(214, 194, 154, 0.35)',
            marginLeft: '10px',
            paddingBottom: '4px',
          }}
        >
          {allStages.map((stage, idx) => {
            const status = getStageStatus(stage.key, idx);

            const nodeStyle = {
              completed: {
                background: 'rgba(39, 64, 58, 0.1)',
                border: '2px solid rgba(39, 64, 58, 0.5)',
                color: 'var(--forest)',
              },
              active: {
                background: 'rgba(214, 194, 154, 0.2)',
                border: '2px solid var(--champagne-dark)',
                color: 'var(--charcoal)',
              },
              failed: {
                background: 'var(--error-light)',
                border: '2px solid rgba(192,57,43,0.5)',
                color: 'var(--error)',
              },
              pending: {
                background: 'rgba(252, 252, 250, 0.9)',
                border: '1.5px solid rgba(214, 194, 154, 0.3)',
                color: 'var(--bronze-light)',
              },
            }[status];

            const labelColor = {
              completed: 'var(--charcoal)',
              active: 'var(--charcoal)',
              failed: 'var(--error)',
              pending: 'var(--bronze)',
            }[status];

            const descColor = {
              completed: 'var(--bronze)',
              active: 'var(--bronze)',
              failed: 'rgba(192,57,43,0.7)',
              pending: 'rgba(138,116,96,0.5)',
            }[status];

            return (
              <div
                key={stage.key}
                className="relative"
                style={{
                  marginBottom: idx < allStages.length - 1 ? '1.5rem' : 0,
                  opacity: status === 'pending' ? 0.55 : 1,
                  transition: 'opacity 0.4s ease',
                }}
              >
                {/* Node circle */}
                <div
                  style={{
                    position: 'absolute',
                    left: '-10px',
                    top: '3px',
                    transform: 'translateX(-50%)',
                    width: '28px',
                    height: '28px',
                    borderRadius: '50%',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                    fontFamily: 'var(--font-mono)',
                    fontSize: '0.6875rem',
                    fontWeight: 600,
                    zIndex: 1,
                    ...nodeStyle,
                    ...(status === 'active' ? { animation: 'pulseWarm 2.5s ease-in-out infinite' } : {}),
                  }}
                >
                  {status === 'completed' ? (
                    <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
                      <path d="M2 6l3 3 5-5" stroke="var(--forest)" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  ) : status === 'failed' ? (
                    <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
                      <path d="M3 3l6 6M9 3l-6 6" stroke="var(--error)" strokeWidth="1.8" strokeLinecap="round"/>
                    </svg>
                  ) : status === 'active' ? (
                    <div
                      className="h-2.5 w-2.5 rounded-full animate-spin-slow"
                      style={{ border: '2px solid var(--champagne-dark)', borderTopColor: 'transparent' }}
                    />
                  ) : (
                    <span style={{ color: 'var(--bronze-light)', fontSize: '0.625rem' }}>{idx + 1}</span>
                  )}
                </div>

                {/* Content */}
                <div>
                  <h4
                    style={{
                      fontFamily: 'var(--font-sans)',
                      fontSize: '0.875rem',
                      fontWeight: status === 'active' ? 700 : status === 'completed' ? 600 : 500,
                      color: labelColor,
                      lineHeight: 1.4,
                      transition: 'color 0.3s ease',
                    }}
                  >
                    {stage.label}
                  </h4>
                  <p
                    style={{
                      fontFamily: 'var(--font-sans)',
                      fontSize: '0.75rem',
                      color: descColor,
                      lineHeight: 1.55,
                      marginTop: '2px',
                      transition: 'color 0.3s ease',
                    }}
                  >
                    {stage.desc}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Error panel */}
      {error && (
        <div
          className="animate-fade-slide-up"
          style={{
            background: 'var(--error-light)',
            border: '1px solid rgba(192, 57, 43, 0.25)',
            borderRadius: 'var(--radius-lg)',
            padding: '1.25rem 1.5rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.75rem',
          }}
        >
          <div className="flex items-center gap-2.5">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none" style={{ flexShrink: 0 }}>
              <circle cx="9" cy="9" r="8" stroke="#C0392B" strokeWidth="1.5"/>
              <path d="M9 5v5M9 13.5V13" stroke="#C0392B" strokeWidth="1.5" strokeLinecap="round"/>
            </svg>
            <span style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '0.9rem', color: 'var(--charcoal)' }}>
              Pipeline Execution Failed
            </span>
          </div>
          <pre
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.75rem',
              color: 'var(--error)',
              background: 'rgba(255,255,255,0.6)',
              border: '1px solid rgba(192,57,43,0.15)',
              borderRadius: 'var(--radius-sm)',
              padding: '0.75rem 1rem',
              whiteSpace: 'pre-wrap',
              lineHeight: 1.6,
              margin: 0,
            }}
          >
            {error}
          </pre>
        </div>
      )}
    </div>
  );
};

export default PipelineProgress;
