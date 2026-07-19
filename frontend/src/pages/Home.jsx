import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import UploadZone from '../components/upload/UploadZone';
import SchemaPreview from '../components/upload/SchemaPreview';
import api from '../api/client';

export const Home = () => {
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);
  const [jobData, setJobData] = useState(null); // stores { job_id, schema_detection }
  const [columnMapping, setColumnMapping] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const navigate = useNavigate();

  const handleUpload = async (file) => {
    setIsUploading(true);
    setUploadError(null);
    setJobData(null);

    try {
      const response = await api.uploadCSV(file);
      setJobData(response);
      setColumnMapping(response.schema_detection.detected_mapping);
    } catch (err) {
      setUploadError(err.message || 'Failed to upload CSV file. Please check if the file is valid.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleMappingChange = (newMapping) => {
    setColumnMapping(newMapping);
  };

  const handleRunAnalysis = async () => {
    if (!jobData || !columnMapping) return;

    if (!columnMapping.text_column) {
      setUploadError('You must map a column to "Feedback text" to start the analysis.');
      return;
    }

    setIsSubmitting(true);
    setUploadError(null);

    try {
      await api.startAnalysis(jobData.job_id, columnMapping);
      navigate(`/job/${jobData.job_id}`);
    } catch (err) {
      setUploadError(err.message || 'Failed to start analysis pipeline.');
      setIsSubmitting(false);
    }
  };

  return (
    <div style={{ maxWidth: '900px', margin: '0 auto' }}>

      {/* ── Hero Section ── */}
      <div
        className="text-center animate-fade-slide-up"
        style={{ paddingBottom: '4rem', paddingTop: '1rem' }}
      >
        {/* Eyebrow badge */}
        <div className="flex justify-center mb-6">
          <span
            className="badge badge-forest"
            style={{ fontSize: '0.6875rem', letterSpacing: '0.1em' }}
          >
            ✦ Evidence-Backed Market Intelligence
          </span>
        </div>

        {/* Display heading */}
        <h1
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: 'clamp(2.75rem, 6vw, 5rem)',
            fontWeight: 700,
            lineHeight: 1.05,
            letterSpacing: '-0.025em',
            color: 'var(--charcoal)',
            marginBottom: '1.25rem',
          }}
        >
          Discover{' '}
          <span
            style={{
              fontStyle: 'italic',
              background: 'linear-gradient(135deg, var(--forest) 0%, var(--sage-dark) 50%, var(--champagne-dark) 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text',
            }}
          >
            Hidden
          </span>
          <br />
          Market Demands
        </h1>

        <p
          style={{
            fontFamily: 'var(--font-sans)',
            fontSize: 'clamp(1rem, 2vw, 1.125rem)',
            color: 'var(--bronze)',
            maxWidth: '560px',
            margin: '0 auto',
            lineHeight: 1.7,
            fontWeight: 400,
          }}
        >
          Upload unstructured customer feedback, app reviews, or support transcripts.
          Our multi-agent pipeline extracts pain signals, clusters opportunities,
          and validates them with evidence.
        </p>

        {/* Feature pills */}
        <div className="flex flex-wrap justify-center gap-2.5 mt-8">
          {[
            { icon: '◎', label: 'Semantic Clustering' },
            { icon: '⬡', label: 'Multi-Agent Validation' },
            { icon: '◈', label: 'RAG Evidence Search' },
            { icon: '◉', label: 'Demand Scoring' },
          ].map(({ icon, label }) => (
            <span
              key={label}
              style={{
                fontFamily: 'var(--font-sans)',
                fontSize: '0.75rem',
                color: 'var(--bronze)',
                background: 'rgba(252, 252, 250, 0.85)',
                border: '1px solid rgba(214, 194, 154, 0.4)',
                borderRadius: 'var(--radius-pill)',
                padding: '0.35rem 0.875rem',
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.375rem',
                boxShadow: 'var(--shadow-sm)',
                fontWeight: 500,
              }}
            >
              <span style={{ fontSize: '0.875rem', lineHeight: 1 }}>{icon}</span>
              {label}
            </span>
          ))}
        </div>
      </div>

      {/* ── Upload Zone Panel ── */}
      <div
        className="surface animate-fade-slide-up delay-200"
        style={{ padding: '2rem 2.25rem', marginBottom: '1.75rem' }}
      >
        {/* Panel header */}
        <div className="flex items-center gap-3 mb-6">
          <div
            style={{
              width: '36px',
              height: '36px',
              borderRadius: 'var(--radius-md)',
              background: 'linear-gradient(135deg, rgba(39,64,58,0.1) 0%, rgba(184,196,167,0.15) 100%)',
              border: '1px solid rgba(39,64,58,0.15)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
            }}
          >
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M8 2V11M8 2L5 5M8 2L11 5" stroke="#27403A" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
              <path d="M2 13H14" stroke="#B8C4A7" strokeWidth="1.5" strokeLinecap="round"/>
            </svg>
          </div>
          <div>
            <h2
              style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '1rem', color: 'var(--charcoal)', lineHeight: 1.3 }}
            >
              Upload Dataset
            </h2>
            <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.75rem', color: 'var(--bronze)', marginTop: '1px' }}>
              CSV format · max 50MB
            </p>
          </div>
        </div>

        <UploadZone onUpload={handleUpload} accept=".csv" maxMb={50} />

        {/* Uploading indicator */}
        {isUploading && (
          <div
            className="flex flex-col items-center justify-center gap-3 py-6 animate-fade-in"
          >
            <div
              className="h-9 w-9 rounded-full border-2 animate-spin"
              style={{ borderColor: 'rgba(39,64,58,0.2)', borderTopColor: 'var(--forest)' }}
            />
            <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--forest)', fontWeight: 500 }}>
              Uploading file and detecting schema…
            </p>
          </div>
        )}

        {/* Upload error */}
        {uploadError && (
          <div
            className="flex items-start gap-3 mt-4 animate-fade-slide-up"
            style={{
              background: 'var(--error-light)',
              border: '1px solid rgba(192, 57, 43, 0.2)',
              borderRadius: 'var(--radius-md)',
              padding: '1rem 1.125rem',
            }}
          >
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" style={{ flexShrink: 0, marginTop: '2px' }}>
              <circle cx="8" cy="8" r="7" stroke="#C0392B" strokeWidth="1.5"/>
              <path d="M8 4.5V8.5M8 11V10.5" stroke="#C0392B" strokeWidth="1.5" strokeLinecap="round"/>
            </svg>
            <div>
              <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', fontWeight: 600, color: 'var(--charcoal)', marginBottom: '2px' }}>
                Upload Error
              </p>
              <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--error)', lineHeight: 1.5 }}>
                {uploadError}
              </p>
            </div>
          </div>
        )}
      </div>

      {/* ── Schema Preview & Mapping ── */}
      {jobData && columnMapping && (
        <div
          className="surface animate-fade-slide-up"
          style={{ padding: '2rem 2.25rem' }}
        >
          {/* Panel header */}
          <div
            className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-5 mb-6"
            style={{ borderBottom: '1px solid var(--border)' }}
          >
            <div>
              <h2
                style={{ fontFamily: 'var(--font-sans)', fontWeight: 700, fontSize: '1rem', color: 'var(--charcoal)' }}
              >
                Dataset Mapping Configuration
              </h2>
              <p style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--bronze)', marginTop: '4px' }}>
                Detected{' '}
                <span style={{ color: 'var(--forest)', fontWeight: 600 }}>
                  {jobData.schema_detection.row_count}
                </span>{' '}
                rows in{' '}
                <code
                  style={{
                    fontFamily: 'var(--font-mono)',
                    fontSize: '0.75rem',
                    background: 'rgba(214,194,154,0.2)',
                    border: '1px solid rgba(214,194,154,0.35)',
                    borderRadius: '4px',
                    padding: '1px 6px',
                    color: 'var(--charcoal)',
                  }}
                >
                  {jobData.filename}
                </code>
              </p>
            </div>
          </div>

          <SchemaPreview
            schema={jobData.schema_detection}
            mapping={columnMapping}
            onMappingChange={handleMappingChange}
          />

          {/* Action footer */}
          <div
            className="flex justify-end pt-5 mt-6"
            style={{ borderTop: '1px solid var(--border)' }}
          >
            <button
              onClick={handleRunAnalysis}
              disabled={isSubmitting || !columnMapping.text_column}
              className="btn-primary"
              id="run-analysis-btn"
              style={{ padding: '0.75rem 2rem', fontSize: '0.9375rem' }}
            >
              {isSubmitting ? (
                <>
                  <div
                    className="h-4 w-4 rounded-full border-2 animate-spin"
                    style={{ borderColor: 'rgba(255,255,255,0.25)', borderTopColor: '#fff' }}
                  />
                  <span>Scheduling pipeline…</span>
                </>
              ) : (
                <>
                  <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                    <path d="M3 8l4 4 7-7" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  </svg>
                  <span>Start Discovery Pipeline</span>
                </>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default Home;
