import React, { useEffect, useState } from 'react';
import { History as HistoryIcon, ShieldCheck } from 'lucide-react';
import HistoryTable from '../components/history/HistoryTable';
import { getHistory, deleteScan } from '../services/api';

export default function HistoryPage() {
  const [scans, setScans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadHistory = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getHistory(100, 0);
      setScans(res.data || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch scan history from server.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleDelete = async (scanId) => {
    if (!window.confirm(`Are you sure you want to delete scan record #${scanId}?`)) return;
    try {
      await deleteScan(scanId);
      setScans((prev) => prev.filter((s) => s.id !== scanId));
    } catch (err) {
      alert(`Error deleting scan: ${err.message}`);
    }
  };

  return (
    <div>
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.8125rem', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.25rem' }}>
          <HistoryIcon size={16} />
          <span>Audit Log Database</span>
        </div>
        <h1 style={{ fontSize: '2rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.03em', margin: 0 }}>
          Verification Scan History
        </h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', marginTop: '0.25rem' }}>
          Historical record of all analyzed images, classification verdicts, confidence metrics, and timestamps stored in SQLite.
        </p>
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

      <HistoryTable
        scans={scans}
        loading={loading}
        onRefresh={loadHistory}
        onDelete={handleDelete}
      />
    </div>
  );
}
