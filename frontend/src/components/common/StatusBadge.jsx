import React from 'react';
import { CheckCircle2, Bot, Clock } from 'lucide-react';

export default function StatusBadge({ prediction, confidence }) {
  if (prediction === 'REAL') {
    return (
      <span
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.375rem',
          padding: '0.3rem 0.75rem',
          borderRadius: 'var(--radius-full)',
          fontSize: '0.75rem',
          fontWeight: 800,
          backgroundColor: 'var(--real-bg)',
          color: 'var(--real-color)',
          border: '1px solid var(--real-border)',
          boxShadow: '0 2px 4px var(--real-shadow), inset 0 1px 0 rgba(255,255,255,0.8)',
          letterSpacing: '0.02em',
        }}
      >
        <CheckCircle2 size={14} />
        REAL {confidence ? `(${confidence}%)` : ''}
      </span>
    );
  }

  if (prediction === 'AI_GENERATED') {
    return (
      <span
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.375rem',
          padding: '0.3rem 0.75rem',
          borderRadius: 'var(--radius-full)',
          fontSize: '0.75rem',
          fontWeight: 800,
          backgroundColor: 'var(--ai-bg)',
          color: 'var(--ai-color)',
          border: '1px solid var(--ai-border)',
          boxShadow: '0 2px 4px var(--ai-shadow), inset 0 1px 0 rgba(255,255,255,0.8)',
          letterSpacing: '0.02em',
        }}
      >
        <Bot size={14} />
        AI-GENERATED {confidence ? `(${confidence}%)` : ''}
      </span>
    );
  }

  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '0.375rem',
        padding: '0.3rem 0.75rem',
        borderRadius: 'var(--radius-full)',
        fontSize: '0.75rem',
        fontWeight: 700,
        backgroundColor: '#f1f5f9',
        color: '#64748b',
        border: '1px solid #e2e8f0',
      }}
    >
      <Clock size={14} />
      {prediction || 'PENDING'}
    </span>
  );
}
