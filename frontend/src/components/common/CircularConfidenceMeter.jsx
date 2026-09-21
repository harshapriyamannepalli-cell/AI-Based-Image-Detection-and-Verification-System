import React from 'react';
import { ShieldCheck, Bot, CheckCircle2 } from 'lucide-react';

export default function CircularConfidenceMeter({ confidence, prediction, size = 180, strokeWidth = 14 }) {
  const isReal = prediction === 'REAL';
  const isAi = prediction === 'AI_GENERATED';
  const validConfidence = Math.min(Math.max(confidence || 0, 0), 100);

  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const strokeDashoffset = circumference - (validConfidence / 100) * circumference;

  const gradientId = isReal ? 'realGradient' : 'aiGradient';
  const startColor = isReal ? '#059669' : '#7c3aed';
  const endColor = isReal ? '#10b981' : '#a855f7';
  const glowColor = isReal ? 'rgba(5, 150, 105, 0.25)' : 'rgba(124, 58, 237, 0.25)';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ position: 'relative', width: size, height: size, filter: `drop-shadow(0 6px 12px ${glowColor})` }}>
        <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
          <defs>
            <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor={startColor} />
              <stop offset="100%" stopColor={endColor} />
            </linearGradient>
          </defs>

          {/* Background Track Circle */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke="#e2e8f0"
            strokeWidth={strokeWidth}
            fill="transparent"
          />

          {/* Animated Value Stroke Circle */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke={`url(#${gradientId})`}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            fill="transparent"
            style={{
              transition: 'stroke-dashoffset 1.2s cubic-bezier(0.4, 0, 0.2, 1)',
              transform: 'rotate(-90deg)',
              transformOrigin: '50% 50%',
            }}
          />
        </svg>

        {/* Center Percentage and Status Readout */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            textAlign: 'center',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'baseline' }}>
            <span style={{ fontSize: '2.25rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.03em', lineHeight: 1 }}>
              {validConfidence}
            </span>
            <span style={{ fontSize: '1.125rem', fontWeight: 700, color: 'var(--text-muted)', marginLeft: '2px' }}>%</span>
          </div>

          <span style={{ fontSize: '0.6875rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginTop: '0.25rem' }}>
            Confidence
          </span>
        </div>
      </div>
    </div>
  );
}
