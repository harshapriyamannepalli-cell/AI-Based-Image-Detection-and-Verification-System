import React from 'react';
import { Layers, CheckCircle2, Bot, Gauge, TrendingUp, ShieldCheck } from 'lucide-react';

export default function AnalyticsCards({ analytics }) {
  const stats = analytics || {
    total_scans: 0,
    real_count: 0,
    ai_count: 0,
    real_percentage: 0,
    ai_percentage: 0,
    average_confidence: 0,
    recent_activity: [],
  };

  return (
    <div>
      {/* 4 3D Stat Cards */}
      <div className="stats-grid-3d">
        <div className="stat-box-3d">
          <div className="feature-icon-box-3d blue" style={{ margin: 0 }}>
            <Layers size={24} />
          </div>
          <div>
            <div style={{ fontSize: '1.75rem', fontWeight: 900, color: 'var(--text-heading)', lineHeight: 1.1 }}>
              {stats.total_scans}
            </div>
            <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              Total Images Verified
            </div>
          </div>
        </div>

        <div className="stat-box-3d">
          <div className="feature-icon-box-3d green" style={{ margin: 0 }}>
            <CheckCircle2 size={24} />
          </div>
          <div>
            <div style={{ fontSize: '1.75rem', fontWeight: 900, color: 'var(--real-color)', lineHeight: 1.1 }}>
              {stats.real_count}
            </div>
            <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              Real Photographs ({stats.real_percentage}%)
            </div>
          </div>
        </div>

        <div className="stat-box-3d">
          <div className="feature-icon-box-3d purple" style={{ margin: 0 }}>
            <Bot size={24} />
          </div>
          <div>
            <div style={{ fontSize: '1.75rem', fontWeight: 900, color: 'var(--ai-color)', lineHeight: 1.1 }}>
              {stats.ai_count}
            </div>
            <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              AI-Generated Images ({stats.ai_percentage}%)
            </div>
          </div>
        </div>

        <div className="stat-box-3d">
          <div className="feature-icon-box-3d blue" style={{ margin: 0, background: 'linear-gradient(135deg, #fffbeb, #fef3c7)', color: 'var(--warn-color)', border: '1px solid var(--warn-border)' }}>
            <Gauge size={24} />
          </div>
          <div>
            <div style={{ fontSize: '1.75rem', fontWeight: 900, color: 'var(--text-heading)', lineHeight: 1.1 }}>
              {stats.average_confidence}%
            </div>
            <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              Mean Confidence Score
            </div>
          </div>
        </div>
      </div>

      {/* Distribution Ratio Card */}
      <div className="lab-card-3d">
        <h3 className="card-heading">
          <TrendingUp size={20} color="var(--primary)" />
          Ground-Truth Image Distribution Ratio
        </h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1.5rem', lineHeight: '1.6' }}>
          Real-time proportional classification distribution queried directly from the SQLite database.
        </p>

        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem', fontWeight: 700, marginBottom: '0.5rem' }}>
          <span style={{ color: 'var(--real-color)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
            <CheckCircle2 size={16} /> Real: {stats.real_count} ({stats.real_percentage}%)
          </span>
          <span style={{ color: 'var(--ai-color)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
            <Bot size={16} /> AI-Generated: {stats.ai_count} ({stats.ai_percentage}%)
          </span>
        </div>

        <div style={{ width: '100%', height: '18px', backgroundColor: '#e2e8f0', borderRadius: 'var(--radius-full)', overflow: 'hidden', display: 'flex', boxShadow: 'var(--shadow-inset-bevel)' }}>
          <div
            style={{
              width: `${stats.real_percentage}%`,
              background: 'linear-gradient(90deg, #059669, #10b981)',
              transition: 'width 0.8s cubic-bezier(0.4, 0, 0.2, 1)',
            }}
          />
          <div
            style={{
              width: `${stats.ai_percentage}%`,
              background: 'linear-gradient(90deg, #7c3aed, #a855f7)',
              transition: 'width 0.8s cubic-bezier(0.4, 0, 0.2, 1)',
            }}
          />
        </div>
      </div>
    </div>
  );
}
