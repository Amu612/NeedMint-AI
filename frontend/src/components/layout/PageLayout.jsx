import React from 'react';
import Navbar from './Navbar';

export const PageLayout = ({ children }) => {
  return (
    <div
      className="min-h-screen antialiased"
      style={{ background: 'var(--ivory)', color: 'var(--text-primary)' }}
    >
      {/* ── Organic blob background ── */}
      <div
        className="pointer-events-none fixed inset-0 z-0 overflow-hidden"
        aria-hidden="true"
      >
        {/* Top-left warm sage blob */}
        <svg
          className="absolute -top-[10%] -left-[15%] w-[60vw] h-[60vw] opacity-40 animate-float-blob"
          viewBox="0 0 600 600"
          xmlns="http://www.w3.org/2000/svg"
        >
          <filter id="blur1">
            <feGaussianBlur stdDeviation="80" />
          </filter>
          <ellipse
            filter="url(#blur1)"
            cx="300" cy="300"
            rx="280" ry="240"
            fill="#B8C4A7"
            fillOpacity="0.45"
          />
        </svg>

        {/* Bottom-right champagne blob */}
        <svg
          className="absolute -bottom-[15%] -right-[15%] w-[55vw] h-[55vw] opacity-35"
          style={{ animation: 'floatBlob 16s ease-in-out infinite reverse' }}
          viewBox="0 0 600 600"
          xmlns="http://www.w3.org/2000/svg"
        >
          <filter id="blur2">
            <feGaussianBlur stdDeviation="90" />
          </filter>
          <ellipse
            filter="url(#blur2)"
            cx="300" cy="320"
            rx="260" ry="230"
            fill="#D6C29A"
            fillOpacity="0.5"
          />
        </svg>

        {/* Center-left mist blob */}
        <svg
          className="absolute top-[30%] -left-[5%] w-[30vw] h-[30vw] opacity-25"
          style={{ animation: 'floatBlob 20s ease-in-out 4s infinite' }}
          viewBox="0 0 400 400"
          xmlns="http://www.w3.org/2000/svg"
        >
          <filter id="blur3">
            <feGaussianBlur stdDeviation="60" />
          </filter>
          <ellipse
            filter="url(#blur3)"
            cx="200" cy="200"
            rx="180" ry="160"
            fill="#D7E5F0"
            fillOpacity="0.6"
          />
        </svg>

        {/* Subtle paper noise texture overlay */}
        <div
          className="absolute inset-0"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23noise)' opacity='0.025'/%3E%3C/svg%3E")`,
            backgroundRepeat: 'repeat',
          }}
        />
      </div>

      <Navbar />

      <main
        className="relative z-10 mx-auto max-w-7xl px-4 pt-28 pb-20 sm:px-6 lg:px-8"
      >
        {children}
      </main>
    </div>
  );
};

export default PageLayout;
