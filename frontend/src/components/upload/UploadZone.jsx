import React from 'react';

export const UploadZone = ({ onUpload, accept = '.csv', maxMb = 50 }) => {
  const [isDragActive, setIsDragActive] = React.useState(false);
  const [error, setError] = React.useState(null);
  const [selectedFile, setSelectedFile] = React.useState(null);
  const fileInputRef = React.useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setIsDragActive(true);
    } else if (e.type === 'dragleave') {
      setIsDragActive(false);
    }
  };

  const validateAndProcess = (file) => {
    setError(null);
    if (!file) return;

    // Check extension
    if (!file.name.toLowerCase().endsWith(accept)) {
      setError(`Unsupported file type. Please upload a ${accept} file.`);
      return;
    }

    // Check size
    if (file.size > maxMb * 1024 * 1024) {
      setError(`File is too large. Max size allowed is ${maxMb}MB.`);
      return;
    }

    setSelectedFile(file);
    onUpload(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndProcess(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      validateAndProcess(e.target.files[0]);
    }
  };

  const triggerFileInput = () => {
    fileInputRef.current.click();
  };

  return (
    <div className="w-full">
      <div
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        onClick={triggerFileInput}
        id="upload-zone"
        style={{
          minHeight: '240px',
          border: isDragActive
            ? '2px dashed var(--forest)'
            : '2px dashed rgba(214, 194, 154, 0.5)',
          borderRadius: 'var(--radius-xl)',
          background: isDragActive
            ? 'rgba(39, 64, 58, 0.04)'
            : 'rgba(252, 252, 250, 0.7)',
          backdropFilter: 'blur(12px)',
          boxShadow: isDragActive
            ? '0 0 0 4px rgba(39, 64, 58, 0.1), var(--shadow-md)'
            : 'var(--shadow-sm)',
          cursor: 'pointer',
          transition: 'all 0.3s var(--ease-spring)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '2.5rem',
          textAlign: 'center',
          position: 'relative',
          overflow: 'hidden',
        }}
        className="group"
        onMouseEnter={e => {
          if (!isDragActive) {
            e.currentTarget.style.borderColor = 'rgba(39, 64, 58, 0.35)';
            e.currentTarget.style.background = 'rgba(248, 247, 242, 0.9)';
            e.currentTarget.style.boxShadow = 'var(--shadow-lg)';
          }
        }}
        onMouseLeave={e => {
          if (!isDragActive) {
            e.currentTarget.style.borderColor = 'rgba(214, 194, 154, 0.5)';
            e.currentTarget.style.background = 'rgba(252, 252, 250, 0.7)';
            e.currentTarget.style.boxShadow = 'var(--shadow-sm)';
          }
        }}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept={accept}
          onChange={handleChange}
          className="hidden"
          id="file-input"
        />

        {/* Upload icon container */}
        <div
          className="mb-5 transition-transform duration-500 group-hover:scale-110"
          style={{
            width: '64px',
            height: '64px',
            borderRadius: 'var(--radius-lg)',
            background: isDragActive
              ? 'rgba(39, 64, 58, 0.12)'
              : 'linear-gradient(135deg, rgba(214,194,154,0.2) 0%, rgba(184,196,167,0.15) 100%)',
            border: '1px solid rgba(214, 194, 154, 0.35)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: 'var(--shadow-sm)',
          }}
        >
          {selectedFile ? (
            /* Checkmark icon */
            <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M5 14L11 20L23 8" stroke="#27403A" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          ) : (
            /* Upload arrow icon */
            <svg width="26" height="26" viewBox="0 0 26 26" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M13 4V18M13 4L8 9M13 4L18 9" stroke={isDragActive ? '#27403A' : '#8A7460'} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              <path d="M4 22H22" stroke={isDragActive ? '#27403A' : '#B8C4A7'} strokeWidth="2" strokeLinecap="round"/>
            </svg>
          )}
        </div>

        {selectedFile ? (
          <div className="space-y-1.5 animate-fade-in">
            <p
              className="font-semibold"
              style={{ fontFamily: 'var(--font-sans)', color: 'var(--charcoal)', fontSize: '0.9rem' }}
            >
              {selectedFile.name}
            </p>
            <p
              style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--forest)' }}
            >
              {(selectedFile.size / 1024).toFixed(1)} KB · Click to swap file
            </p>
          </div>
        ) : (
          <div className="space-y-2">
            <p
              className="font-medium"
              style={{ fontFamily: 'var(--font-sans)', color: 'var(--charcoal)', fontSize: '0.9375rem' }}
            >
              {isDragActive ? 'Drop your file here' : (
                <>
                  Drag & drop your CSV, or{' '}
                  <span style={{ color: 'var(--forest)', fontWeight: 600, textDecoration: 'underline', textDecorationStyle: 'dotted', textUnderlineOffset: '3px' }}>
                    browse files
                  </span>
                </>
              )}
            </p>
            <p
              style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--bronze)', maxWidth: '320px', lineHeight: 1.6 }}
            >
              Customer reviews, surveys, support logs, or product feedback — max {maxMb}MB
            </p>
            <div className="flex items-center justify-center gap-3 pt-2">
              {['CSV', `Max ${maxMb}MB`, 'UTF-8'].map(tag => (
                <span
                  key={tag}
                  style={{
                    fontFamily: 'var(--font-mono)',
                    fontSize: '0.6875rem',
                    color: 'var(--bronze)',
                    background: 'rgba(138, 116, 96, 0.08)',
                    border: '1px solid rgba(138, 116, 96, 0.18)',
                    borderRadius: 'var(--radius-pill)',
                    padding: '0.2rem 0.6rem',
                    letterSpacing: '0.05em',
                  }}
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {error && (
        <div
          className="mt-4 flex items-start gap-3 animate-fade-slide-up"
          style={{
            background: 'var(--error-light)',
            border: '1px solid rgba(192, 57, 43, 0.2)',
            borderRadius: 'var(--radius-md)',
            padding: '0.875rem 1rem',
          }}
        >
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" style={{ flexShrink: 0, marginTop: '1px' }}>
            <circle cx="8" cy="8" r="7" stroke="#C0392B" strokeWidth="1.5"/>
            <path d="M8 4.5V8.5M8 11.5V11" stroke="#C0392B" strokeWidth="1.5" strokeLinecap="round"/>
          </svg>
          <span style={{ fontFamily: 'var(--font-sans)', fontSize: '0.8125rem', color: 'var(--error)' }}>
            {error}
          </span>
        </div>
      )}
    </div>
  );
};

export default UploadZone;
