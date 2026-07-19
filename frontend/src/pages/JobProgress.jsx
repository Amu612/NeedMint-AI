import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import PipelineProgress from '../components/dashboard/PipelineProgress';
import api from '../api/client';

export const JobProgress = () => {
  const { jobId } = useParams();
  const navigate = useNavigate();
  const [statusData, setStatusData] = useState({
    status: 'uploaded',
    current_stage: '',
    stages_completed: [],
    progress_percent: 0.0,
    error: null,
  });
  const pollTimerRef = useRef(null);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const response = await api.getJobStatus(jobId);
        setStatusData(response);

        if (response.status === 'completed') {
          // Clean up timer
          if (pollTimerRef.current) clearInterval(pollTimerRef.current);

          // Wait 1.5 seconds for visual satisfaction of reaching 100%, then redirect
          setTimeout(() => {
            navigate(`/job/${jobId}/dashboard`);
          }, 1500);
        } else if (response.status === 'failed') {
          if (pollTimerRef.current) clearInterval(pollTimerRef.current);
        }
      } catch (err) {
        setStatusData((prev) => ({
          ...prev,
          status: 'failed',
          error: err.message || 'Failed to poll job status from server.',
        }));
        if (pollTimerRef.current) clearInterval(pollTimerRef.current);
      }
    };

    // Initial fetch
    fetchStatus();

    // Start polling
    pollTimerRef.current = setInterval(fetchStatus, 1500);

    return () => {
      if (pollTimerRef.current) clearInterval(pollTimerRef.current);
    };
  }, [jobId, navigate]);

  return (
    <div style={{ maxWidth: '680px', margin: '0 auto' }}>

      {/* ── Header ── */}
      <div className="text-center animate-fade-slide-up" style={{ marginBottom: '2.5rem' }}>

        {/* Animated icon */}
        <div className="flex justify-center mb-5">
          <div
            style={{
              width: '64px',
              height: '64px',
              borderRadius: '50%',
              background: 'rgba(39, 64, 58, 0.07)',
              border: '1.5px solid rgba(39, 64, 58, 0.2)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              animation: 'pulseForest 3s ease-in-out infinite',
            }}
          >
            <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
              <path
                d="M14 3C14 3 10 3 7 7C4 11 4 16 4 16C4 16 8 15 11 12C14 9 17 4 17 4"
                fill="#27403A" fillOpacity="0.6"
              />
              <path
                d="M14 3C14 3 18 3 21 7C24 11 24 16 24 16C24 16 20 15 17 12C14 9 11 4 11 4"
                fill="#B8C4A7" fillOpacity="0.5"
              />
              <path d="M14 16V24" stroke="#27403A" strokeWidth="1.8" strokeLinecap="round"/>
            </svg>
          </div>
        </div>

        <h1
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: 'clamp(1.75rem, 4vw, 2.5rem)',
            fontWeight: 700,
            color: 'var(--charcoal)',
            letterSpacing: '-0.02em',
            lineHeight: 1.15,
            marginBottom: '0.75rem',
          }}
        >
          Executing Demand Discovery
        </h1>
        <p
          style={{
            fontFamily: 'var(--font-sans)',
            fontSize: '0.875rem',
            color: 'var(--bronze)',
            lineHeight: 1.6,
          }}
        >
          Job ID:{' '}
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

        {/* Status indicator line */}
        <div
          className="flex items-center justify-center gap-2 mt-4"
          style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem' }}
        >
          <span
            className="relative flex h-2 w-2"
            style={{ flexShrink: 0 }}
          >
            <span
              className="absolute inline-flex h-full w-full rounded-full animate-ping"
              style={{
                background: statusData.status === 'failed' ? 'var(--error)' : 'var(--sage)',
                opacity: 0.6,
              }}
            />
            <span
              className="relative inline-flex h-2 w-2 rounded-full"
              style={{ background: statusData.status === 'failed' ? 'var(--error)' : 'var(--forest)' }}
            />
          </span>
          <span style={{ color: statusData.status === 'failed' ? 'var(--error)' : 'var(--forest)', fontWeight: 500 }}>
            {statusData.status === 'failed' ? 'Pipeline failed' : statusData.status === 'completed' ? 'Analysis complete — redirecting…' : 'Analysis running…'}
          </span>
        </div>
      </div>

      {/* ── Pipeline Progress Timeline ── */}
      <div className="animate-fade-slide-up delay-200">
        <PipelineProgress
          stagesCompleted={statusData.stages_completed}
          currentStage={statusData.current_stage}
          error={statusData.error}
        />
      </div>

      {/* ── Failed CTA ── */}
      {statusData.status === 'failed' && (
        <div className="flex justify-center pt-6 animate-fade-slide-up delay-300">
          <button
            onClick={() => navigate('/')}
            className="btn-secondary"
            id="back-to-upload-btn"
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
              <path d="M9 2L4 7l5 5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            Back to Upload
          </button>
        </div>
      )}
    </div>
  );
};

export default JobProgress;
