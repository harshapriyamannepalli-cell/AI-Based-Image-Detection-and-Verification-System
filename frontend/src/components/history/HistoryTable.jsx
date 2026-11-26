import React, { useState } from 'react';
import {
  Trash2,
  Search,
  Calendar,
  RefreshCw,
  ExternalLink,
  Download,
  FileText,
  Image as ImageIcon,
  Video,
  Eye,
  X,
  Clock,
  Film,
  CheckCircle2,
  Bot,
  AlertCircle
} from 'lucide-react';
import StatusBadge from '../common/StatusBadge';
import { BACKEND_URL } from '../../services/api';

export default function HistoryTable({ scans, loading, onRefresh, onDelete }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [activeFilter, setActiveFilter] = useState('ALL'); // 'ALL' | 'IMAGE' | 'VIDEO' | 'REAL' | 'AI' | 'HIGH_RISK'
  const [sortBy, setSortBy] = useState('date_desc');
  const [selectedScanDetails, setSelectedScanDetails] = useState(null);

  const filteredScans = scans.filter((scan) => {
    const term = searchTerm.toLowerCase();
    const matchesSearch =
      scan.original_filename?.toLowerCase().includes(term) ||
      scan.prediction?.toLowerCase().includes(term) ||
      scan.assessment?.toLowerCase().includes(term) ||
      String(scan.id).includes(term);

    const isVideo = scan.media_type === 'VIDEO';
    const isReal = scan.prediction === 'REAL';
    const isAi = scan.prediction === 'AI_GENERATED';
    const isHighRisk = scan.manipulation_risk === 'HIGH' || scan.prediction === 'AI_GENERATED';

    let matchesFilter = true;
    if (activeFilter === 'IMAGE') matchesFilter = !isVideo;
    else if (activeFilter === 'VIDEO') matchesFilter = isVideo;
    else if (activeFilter === 'REAL') matchesFilter = isReal;
    else if (activeFilter === 'AI') matchesFilter = isAi;
    else if (activeFilter === 'HIGH_RISK') matchesFilter = isHighRisk;

    return matchesSearch && matchesFilter;
  });

  const sortedScans = [...filteredScans].sort((a, b) => {
    if (sortBy === 'date_desc') return new Date(b.created_at || 0) - new Date(a.created_at || 0);
    if (sortBy === 'date_asc') return new Date(a.created_at || 0) - new Date(b.created_at || 0);
    if (sortBy === 'conf_desc') return (b.confidence_score || 0) - (a.confidence_score || 0);
    if (sortBy === 'conf_asc') return (a.confidence_score || 0) - (b.confidence_score || 0);
    return 0;
  });

  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    const date = new Date(dateStr);
    return isNaN(date.getTime()) ? dateStr : date.toLocaleString('en-US', {
      month: 'short',
      day: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const handleExportCSV = () => {
    if (!scans.length) return;
    const headers = ["ID", "Type", "Filename", "Result", "Confidence_Percent", "Frames_Analyzed", "Date"];
    const rows = scans.map(s => [
      s.id,
      `"${s.media_type || 'IMAGE'}"`,
      `"${s.original_filename}"`,
      s.prediction,
      s.confidence_score,
      s.frames_analyzed || 1,
      `"${s.created_at}"`
    ]);
    const csvContent = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map(e => e.join(","))].join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `verification_history_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleExportJSON = () => {
    if (!scans.length) return;
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(scans, null, 2));
    const link = document.createElement("a");
    link.setAttribute("href", dataStr);
    link.setAttribute("download", `verification_history_${Date.now()}.json`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="lab-card-3d">
      {/* Top Filter and Search Bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
          {/* Search Input */}
          <div style={{ position: 'relative', width: '240px' }}>
            <Search size={15} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              placeholder="Search filename or ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{
                width: '100%',
                padding: '0.5rem 0.75rem 0.5rem 2.25rem',
                border: '1px solid var(--border-light)',
                borderRadius: 'var(--radius-md)',
                fontSize: '0.8125rem',
                backgroundColor: 'var(--bg-subtle)',
                boxShadow: 'var(--shadow-inset-bevel)',
              }}
            />
          </div>

          {/* Filter Pills */}
          <div style={{ display: 'flex', gap: '0.25rem', background: 'var(--bg-subtle)', padding: '0.2rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)', flexWrap: 'wrap' }}>
            <button
              className={`btn-3d ${activeFilter === 'ALL' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.25rem 0.65rem', fontSize: '0.75rem', border: 'none', background: activeFilter === 'ALL' ? '#ffffff' : 'transparent', fontWeight: activeFilter === 'ALL' ? 700 : 500 }}
              onClick={() => setActiveFilter('ALL')}
            >
              All ({scans.length})
            </button>
            <button
              className={`btn-3d ${activeFilter === 'IMAGE' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.25rem 0.65rem', fontSize: '0.75rem', border: 'none', background: activeFilter === 'IMAGE' ? '#ffffff' : 'transparent', color: 'var(--primary)', fontWeight: activeFilter === 'IMAGE' ? 700 : 500 }}
              onClick={() => setActiveFilter('IMAGE')}
            >
              Images ({scans.filter(s => s.media_type !== 'VIDEO').length})
            </button>
            <button
              className={`btn-3d ${activeFilter === 'VIDEO' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.25rem 0.65rem', fontSize: '0.75rem', border: 'none', background: activeFilter === 'VIDEO' ? '#ffffff' : 'transparent', color: '#0284c7', fontWeight: activeFilter === 'VIDEO' ? 700 : 500 }}
              onClick={() => setActiveFilter('VIDEO')}
            >
              Videos ({scans.filter(s => s.media_type === 'VIDEO').length})
            </button>
            <button
              className={`btn-3d ${activeFilter === 'REAL' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.25rem 0.65rem', fontSize: '0.75rem', border: 'none', background: activeFilter === 'REAL' ? '#ffffff' : 'transparent', color: 'var(--real-color)', fontWeight: activeFilter === 'REAL' ? 700 : 500 }}
              onClick={() => setActiveFilter('REAL')}
            >
              Real ({scans.filter(s => s.prediction === 'REAL').length})
            </button>
            <button
              className={`btn-3d ${activeFilter === 'AI' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.25rem 0.65rem', fontSize: '0.75rem', border: 'none', background: activeFilter === 'AI' ? '#ffffff' : 'transparent', color: 'var(--ai-color)', fontWeight: activeFilter === 'AI' ? 700 : 500 }}
              onClick={() => setActiveFilter('AI')}
            >
              AI-Generated ({scans.filter(s => s.prediction === 'AI_GENERATED').length})
            </button>
            <button
              className={`btn-3d ${activeFilter === 'HIGH_RISK' ? 'btn-3d-secondary' : ''}`}
              style={{ padding: '0.25rem 0.65rem', fontSize: '0.75rem', border: 'none', background: activeFilter === 'HIGH_RISK' ? '#ffffff' : 'transparent', color: '#dc2626', fontWeight: activeFilter === 'HIGH_RISK' ? 700 : 500 }}
              onClick={() => setActiveFilter('HIGH_RISK')}
            >
              Flagged Risk ({scans.filter(s => s.manipulation_risk === 'HIGH' || s.prediction === 'AI_GENERATED').length})
            </button>
          </div>

          {/* Sort Selector */}
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            style={{
              padding: '0.45rem 0.65rem',
              fontSize: '0.75rem',
              borderRadius: 'var(--radius-sm)',
              border: '1px solid var(--border-light)',
              backgroundColor: 'var(--bg-subtle)',
              color: 'var(--text-heading)',
              fontWeight: 600,
              cursor: 'pointer'
            }}
          >
            <option value="date_desc">Newest First</option>
            <option value="date_asc">Oldest First</option>
            <option value="conf_desc">Highest Confidence</option>
            <option value="conf_asc">Lowest Confidence</option>
          </select>
        </div>

        {/* Action Buttons */}
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          <button
            className="btn-3d btn-3d-secondary"
            onClick={handleExportCSV}
            title="Download CSV report"
            style={{ padding: '0.45rem 0.8rem', fontSize: '0.75rem' }}
          >
            <Download size={13} />
            Export CSV
          </button>

          <button
            className="btn-3d btn-3d-secondary"
            onClick={handleExportJSON}
            title="Download JSON log"
            style={{ padding: '0.45rem 0.8rem', fontSize: '0.75rem' }}
          >
            <FileText size={13} />
            Export JSON
          </button>

          <button
            className="btn-3d btn-3d-secondary"
            onClick={onRefresh}
            disabled={loading}
            style={{ padding: '0.45rem 0.8rem', fontSize: '0.75rem' }}
          >
            <RefreshCw size={13} className={loading ? 'spin' : ''} />
            Refresh
          </button>
        </div>
      </div>

      {/* Unified History Table */}
      <div className="table-responsive-3d">
        <table className="lab-table-3d">
          <thead>
            <tr>
              <th style={{ width: '85px' }}>Type</th>
              <th>File & Preview</th>
              <th>Result</th>
              <th>Confidence</th>
              <th>Date / Time</th>
              <th style={{ textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                  Loading analysis history...
                </td>
              </tr>
            ) : sortedScans.length === 0 ? (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center', padding: '3.5rem', color: 'var(--text-muted)' }}>
                  No analysis records match your filter. Upload an image or video to see records here.
                </td>
              </tr>
            ) : (
              sortedScans.map((scan) => {
                const isVideo = scan.media_type === 'VIDEO';
                const isReal = scan.prediction === 'REAL';
                const thumbSrc = isVideo
                  ? (scan.thumbnail_url || (scan.details?.top_suspicious_frames?.[0]?.thumbnail_base64) || null)
                  : `${BACKEND_URL}/api/uploads/${scan.filename}`;

                return (
                  <tr key={scan.id}>
                    {/* 1. Type Badge */}
                    <td>
                      <span
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '0.3rem',
                          fontSize: '0.7rem',
                          fontWeight: 800,
                          padding: '0.2rem 0.55rem',
                          borderRadius: 'var(--radius-full)',
                          backgroundColor: isVideo ? '#e0f2fe' : '#eff6ff',
                          color: isVideo ? '#0284c7' : 'var(--primary)',
                          border: `1px solid ${isVideo ? '#bae6fd' : 'var(--primary-border)'}`
                        }}
                      >
                        {isVideo ? <Video size={12} /> : <ImageIcon size={12} />}
                        {isVideo ? 'VIDEO' : 'IMAGE'}
                      </span>
                    </td>

                    {/* 2. File & Preview */}
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                        {thumbSrc ? (
                          <img
                            src={thumbSrc}
                            alt={scan.original_filename}
                            style={{
                              width: '42px',
                              height: '42px',
                              objectFit: 'cover',
                              borderRadius: 'var(--radius-sm)',
                              border: '1px solid var(--border-light)',
                              backgroundColor: '#000'
                            }}
                            onError={(e) => { e.target.style.display = 'none'; }}
                          />
                        ) : (
                          <div
                            style={{
                              width: '42px',
                              height: '42px',
                              borderRadius: 'var(--radius-sm)',
                              backgroundColor: isVideo ? '#0284c7' : '#2563eb',
                              color: '#fff',
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center'
                            }}
                          >
                            {isVideo ? <Film size={18} /> : <ImageIcon size={18} />}
                          </div>
                        )}
                        <div>
                          <div
                            style={{ fontWeight: 700, color: 'var(--text-heading)', maxWidth: '240px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
                            title={scan.original_filename}
                          >
                            {scan.original_filename}
                          </div>
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                            {isVideo ? `${scan.frames_analyzed || 1} frames analyzed` : `#${scan.id}`}
                          </div>
                        </div>
                      </div>
                    </td>

                    {/* 3. Result Status */}
                    <td>
                      <StatusBadge prediction={scan.prediction} />
                    </td>

                    {/* 4. Confidence */}
                    <td>
                      <span style={{ fontWeight: 800, fontSize: '0.9375rem', color: isReal ? 'var(--real-color)' : 'var(--ai-color)' }}>
                        {scan.confidence_score ? `${scan.confidence_score}%` : 'N/A'}
                      </span>
                    </td>

                    {/* 5. Date */}
                    <td style={{ color: 'var(--text-muted)', fontSize: '0.8125rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                        <Calendar size={13} />
                        {formatDate(scan.created_at)}
                      </div>
                    </td>

                    {/* 6. Actions */}
                    <td style={{ textAlign: 'right' }}>
                      <div style={{ display: 'inline-flex', gap: '0.35rem' }}>
                        <button
                          className="btn-3d btn-3d-secondary"
                          style={{ padding: '0.35rem 0.65rem', fontSize: '0.75rem', display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}
                          title="View Details"
                          onClick={() => setSelectedScanDetails(scan)}
                        >
                          <Eye size={13} />
                          Details
                        </button>

                        {!isVideo && (
                          <a
                            href={`${BACKEND_URL}/api/report/${scan.id}?format=html`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="btn-3d btn-3d-secondary"
                            style={{ padding: '0.35rem 0.6rem', fontSize: '0.75rem', textDecoration: 'none', display: 'inline-flex', alignItems: 'center' }}
                            title="View / Print Certificate"
                          >
                            <ExternalLink size={13} />
                          </a>
                        )}

                        <button
                          className="btn-3d btn-3d-danger"
                          style={{ padding: '0.35rem 0.6rem', fontSize: '0.75rem' }}
                          title="Delete record"
                          onClick={() => onDelete(scan.id)}
                        >
                          <Trash2 size={13} />
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Details Modal */}
      {selectedScanDetails && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(15, 23, 42, 0.65)',
            backdropFilter: 'blur(6px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999,
            padding: '1rem',
          }}
          onClick={() => setSelectedScanDetails(null)}
        >
          <div
            className="lab-card-3d"
            style={{ maxWidth: '580px', width: '100%', padding: '1.75rem', position: 'relative', maxHeight: '90vh', overflowY: 'auto' }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                {selectedScanDetails.media_type === 'VIDEO' ? <Video size={20} color="#0284c7" /> : <ImageIcon size={20} color="var(--primary)" />}
                <h3 style={{ margin: 0, fontSize: '1.2rem', fontWeight: 800 }}>
                  {selectedScanDetails.media_type === 'VIDEO' ? 'Video Analysis Details' : 'Image Analysis Details'}
                </h3>
              </div>
              <button
                onClick={() => setSelectedScanDetails(null)}
                style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}
              >
                <X size={20} />
              </button>
            </div>

            {/* Preview Banner */}
            <div style={{ marginBottom: '1.25rem', textAlign: 'center', backgroundColor: '#000', borderRadius: 'var(--radius-sm)', overflow: 'hidden' }}>
              {selectedScanDetails.media_type === 'VIDEO' ? (
                selectedScanDetails.video_url ? (
                  <video
                    src={`${BACKEND_URL}${selectedScanDetails.video_url}`}
                    controls
                    style={{ width: '100%', maxHeight: '240px', objectFit: 'contain' }}
                  />
                ) : (
                  <div style={{ padding: '2rem', color: '#fff' }}>Video Stream Record</div>
                )
              ) : (
                <img
                  src={`${BACKEND_URL}/api/uploads/${selectedScanDetails.filename}`}
                  alt={selectedScanDetails.original_filename}
                  style={{ width: '100%', maxHeight: '240px', objectFit: 'contain' }}
                  onError={(e) => { e.target.style.display = 'none'; }}
                />
              )}
            </div>

            {/* Metadata Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginBottom: '1.25rem' }}>
              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Filename</div>
                <div style={{ fontWeight: 700, fontSize: '0.875rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={selectedScanDetails.original_filename}>
                  {selectedScanDetails.original_filename}
                </div>
              </div>

              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Analysis ID</div>
                <div style={{ fontWeight: 700, fontSize: '0.875rem' }}>
                  #{selectedScanDetails.id}
                </div>
              </div>

              <div style={{ padding: '0.75rem', backgroundColor: selectedScanDetails.prediction === 'REAL' ? '#dcfce7' : '#f3e8ff', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.7rem', color: selectedScanDetails.prediction === 'REAL' ? '#15803d' : '#6b21a8', textTransform: 'uppercase', fontWeight: 700 }}>Final Verdict</div>
                <div style={{ fontWeight: 900, fontSize: '1rem', color: selectedScanDetails.prediction === 'REAL' ? '#16a34a' : '#7c3aed' }}>
                  {selectedScanDetails.prediction}
                </div>
              </div>

              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Confidence Score</div>
                <div style={{ fontWeight: 900, fontSize: '1rem', color: 'var(--text-heading)' }}>
                  {selectedScanDetails.confidence_score}%
                </div>
              </div>

              {selectedScanDetails.media_type === 'VIDEO' ? (
                <>
                  <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Frames Analyzed</div>
                    <div style={{ fontWeight: 800, fontSize: '0.875rem' }}>
                      {selectedScanDetails.frames_analyzed || selectedScanDetails.details?.video_metadata?.frames_analyzed || 'N/A'} frames
                    </div>
                  </div>

                  <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Video Breakdown</div>
                    <div style={{ fontWeight: 700, fontSize: '0.8125rem' }}>
                      {selectedScanDetails.details?.frame_breakdown ? (
                        `${selectedScanDetails.details.frame_breakdown.real_percentage}% Real / ${selectedScanDetails.details.frame_breakdown.ai_percentage}% AI`
                      ) : 'Frame telemetry recorded'}
                    </div>
                  </div>
                </>
              ) : (
                <>
                  <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Dimensions</div>
                    <div style={{ fontWeight: 700, fontSize: '0.875rem' }}>
                      {selectedScanDetails.image_width > 0 ? `${selectedScanDetails.image_width} × ${selectedScanDetails.image_height} px` : '224 × 224 px'}
                    </div>
                  </div>

                  <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Assessment</div>
                    <div style={{ fontWeight: 700, fontSize: '0.8125rem' }}>
                      {selectedScanDetails.assessment || selectedScanDetails.details?.assessment || 'Standard'}
                    </div>
                  </div>

                  <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Manipulation Risk</div>
                    <div style={{ fontWeight: 700, fontSize: '0.8125rem', color: selectedScanDetails.manipulation_risk === 'HIGH' ? '#dc2626' : 'var(--text-heading)' }}>
                      {selectedScanDetails.manipulation_risk || selectedScanDetails.details?.manipulation_risk || 'LOW'}
                    </div>
                  </div>
                </>
              )}
            </div>

            {selectedScanDetails.file_hash && (
              <div style={{ padding: '0.65rem 0.75rem', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)', marginBottom: '1rem', fontSize: '0.7rem' }}>
                <span style={{ color: 'var(--text-muted)', fontWeight: 700, textTransform: 'uppercase' }}>SHA-256 Fingerprint: </span>
                <span style={{ fontFamily: 'monospace', wordBreak: 'break-all', color: 'var(--text-heading)' }}>{selectedScanDetails.file_hash}</span>
              </div>
            )}

            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.35rem', marginBottom: '1.25rem' }}>
              <Clock size={14} />
              <span>Analyzed on {formatDate(selectedScanDetails.created_at)}</span>
            </div>

            <button
              className="btn-3d btn-3d-secondary"
              style={{ width: '100%', padding: '0.65rem' }}
              onClick={() => setSelectedScanDetails(null)}
            >
              Close Details
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
