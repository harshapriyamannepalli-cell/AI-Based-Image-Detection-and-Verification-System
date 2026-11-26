import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  RefreshCw,
  Image as ImageIcon,
  Video,
  CheckCircle2,
  Bot,
  Clock,
  ShieldCheck,
  Info
} from 'lucide-react';
import AnalyticsCards from '../components/analytics/AnalyticsCards';
import StatusBadge from '../components/common/StatusBadge';
import { getAnalytics } from '../services/api';

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadAnalytics = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getAnalytics();
      setAnalytics(res.data);
    } catch (err) {
      setError(err.message || 'Failed to fetch analytics from backend.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    const date = new Date(dateStr);
    return isNaN(date.getTime()) ? dateStr : date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div>
      {/* Page Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.8125rem', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.25rem' }}>
            <BarChart3 size={16} />
            <span>Community Dashboard</span>
          </div>
          <h1 style={{ fontSize: '2.15rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.035em', margin: 0 }}>
            Analysis Activity & Insights
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', marginTop: '0.35rem' }}>
            Real-time aggregate counts and recent activity of images and videos verified by the community.
          </p>
        </div>

        <button className="btn-3d btn-3d-secondary" onClick={loadAnalytics} disabled={loading}>
          <RefreshCw size={14} className={loading ? 'spin' : ''} />
          Refresh Stats
        </button>
      </div>

      {error && (
        <div
          style={{
            backgroundColor: 'var(--danger-bg)',
            border: '1px solid var(--danger-border)',
            borderRadius: 'var(--radius-md)',
            padding: '1rem',
            color: 'var(--danger-color)',
            fontSize: '0.875rem',
            marginBottom: '1.5rem',
          }}
        >
          {error}
        </div>
      )}

      {/* 1. Community Stat Cards & Distribution Meter */}
      <AnalyticsCards analytics={analytics} />

      {/* 2. Recent Analysis Activity */}
      {analytics?.recent_scans && analytics.recent_scans.length > 0 && (
        <div className="lab-card-3d" style={{ padding: '1.75rem', marginBottom: '1.75rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Clock size={18} color="var(--primary)" />
              <h3 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 800, color: 'var(--text-heading)' }}>
                Recent Verification Activity
              </h3>
            </div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Latest {analytics.recent_scans.length} items</span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {analytics.recent_scans.map((item) => {
              const isVideo = item.media_type === 'VIDEO';
              const isReal = item.prediction === 'REAL';
              return (
                <div
                  key={item.id}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '0.75rem 1rem',
                    borderRadius: 'var(--radius-md)',
                    backgroundColor: 'var(--bg-subtle)',
                    border: '1px solid var(--border-light)',
                    flexWrap: 'wrap',
                    gap: '0.75rem'
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', minWidth: '220px' }}>
                    <div
                      style={{
                        padding: '0.35rem',
                        borderRadius: 'var(--radius-sm)',
                        backgroundColor: isVideo ? '#e0f2fe' : '#eff6ff',
                        color: isVideo ? '#0284c7' : 'var(--primary)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}
                    >
                      {isVideo ? <Video size={18} /> : <ImageIcon size={18} />}
                    </div>
                    <div>
                      <div style={{ fontWeight: 700, fontSize: '0.875rem', color: 'var(--text-heading)', maxWidth: '280px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {item.original_filename}
                      </div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                        {isVideo ? `Video (${item.frames_analyzed || 1} frames)` : 'Image'} &bull; #{item.id}
                      </div>
                    </div>
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
                    <StatusBadge prediction={item.prediction} />

                    <div style={{ textAlign: 'right', minWidth: '70px' }}>
                      <div style={{ fontWeight: 800, fontSize: '0.9375rem', color: isReal ? 'var(--real-color)' : 'var(--ai-color)' }}>
                        {item.confidence_score}%
                      </div>
                      <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Confidence</div>
                    </div>

                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', minWidth: '120px', textAlign: 'right' }}>
                      {formatDate(item.created_at)}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* 3. Community Verification Guidelines & Notice */}
      <div className="lab-card-3d" style={{ padding: '1.5rem', background: '#f8fafc', border: '1px solid var(--border-light)' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}>
          <Info size={20} color="var(--primary)" style={{ flexShrink: 0, marginTop: '2px' }} />
          <div>
            <div style={{ fontWeight: 800, fontSize: '0.9375rem', color: 'var(--text-heading)', marginBottom: '0.35rem' }}>
              Important Verification Note for Users
            </div>
            <p style={{ margin: 0, fontSize: '0.8125rem', color: 'var(--text-muted)', lineHeight: '1.6' }}>
              AI detection is a statistical estimate based on learned convolutional patterns, pixel frequency anomalies, and compression characteristics. Predictions indicate model certainty rather than absolute legal proof. For sensitive or official determinations, please pair automated detection with human evaluation.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
