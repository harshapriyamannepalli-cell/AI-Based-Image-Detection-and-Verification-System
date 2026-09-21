import React, { useState } from 'react';
import { Trash2, Search, Calendar, RefreshCw, Filter, ExternalLink } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';
import { BACKEND_URL } from '../../services/api';

export default function HistoryTable({ scans, loading, onRefresh, onDelete }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');

  const filteredScans = scans.filter((scan) => {
    const term = searchTerm.toLowerCase();
    const matchesSearch =
      scan.original_filename?.toLowerCase().includes(term) ||
      scan.prediction?.toLowerCase().includes(term) ||
      String(scan.id).includes(term);

    const matchesStatus =
      statusFilter === 'ALL' ||
      (statusFilter === 'REAL' && scan.prediction === 'REAL') ||
      (statusFilter === 'AI' && scan.prediction === 'AI_GENERATED');

    return matchesSearch && matchesStatus;
  });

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
    <div className="lab-card-3d">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          {/* Search Input */}
          <div style={{ position: 'relative', width: '280px' }}>
            <Search size={16} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              placeholder="Search filename or scan ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{
                width: '100%',
                padding: '0.55rem 0.75rem 0.55rem 2.25rem',
                border: '1px solid var(--border-light)',
                borderRadius: 'var(--radius-md)',
                fontSize: '0.875rem',
                backgroundColor: 'var(--bg-subtle)',
                boxShadow: 'var(--shadow-inset-bevel)',
              }}
            />
          </div>

          {/* Filter Pills */}
          <div style={{ display: 'flex', gap: '0.35rem', background: 'var(--bg-subtle)', padding: '0.25rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
            <button
              className={`btn-3d ${statusFilter === 'ALL' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.3rem 0.75rem', fontSize: '0.75rem', border: 'none', background: statusFilter === 'ALL' ? '#ffffff' : 'transparent', fontWeight: statusFilter === 'ALL' ? 700 : 500 }}
              onClick={() => setStatusFilter('ALL')}
            >
              All ({scans.length})
            </button>
            <button
              className={`btn-3d ${statusFilter === 'REAL' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.3rem 0.75rem', fontSize: '0.75rem', border: 'none', background: statusFilter === 'REAL' ? '#ffffff' : 'transparent', color: 'var(--real-color)', fontWeight: statusFilter === 'REAL' ? 700 : 500 }}
              onClick={() => setStatusFilter('REAL')}
            >
              Real ({scans.filter(s => s.prediction === 'REAL').length})
            </button>
            <button
              className={`btn-3d ${statusFilter === 'AI' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.3rem 0.75rem', fontSize: '0.75rem', border: 'none', background: statusFilter === 'AI' ? '#ffffff' : 'transparent', color: 'var(--ai-color)', fontWeight: statusFilter === 'AI' ? 700 : 500 }}
              onClick={() => setStatusFilter('AI')}
            >
              AI-Generated ({scans.filter(s => s.prediction === 'AI_GENERATED').length})
            </button>
          </div>
        </div>

        <button
          className="btn-3d btn-3d-secondary"
          onClick={onRefresh}
          disabled={loading}
          style={{ padding: '0.5rem 0.875rem', fontSize: '0.8125rem' }}
        >
          <RefreshCw size={14} className={loading ? 'spin' : ''} />
          Refresh Database
        </button>
      </div>

      {/* 3D Table */}
      <div className="table-responsive-3d">
        <table className="lab-table-3d">
          <thead>
            <tr>
              <th>Scan ID</th>
              <th>Thumbnail & File</th>
              <th>Dimensions</th>
              <th>Authenticity Verdict</th>
              <th>Confidence</th>
              <th>Timestamp</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan="7" style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                  Loading verified scan history from SQLite database...
                </td>
              </tr>
            ) : filteredScans.length === 0 ? (
              <tr>
                <td colSpan="7" style={{ textAlign: 'center', padding: '3.5rem', color: 'var(--text-muted)' }}>
                  No matching scan history records found. Perform an analysis to view verified audit logs.
                </td>
              </tr>
            ) : (
              filteredScans.map((scan) => (
                <tr key={scan.id}>
                  <td style={{ fontWeight: 800, color: 'var(--primary)' }}>#{scan.id}</td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                      <img
                        src={`${BACKEND_URL}/api/uploads/${scan.filename}`}
                        alt={scan.original_filename}
                        style={{
                          width: '42px',
                          height: '42px',
                          objectFit: 'cover',
                          borderRadius: 'var(--radius-sm)',
                          border: '1px solid var(--border-light)',
                          boxShadow: 'var(--shadow-3d-xs)',
                        }}
                        onError={(e) => { e.target.style.display = 'none'; }}
                      />
                      <span
                        style={{ fontWeight: 600, color: 'var(--text-heading)', maxWidth: '220px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
                        title={scan.original_filename}
                      >
                        {scan.original_filename}
                      </span>
                    </div>
                  </td>
                  <td style={{ color: 'var(--text-muted)', fontSize: '0.8125rem', fontFamily: 'var(--font-mono)' }}>
                    {scan.image_width > 0 ? `${scan.image_width} × ${scan.image_height} px` : 'N/A'}
                  </td>
                  <td>
                    <StatusBadge prediction={scan.prediction} />
                  </td>
                  <td>
                    <span style={{ fontWeight: 800, color: scan.prediction === 'REAL' ? 'var(--real-color)' : 'var(--ai-color)' }}>
                      {scan.confidence_score ? `${scan.confidence_score}%` : 'N/A'}
                    </span>
                  </td>
                  <td style={{ color: 'var(--text-muted)', fontSize: '0.8125rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                      <Calendar size={13} />
                      {formatDate(scan.created_at)}
                    </div>
                  </td>
                  <td>
                    <button
                      className="btn-3d btn-3d-danger"
                      style={{ padding: '0.35rem 0.6rem', fontSize: '0.75rem' }}
                      title="Delete record from SQLite"
                      onClick={() => onDelete(scan.id)}
                    >
                      <Trash2 size={13} />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
