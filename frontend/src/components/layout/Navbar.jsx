import React from 'react';
import { Link, useLocation } from 'react-router-dom';

export const Navbar = () => {
  const location = useLocation();

  const isActive = (path) =>
    location.pathname === path;

  return (
    <nav
      className="fixed top-0 left-0 right-0 z-50"
      style={{
        background: 'rgba(252, 252, 250, 0.82)',
        backdropFilter: 'blur(24px) saturate(1.6)',
        WebkitBackdropFilter: 'blur(24px) saturate(1.6)',
        borderBottom: '1px solid rgba(214, 194, 154, 0.3)',
        boxShadow: '0 1px 20px rgba(46, 49, 56, 0.06)',
      }}
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">

          {/* ── Logo ── */}
          <Link to="/" className="group flex items-center gap-3" aria-label="NeedMint AI Home">
            {/* Leaf mark */}
            <div
              className="flex h-8 w-8 items-center justify-center rounded-lg transition-transform duration-300 group-hover:rotate-12 group-hover:scale-110"
              style={{ background: 'var(--forest)', boxShadow: '0 2px 8px rgba(39,64,58,0.25)' }}
            >
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M13 2C13 2 10.5 2 8 4.5C5.5 7 4 10 4 10C4 10 6 9.5 8 8C10 6.5 13 4 13 2Z" fill="#EDE3CC"/>
                <path d="M4 10C4 10 4.5 12 6 13.5" stroke="#EDE3CC" strokeWidth="1.5" strokeLinecap="round"/>
              </svg>
            </div>
            <span
              className="font-sans font-semibold tracking-tight"
              style={{ color: 'var(--charcoal)', fontSize: '1.05rem', letterSpacing: '-0.01em' }}
            >
              NeedMint
              <span
                style={{
                  background: 'linear-gradient(135deg, var(--forest) 0%, var(--sage-dark) 100%)',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                  backgroundClip: 'text',
                  fontWeight: 700,
                  marginLeft: '0.25rem',
                }}
              >
                AI
              </span>
            </span>
          </Link>

          {/* ── Nav Links ── */}
          <div className="hidden md:flex items-center gap-1">
            {[
              { to: '/', label: 'Home' },
              { to: '/upload', label: 'Upload & Discover' },
            ].map(({ to, label }) => (
              <Link
                key={to}
                to={to}
                className="relative px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200"
                style={{
                  color: isActive(to) ? 'var(--forest)' : 'var(--bronze)',
                  background: isActive(to) ? 'rgba(39, 64, 58, 0.07)' : 'transparent',
                  fontFamily: 'var(--font-sans)',
                }}
                onMouseEnter={e => {
                  if (!isActive(to)) {
                    e.currentTarget.style.color = 'var(--charcoal)';
                    e.currentTarget.style.background = 'rgba(46,49,56,0.04)';
                  }
                }}
                onMouseLeave={e => {
                  if (!isActive(to)) {
                    e.currentTarget.style.color = 'var(--bronze)';
                    e.currentTarget.style.background = 'transparent';
                  }
                }}
              >
                {label}
                {isActive(to) && (
                  <span
                    className="absolute bottom-0.5 left-4 right-4 h-0.5 rounded-full"
                    style={{ background: 'var(--forest)' }}
                  />
                )}
              </Link>
            ))}
          </div>

          {/* ── Status Badge ── */}
          <div
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold tracking-wide"
            style={{
              background: 'rgba(39, 64, 58, 0.07)',
              border: '1px solid rgba(39, 64, 58, 0.18)',
              color: 'var(--forest)',
              fontFamily: 'var(--font-sans)',
              letterSpacing: '0.06em',
            }}
          >
            {/* Pulsing dot */}
            <span className="relative flex h-2 w-2">
              <span
                className="absolute inline-flex h-full w-full rounded-full animate-ping"
                style={{ background: 'var(--sage)', opacity: 0.7 }}
              />
              <span
                className="relative inline-flex h-2 w-2 rounded-full"
                style={{ background: 'var(--forest)' }}
              />
            </span>
            <span className="uppercase text-[10px]">Active</span>
          </div>

        </div>
      </div>
    </nav>
  );
};

export default Navbar;
