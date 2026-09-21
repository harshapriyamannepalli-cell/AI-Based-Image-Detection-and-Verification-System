import React, { useEffect, useState } from 'react';
import { BarChart3, RefreshCw, Activity, CheckCircle2, ShieldCheck, Gauge, Layers } from 'lucide-react';
import AnalyticsCards from '../components/analytics/AnalyticsCards';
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

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.8125rem', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.25rem' }}>
            <BarChart3 size={16} />
            <span>Academic Performance Metrics</span>
          </div>
          <h1 style={{ fontSize: '2rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.03em', margin: 0 }}>
            Analytics & Provenance Metrics
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', marginTop: '0.25rem' }}>
            Real-time aggregate telemetry computed from active SQLite database scan logs.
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

      {/* 3D Stat Cards & Distribution Meter */}
      <AnalyticsCards analytics={analytics} />

      {/* Model Parameter Specifications */}
      <div className="lab-card-3d" style={{ marginTop: '2rem' }}>
        <h3 className="card-heading">
          <Activity size={20} color="var(--primary)" />
          Classification Configuration & Metric Thresholds
        </h3>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1.25rem', marginTop: '1rem' }}>
          <div style={{ background: '#f8fafc', padding: '1.25rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
              Decision Cutoff (&tau;)
            </div>
            <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', marginTop: '0.25rem' }}>
              &tau; = 0.50 (50%)
            </div>
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
              Sigmoid &ge; 0.50 &rarr; AI-Generated; &lt; 0.50 &rarr; Real Photograph
            </div>
          </div>

          <div style={{ background: '#f8fafc', padding: '1.25rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
              Input Tensor Geometry
            </div>
            <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', marginTop: '0.25rem', fontFamily: 'var(--font-mono)' }}>
              [1, 224, 224, 3]
            </div>
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
              Standardized 3-channel RGB with bilinear resampling
            </div>
          </div>

          <div style={{ background: '#f8fafc', padding: '1.25rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
              Persistence Layer
            </div>
            <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', marginTop: '0.25rem' }}>
              SQLite Relational DB
            </div>
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
              Indexed audit table with microsecond precision
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
