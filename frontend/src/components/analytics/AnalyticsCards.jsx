import React from 'react';
import { Image, Video, CheckCircle2, Bot, Layers, Gauge } from 'lucide-react';

export default function AnalyticsCards({ analytics }) {
  const stats = analytics || {
    total_scans: 0,
    total_images: 0,
    total_videos: 0,
    real_count: 0,
    ai_count: 0,
    real_percentage: 0,
    ai_percentage: 0,
    average_confidence: 0,
  };

  return (
    <div>
      {/* 4 Community KPI Cards */}
      <div className="stats-grid-3d">
        <div className="stat-box-3d">
          <div className="feature-icon-box-3d blue" style={{ margin: 0 }}>
            <Image size={24} />
          </div>
          <div>
            <div style={{ fontSize: '1.75rem', fontWeight: 900, color: 'var(--text-heading)', lineHeight: 1.1 }}>
              {stats.total_images}
            </div>
            <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              Images Analyzed
            </div>
          </div>
        </div>

        <div className="stat-box-3d">
          <div className="feature-icon-box-3d blue" style={{ margin: 0, background: 'linear-gradient(135deg, #e0f2fe, #bae6fd)', color: '#0284c7', border: '1px solid #7dd3fc' }}>
            <Video size={24} />
          </div>
          <div>
            <div style={{ fontSize: '1.75rem', fontWeight: 900, color: 'var(--text-heading)', lineHeight: 1.1 }}>
              {stats.total_videos}
            </div>
            <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              Videos Analyzed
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
              Real Detected ({stats.real_percentage}%)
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
              AI-Generated Detected ({stats.ai_percentage}%)
            </div>
          </div>
        </div>
      </div>

      {/* Result Distribution Chart */}
      <div className="lab-card-3d" style={{ marginBottom: '1.75rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h3 className="card-heading" style={{ margin: 0 }}>
              Analysis Result Distribution
            </h3>
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              Proportion of real media vs AI-generated media verified across the community.
            </div>
          </div>

          <div style={{ fontSize: '0.8125rem', fontWeight: 700, display: 'flex', gap: '1rem' }}>
            <span style={{ color: 'var(--real-color)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <CheckCircle2 size={15} /> Real: {stats.real_count} ({stats.real_percentage}%)
            </span>
            <span style={{ color: 'var(--ai-color)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <Bot size={15} /> AI-Generated: {stats.ai_count} ({stats.ai_percentage}%)
            </span>
          </div>
        </div>

        <div style={{ width: '100%', height: '16px', backgroundColor: '#e2e8f0', borderRadius: 'var(--radius-full)', overflow: 'hidden', display: 'flex', boxShadow: 'var(--shadow-inset-bevel)' }}>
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
