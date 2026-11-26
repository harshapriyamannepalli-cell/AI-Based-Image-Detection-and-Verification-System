import React, { useState } from 'react';
import {
  CheckCircle2,
  Bot,
  RotateCcw,
  ShieldCheck,
  AlertTriangle,
  HelpCircle,
  Cpu,
  Layers,
  FileText,
  Camera,
  Info,
  Download,
  Eye,
  Activity,
  Zap,
  Fingerprint,
  Copy,
  Check,
  Sparkles,
  SearchCheck,
  SlidersHorizontal,
  Shield,
  Hash,
  Scan,
  AlertCircle,
  Radio,
  Grid3X3
} from 'lucide-react';
import CircularConfidenceMeter from '../common/CircularConfidenceMeter';
import { getReportUrl } from '../../services/api';

export default function ResultCard({ result, onAnalyzeAgain }) {
  const [activeTab, setActiveTab] = useState('overview');
  const [activeVisualTab, setActiveVisualTab] = useState('overlay');
  const [copiedHash, setCopiedHash] = useState(false);

  if (!result) return null;

  const isReal = result.prediction === 'REAL';
  const isAi = result.prediction === 'AI_GENERATED';
  const confidence = result.confidence ?? result.confidence_score ?? 0;
  const rawProb = result.raw_probability !== undefined ? result.raw_probability : (isAi ? confidence / 100 : (100 - confidence) / 100);

  const verificationStatus = result.verification_status || (confidence >= 80 ? 'HIGH CONFIDENCE' : (confidence >= 60 ? 'MODERATE CONFIDENCE' : 'UNCERTAIN'));
  const statusDesc = result.status_description || 'Statistical classification output based on deep feature analysis.';
  const modelInfo = result.model_info || { name: 'EfficientNetV2B0 (Advanced)' };
  const forensics = result.forensics || {};
  const sha256 = forensics.checksum_sha256 || 'N/A';
  const metaStatus = forensics.metadata_status || {};
  const signalMetrics = forensics.signal_metrics || {};
  const ela = forensics.error_level_analysis || {};
  const riskRadar = forensics.risk_radar || {};
  const gradcam = result.gradcam || {};
  const assessment = result.assessment || (isAi ? 'LIKELY AI-GENERATED' : 'LIKELY REAL');
  const manipulationRisk = result.manipulation_risk || forensics.manipulation_analysis?.manipulation_risk || 'LOW';
  const manipulationAnalysis = forensics.manipulation_analysis || {};
  const perceptualHash = result.perceptual_hash || forensics.perceptual_hash || {};
  const duplicateDetection = result.duplicate_detection || null;

  // Forensic visualization images from backend
  const noiseResidualMap = forensics.noise_residual_map || null;
  const fftSpectrumMap = forensics.fft_spectrum_map || null;
  const edgeDetectionMap = forensics.edge_detection_map || null;

  const formatDate = (dateStr) => {
    if (!dateStr) return new Date().toLocaleTimeString();
    const d = new Date(dateStr);
    return isNaN(d.getTime()) ? dateStr : d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  };

  const handleCopyHash = () => {
    if (sha256 && sha256 !== 'N/A') {
      navigator.clipboard.writeText(sha256);
      setCopiedHash(true);
      setTimeout(() => setCopiedHash(false), 2000);
    }
  };

  const getStatusBadgeStyle = () => {
    if (verificationStatus.includes('HIGH')) {
      return { bg: 'rgba(22, 163, 74, 0.12)', color: '#16a34a', border: 'rgba(22, 163, 74, 0.3)', icon: <ShieldCheck size={18} /> };
    } else if (verificationStatus.includes('MODERATE')) {
      return { bg: 'rgba(217, 119, 6, 0.12)', color: '#d97706', border: 'rgba(217, 119, 6, 0.3)', icon: <AlertTriangle size={18} /> };
    } else {
      return { bg: 'rgba(220, 38, 38, 0.12)', color: '#dc2626', border: 'rgba(220, 38, 38, 0.3)', icon: <HelpCircle size={18} /> };
    }
  };

  const getAssessmentStyle = () => {
    if (assessment.includes('LIKELY REAL')) return { bg: '#dcfce7', color: '#15803d', border: '#bbf7d0' };
    if (assessment.includes('LIKELY AI')) return { bg: '#f3e8ff', color: '#6b21a8', border: '#e9d5ff' };
    if (assessment.includes('MANIPULATION')) return { bg: '#fef3c7', color: '#92400e', border: '#fde68a' };
    return { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' };
  };

  const getManipulationColor = () => {
    if (manipulationRisk === 'HIGH') return '#dc2626';
    if (manipulationRisk === 'MEDIUM') return '#d97706';
    return '#16a34a';
  };

  const statusStyle = getStatusBadgeStyle();
  const assessStyle = getAssessmentStyle();

  const TABS = [
    { key: 'overview', label: 'Overview', icon: <Shield size={14} /> },
    { key: 'ai-analysis', label: 'AI Analysis', icon: <Cpu size={14} /> },
    { key: 'forensics', label: 'Forensic Analysis', icon: <SearchCheck size={14} /> },
    { key: 'metadata', label: 'Metadata', icon: <Camera size={14} /> },
    { key: 'explainability', label: 'Explainability', icon: <Eye size={14} /> },
    { key: 'integrity', label: 'Integrity', icon: <Fingerprint size={14} /> },
  ];

  return (
    <div className={`result-box-3d ${isReal ? 'real' : (isAi ? 'ai' : '')}`} style={{ padding: '1.75rem' }}>
      {/* Top Classification Verdict Header */}
      <div className="verdict-header">
        <div>
          <div style={{ fontSize: '0.75rem', fontWeight: 800, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.35rem' }}>
            Authenticity Verification Verdict
          </div>
          <div className={`verdict-badge-3d ${isReal ? 'real' : (isAi ? 'ai' : '')}`}>
            {isReal ? <CheckCircle2 size={24} /> : <Bot size={24} />}
            <span>{isReal ? 'AUTHENTIC PHOTOGRAPH' : 'AI-GENERATED SYNTHESIS'}</span>
          </div>
        </div>

        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Model Confidence
          </div>
          <div style={{ fontSize: '2.4rem', fontWeight: 900, color: isReal ? 'var(--real-color)' : (isAi ? 'var(--ai-color)' : 'var(--text-heading)'), lineHeight: 1.1 }}>
            {confidence}%
          </div>
        </div>
      </div>

      {/* Assessment Badge */}
      <div style={{ display: 'flex', gap: '0.75rem', marginTop: '1rem', flexWrap: 'wrap' }}>
        <div
          style={{
            backgroundColor: assessStyle.bg,
            color: assessStyle.color,
            border: `1.5px solid ${assessStyle.border}`,
            padding: '0.4rem 0.85rem',
            borderRadius: '9999px',
            fontSize: '0.75rem',
            fontWeight: 800,
            letterSpacing: '0.03em',
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.3rem'
          }}
        >
          <Shield size={13} />
          {assessment}
        </div>

        <div
          style={{
            backgroundColor: manipulationRisk === 'LOW' ? '#f0fdf4' : manipulationRisk === 'MEDIUM' ? '#fffbeb' : '#fef2f2',
            color: getManipulationColor(),
            border: `1.5px solid ${manipulationRisk === 'LOW' ? '#bbf7d0' : manipulationRisk === 'MEDIUM' ? '#fde68a' : '#fecaca'}`,
            padding: '0.4rem 0.85rem',
            borderRadius: '9999px',
            fontSize: '0.75rem',
            fontWeight: 800,
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.3rem'
          }}
        >
          <AlertCircle size={13} />
          Manipulation Risk: {manipulationRisk}
        </div>
      </div>

      {/* Duplicate Detection Alert */}
      {duplicateDetection?.is_duplicate && (
        <div
          style={{
            marginTop: '0.75rem',
            backgroundColor: '#eff6ff',
            border: '1px solid #bfdbfe',
            borderRadius: 'var(--radius-md)',
            padding: '0.65rem 0.875rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            fontSize: '0.8125rem',
            color: '#1e40af'
          }}
        >
          <Hash size={16} />
          <span>
            <strong>Duplicate Detected:</strong> This image was previously analyzed (Scan #{duplicateDetection.previous_scan_id}) — Result: {duplicateDetection.previous_prediction} ({duplicateDetection.previous_confidence}%)
          </span>
        </div>
      )}

      {/* Verification Status Banner */}
      <div
        style={{
          marginTop: '1rem',
          backgroundColor: statusStyle.bg,
          border: `1px solid ${statusStyle.border}`,
          borderRadius: 'var(--radius-md)',
          padding: '0.75rem 1rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
          boxShadow: 'var(--shadow-3d-xs)'
        }}
      >
        <span style={{ color: statusStyle.color, flexShrink: 0 }}>{statusStyle.icon}</span>
        <div style={{ flex: 1 }}>
          <div style={{ fontWeight: 800, fontSize: '0.8125rem', color: statusStyle.color, letterSpacing: '0.03em' }}>
            VERIFICATION LEVEL: {verificationStatus}
          </div>
          <div style={{ fontSize: '0.725rem', color: 'var(--text-body)', marginTop: '2px', lineHeight: '1.4' }}>
            {statusDesc}
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div style={{
        display: 'flex',
        gap: '0.25rem',
        marginTop: '1.25rem',
        backgroundColor: 'var(--bg-secondary)',
        padding: '0.25rem',
        borderRadius: 'var(--radius-md)',
        border: '1px solid var(--border-light)',
        overflowX: 'auto',
        flexWrap: 'wrap'
      }}>
        {TABS.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.3rem',
              padding: '0.4rem 0.65rem',
              borderRadius: 'var(--radius-sm)',
              border: 'none',
              fontSize: '0.725rem',
              fontWeight: activeTab === tab.key ? 800 : 600,
              cursor: 'pointer',
              transition: 'all 0.15s ease',
              backgroundColor: activeTab === tab.key ? '#ffffff' : 'transparent',
              color: activeTab === tab.key ? 'var(--primary)' : 'var(--text-muted)',
              boxShadow: activeTab === tab.key ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
            }}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      {/* TAB: Overview */}
      {activeTab === 'overview' && (
        <div style={{ marginTop: '1.25rem' }}>
          {/* Confidence Meter */}
          <div className="gauge-section" style={{ margin: '0 0 1.25rem 0' }}>
            <CircularConfidenceMeter
              confidence={confidence}
              prediction={result.prediction}
              size={175}
              strokeWidth={15}
            />
          </div>

          {/* 4-Factor Risk Radar */}
          <div className="lab-card-3d" style={{ padding: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.875rem' }}>
              <SlidersHorizontal size={17} color="var(--primary)" />
              <span>Forensic Signal & Consistency Radar</span>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              {[
                { label: 'Sensor Noise Consistency', value: riskRadar.frequency_consistency, color: 'var(--primary)' },
                { label: 'Compression Error Uniformity', value: riskRadar.compression_integrity, color: '#10b981' },
                { label: 'Header & EXIF Integrity', value: riskRadar.metadata_authenticity, color: '#8b5cf6' },
                { label: 'Edge Gradient Continuity', value: riskRadar.edge_gradient_continuity, color: '#f59e0b' },
              ].map((item, idx) => (
                <div key={idx}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', fontWeight: 700, marginBottom: '0.25rem' }}>
                    <span style={{ color: 'var(--text-muted)' }}>{item.label}</span>
                    <span>{item.value ?? 'N/A'}%</span>
                  </div>
                  <div style={{ height: '6px', backgroundColor: 'var(--bg-secondary)', borderRadius: '9999px', overflow: 'hidden' }}>
                    <div style={{ width: `${item.value ?? 0}%`, height: '100%', backgroundColor: item.color, borderRadius: '9999px', transition: 'width 0.6s ease' }} />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Manipulation Analysis */}
          {manipulationAnalysis.manipulation_score !== undefined && (
            <div className="lab-card-3d" style={{ padding: '1.25rem', marginTop: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.875rem' }}>
                <Grid3X3 size={17} color={getManipulationColor()} />
                <span>Manipulation Analysis</span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.75rem' }}>
                <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', textAlign: 'center' }}>
                  <div style={{ fontSize: '0.65rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Risk Level</div>
                  <div style={{ fontSize: '1rem', fontWeight: 900, color: getManipulationColor(), marginTop: '0.2rem' }}>
                    {manipulationAnalysis.manipulation_risk || 'LOW'}
                  </div>
                </div>
                <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', textAlign: 'center' }}>
                  <div style={{ fontSize: '0.65rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Score</div>
                  <div style={{ fontSize: '1rem', fontWeight: 900, color: 'var(--text-heading)', marginTop: '0.2rem' }}>
                    {manipulationAnalysis.manipulation_score}/100
                  </div>
                </div>
                <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', textAlign: 'center' }}>
                  <div style={{ fontSize: '0.65rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Block Anomalies</div>
                  <div style={{ fontSize: '1rem', fontWeight: 900, color: 'var(--text-heading)', marginTop: '0.2rem' }}>
                    {manipulationAnalysis.block_anomaly_count ?? 'N/A'}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Quick Telemetry */}
          <div className="telemetry-grid-3d" style={{ marginTop: '1rem' }}>
            <div className="telemetry-item-3d">
              <div className="telemetry-label">Deep CNN Architecture</div>
              <div className="telemetry-val">EfficientNetV2B0</div>
            </div>
            <div className="telemetry-item-3d">
              <div className="telemetry-label">Decision Boundary</div>
              <div className="telemetry-val">&tau; = 0.50 (Sigmoid)</div>
            </div>
            <div className="telemetry-item-3d">
              <div className="telemetry-label">Inference Latency</div>
              <div className="telemetry-val">{modelInfo.latency_ms || '—'} ms</div>
            </div>
            <div className="telemetry-item-3d">
              <div className="telemetry-label">Audit Timestamp</div>
              <div className="telemetry-val">{formatDate(result.timestamp || result.created_at)}</div>
            </div>
          </div>
        </div>
      )}

      {/* TAB: AI Analysis */}
      {activeTab === 'ai-analysis' && (
        <div style={{ marginTop: '1.25rem' }}>
          <div className="gauge-section" style={{ margin: '0 0 1.25rem 0' }}>
            <CircularConfidenceMeter
              confidence={confidence}
              prediction={result.prediction}
              size={185}
              strokeWidth={15}
            />
          </div>

          <div className="lab-card-3d" style={{ padding: '1.25rem' }}>
            <h4 style={{ fontWeight: 800, fontSize: '0.9375rem', color: 'var(--text-heading)', marginBottom: '0.875rem', marginTop: 0 }}>
              AI Classification Details
            </h4>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.65rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>CNN Raw Probability</div>
                <div style={{ fontWeight: 800, fontSize: '1rem', color: 'var(--text-heading)' }}>
                  {result.cnn_raw_probability !== undefined ? (result.cnn_raw_probability * 100).toFixed(2) + '%' : (rawProb * 100).toFixed(2) + '%'}
                </div>
              </div>
              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.65rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Calibrated Probability</div>
                <div style={{ fontWeight: 800, fontSize: '1rem', color: 'var(--text-heading)' }}>
                  {(rawProb * 100).toFixed(2)}%
                </div>
              </div>
              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.65rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Model Architecture</div>
                <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)' }}>
                  {modelInfo.architecture || 'EfficientNetV2B0'}
                </div>
              </div>
              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontSize: '0.65rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Parameters</div>
                <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)' }}>
                  {modelInfo.parameters || '6,096,721'}
                </div>
              </div>
            </div>

            <div style={{ marginTop: '1rem', padding: '0.75rem', backgroundColor: '#f8fafc', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                <Info size={14} />
                <span>
                  <strong>AI Generation Probability</strong> indicates how likely the model considers this image to be AI-generated. This is a statistical estimate, not absolute proof.
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB: Forensic Analysis */}
      {activeTab === 'forensics' && (
        <div style={{ marginTop: '1.25rem' }}>
          {/* Visual Forensic Suite */}
          <div className="lab-card-3d" style={{ padding: '1.25rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.875rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)' }}>
                <Eye size={17} color="var(--primary)" />
                <span>Multi-Spectrum Forensic Visualization</span>
              </div>

              <div style={{ display: 'flex', gap: '0.25rem', backgroundColor: 'var(--bg-secondary)', padding: '0.2rem', borderRadius: 'var(--radius-sm)', flexWrap: 'wrap' }}>
                {[
                  { key: 'overlay', label: 'Grad-CAM', show: true },
                  { key: 'heatmap', label: 'Saliency', show: true },
                  { key: 'ela', label: 'ELA', show: !!ela.ela_image_base64 },
                  { key: 'noise', label: 'Noise', show: !!noiseResidualMap },
                  { key: 'fft', label: 'FFT', show: !!fftSpectrumMap },
                  { key: 'edges', label: 'Edges', show: !!edgeDetectionMap },
                ].filter(t => t.show).map(tab => (
                  <button
                    key={tab.key}
                    style={{
                      fontSize: '0.675rem',
                      padding: '0.25rem 0.5rem',
                      border: 'none',
                      borderRadius: 'var(--radius-xs)',
                      cursor: 'pointer',
                      fontWeight: activeVisualTab === tab.key ? 800 : 500,
                      background: activeVisualTab === tab.key ? 'var(--primary)' : 'transparent',
                      color: activeVisualTab === tab.key ? '#fff' : 'var(--text-muted)',
                      transition: 'all 0.15s ease',
                    }}
                    onClick={() => setActiveVisualTab(tab.key)}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Viewport */}
            <div style={{ position: 'relative', borderRadius: 'var(--radius-md)', overflow: 'hidden', textAlign: 'center', backgroundColor: '#090d16', border: '1px solid var(--border-color)', minHeight: '200px' }}>
              {activeVisualTab === 'overlay' && gradcam.overlay_image_base64 && (
                <img src={gradcam.overlay_image_base64} alt="Grad-CAM Overlay" style={{ width: '100%', maxHeight: '280px', objectFit: 'contain' }} />
              )}
              {activeVisualTab === 'heatmap' && gradcam.heatmap_image_base64 && (
                <img src={gradcam.heatmap_image_base64} alt="Grad-CAM Raw Heatmap" style={{ width: '100%', maxHeight: '280px', objectFit: 'contain' }} />
              )}
              {activeVisualTab === 'ela' && ela.ela_image_base64 && (
                <img src={ela.ela_image_base64} alt="Error Level Analysis" style={{ width: '100%', maxHeight: '280px', objectFit: 'contain' }} />
              )}
              {activeVisualTab === 'noise' && noiseResidualMap && (
                <img src={noiseResidualMap} alt="Noise Residual Map" style={{ width: '100%', maxHeight: '280px', objectFit: 'contain' }} />
              )}
              {activeVisualTab === 'fft' && fftSpectrumMap && (
                <img src={fftSpectrumMap} alt="FFT Frequency Spectrum" style={{ width: '100%', maxHeight: '280px', objectFit: 'contain' }} />
              )}
              {activeVisualTab === 'edges' && edgeDetectionMap && (
                <img src={edgeDetectionMap} alt="Edge Detection Map" style={{ width: '100%', maxHeight: '280px', objectFit: 'contain' }} />
              )}
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.6rem', fontSize: '0.7rem', color: 'var(--text-muted)' }}>
              <span>
                {activeVisualTab === 'overlay' && "Gradient class activation overlay highlights convolutional decision regions."}
                {activeVisualTab === 'heatmap' && "Thermal gradient activation distribution across the tensor plane."}
                {activeVisualTab === 'ela' && `Error Level Analysis (ELA) identifies compression discrepancy (Score: ${ela.mean_discrepancy_score || 0}).`}
                {activeVisualTab === 'noise' && "High-pass noise residual highlights sensor noise patterns and synthetic uniformity."}
                {activeVisualTab === 'fft' && "Frequency domain spectrum reveals periodic patterns typical of AI generation."}
                {activeVisualTab === 'edges' && "Canny edge detection reveals structural boundaries and texture discontinuities."}
              </span>
              <span style={{ fontWeight: 700, color: 'var(--primary)' }}>224 &times; 224 Tensor</span>
            </div>
          </div>

          {/* Signal Metrics Grid */}
          <div className="lab-card-3d" style={{ padding: '1.25rem', marginTop: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.75rem' }}>
              <Activity size={17} color="var(--primary)" />
              <span>Signal Forensic Metrics</span>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.65rem', fontSize: '0.75rem' }}>
              {[
                { label: 'Laplacian Sharpness', value: signalMetrics.sharpness_laplacian_var, sub: signalMetrics.sharpness_status },
                { label: 'Noise Variance', value: signalMetrics.sensor_noise_variance },
                { label: 'Residual Kurtosis', value: signalMetrics.residual_kurtosis },
                { label: 'Patch Dispersion', value: signalMetrics.patch_dispersion },
                { label: 'HF Energy Ratio', value: signalMetrics.high_frequency_energy },
                { label: 'Edge Density', value: signalMetrics.edge_density },
              ].map((m, i) => (
                <div key={i} style={{ padding: '0.6rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-xs)' }}>
                  <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.65rem', fontWeight: 700 }}>{m.label}</span>
                  <strong>{m.value ?? 'N/A'}</strong>
                  {m.sub && <span style={{ fontSize: '0.6rem', color: 'var(--text-muted)', display: 'block' }}>{m.sub}</span>}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* TAB: Metadata */}
      {activeTab === 'metadata' && (
        <div style={{ marginTop: '1.25rem' }}>
          <div className="lab-card-3d" style={{ padding: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.75rem' }}>
              <Camera size={17} color="var(--primary)" />
              <span>EXIF & Hardware Inspection</span>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.65rem', fontSize: '0.8125rem' }}>
              {[
                { label: 'EXIF Header', value: metaStatus.metadata_available || 'NO' },
                { label: 'Camera Device', value: metaStatus.camera_info_status === 'Available' ? `${metaStatus.camera_make} ${metaStatus.camera_model}` : 'Not Available' },
                { label: 'Editing Software', value: metaStatus.editing_software_status || 'Not Detected' },
                { label: 'Exposure Time', value: metaStatus.exposure_time || 'N/A' },
                { label: 'ISO Speed', value: metaStatus.iso_speed || 'N/A' },
                { label: 'Focal Length', value: metaStatus.focal_length || 'N/A' },
              ].map((item, i) => (
                <div key={i} style={{ padding: '0.65rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-xs)' }}>
                  <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.65rem', fontWeight: 700, textTransform: 'uppercase' }}>{item.label}</span>
                  <strong style={{ fontSize: '0.8125rem', display: 'block', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{item.value}</strong>
                </div>
              ))}
            </div>

            {/* File Info */}
            {forensics.file_info && (
              <div style={{ marginTop: '1rem', padding: '0.875rem', backgroundColor: '#f8fafc', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}>
                <div style={{ fontSize: '0.7rem', fontWeight: 800, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '0.5rem' }}>File Properties</div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem', fontSize: '0.75rem' }}>
                  <div><span style={{ color: 'var(--text-muted)' }}>Format:</span> <strong>{forensics.file_info.format}</strong></div>
                  <div><span style={{ color: 'var(--text-muted)' }}>Dimensions:</span> <strong>{forensics.file_info.dimensions}</strong></div>
                  <div><span style={{ color: 'var(--text-muted)' }}>Size:</span> <strong>{forensics.file_info.file_size_kb} KB</strong></div>
                </div>
              </div>
            )}

            <div style={{ marginTop: '1rem', padding: '0.65rem 0.875rem', backgroundColor: '#f8fafc', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)', fontSize: '0.725rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <Info size={14} />
              Missing EXIF headers are common on web/social platforms due to automatic compression and metadata stripping.
            </div>
          </div>
        </div>
      )}

      {/* TAB: Explainability */}
      {activeTab === 'explainability' && (
        <div style={{ marginTop: '1.25rem' }}>
          <div className="lab-card-3d" style={{ padding: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '1rem' }}>
              <Eye size={17} color="var(--primary)" />
              <span>Grad-CAM Visual Explanation</span>
            </div>

            {gradcam.has_gradcam ? (
              <>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                  {gradcam.overlay_image_base64 && (
                    <div>
                      <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '0.35rem' }}>Overlay</div>
                      <div style={{ borderRadius: 'var(--radius-sm)', overflow: 'hidden', backgroundColor: '#090d16', border: '1px solid var(--border-color)' }}>
                        <img src={gradcam.overlay_image_base64} alt="Grad-CAM Overlay" style={{ width: '100%', objectFit: 'contain' }} />
                      </div>
                    </div>
                  )}
                  {gradcam.heatmap_image_base64 && (
                    <div>
                      <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '0.35rem' }}>Heatmap</div>
                      <div style={{ borderRadius: 'var(--radius-sm)', overflow: 'hidden', backgroundColor: '#090d16', border: '1px solid var(--border-color)' }}>
                        <img src={gradcam.heatmap_image_base64} alt="Grad-CAM Heatmap" style={{ width: '100%', objectFit: 'contain' }} />
                      </div>
                    </div>
                  )}
                </div>

                <div style={{ marginTop: '1rem', padding: '0.75rem', backgroundColor: '#f8fafc', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)', fontSize: '0.775rem', color: 'var(--text-muted)' }}>
                  <strong>How to read:</strong> Warm regions (red/yellow) indicate areas the model focused on most heavily to make its classification decision. Cool regions (blue/purple) had minimal influence.
                </div>
              </>
            ) : (
              <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                Grad-CAM heatmaps were not generated for this analysis.
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB: Integrity */}
      {activeTab === 'integrity' && (
        <div style={{ marginTop: '1.25rem' }}>
          {/* SHA-256 Hash */}
          <div className="lab-card-3d" style={{ padding: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.875rem' }}>
              <Fingerprint size={17} color="var(--primary)" />
              <span>Cryptographic Fingerprint</span>
            </div>

            <div style={{ padding: '0.875rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ overflow: 'hidden' }}>
                <div style={{ fontSize: '0.65rem', fontWeight: 800, color: 'var(--text-muted)', textTransform: 'uppercase' }}>SHA-256 Checksum</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.725rem', color: 'var(--text-heading)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '400px' }}>
                  {sha256}
                </div>
              </div>
              <button
                className="btn-3d btn-3d-secondary"
                style={{ padding: '0.35rem 0.65rem', fontSize: '0.7rem', flexShrink: 0 }}
                onClick={handleCopyHash}
                title="Copy SHA-256 Hash"
              >
                {copiedHash ? <Check size={14} color="#16a34a" /> : <Copy size={14} />}
              </button>
            </div>
          </div>

          {/* Perceptual Hash */}
          {perceptualHash.dhash && (
            <div className="lab-card-3d" style={{ padding: '1.25rem', marginTop: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.75rem' }}>
                <Hash size={17} color="#8b5cf6" />
                <span>Perceptual Hash (dHash)</span>
              </div>
              <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8125rem', color: 'var(--text-heading)', letterSpacing: '0.03em' }}>
                  {perceptualHash.dhash}
                </div>
              </div>
              <div style={{ marginTop: '0.5rem', fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                Perceptual hashes detect visually similar images regardless of resolution or compression changes. Matching hashes indicate near-identical visual content.
              </div>
            </div>
          )}

          {/* Duplicate Detection */}
          {duplicateDetection?.is_duplicate && (
            <div className="lab-card-3d" style={{ padding: '1.25rem', marginTop: '1rem', backgroundColor: '#eff6ff', border: '1px solid #bfdbfe' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontWeight: 800, fontSize: '0.875rem', color: '#1e40af', marginBottom: '0.75rem' }}>
                <Hash size={17} />
                <span>Duplicate Image Detected</span>
              </div>
              <div style={{ fontSize: '0.8125rem', color: '#1e40af' }}>
                This exact image was previously analyzed as <strong>Scan #{duplicateDetection.previous_scan_id}</strong> on {duplicateDetection.previous_date}.
                Previous result: <strong>{duplicateDetection.previous_prediction}</strong> ({duplicateDetection.previous_confidence}% confidence).
              </div>
            </div>
          )}

          <div style={{ marginTop: '1rem', padding: '0.75rem 1rem', backgroundColor: '#f8fafc', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)', fontSize: '0.725rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <Info size={14} />
            A matching hash does not prove an image is real. It confirms the file has not been modified since the hash was computed.
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div style={{ display: 'flex', gap: '0.75rem', marginTop: '1.5rem' }}>
        {result.scan_id && (
          <a
            href={getReportUrl(result.scan_id, 'html')}
            target="_blank"
            rel="noopener noreferrer"
            className="btn-3d btn-3d-secondary"
            style={{ flex: 1, padding: '0.85rem', textAlign: 'center', textDecoration: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem', fontSize: '0.875rem' }}
          >
            <Download size={17} />
            Export Verification Certificate
          </a>
        )}

        {onAnalyzeAgain && (
          <button
            className="btn-3d btn-3d-primary"
            style={{ flex: 1, padding: '0.85rem', fontSize: '0.875rem' }}
            onClick={onAnalyzeAgain}
          >
            <RotateCcw size={17} />
            Analyze Another Image
          </button>
        )}
      </div>

      {/* Safety Disclaimer */}
      <div
        style={{
          marginTop: '1.25rem',
          padding: '0.75rem 1rem',
          borderRadius: 'var(--radius-md)',
          backgroundColor: '#f8fafc',
          border: '1px solid var(--border-light)',
          display: 'flex',
          alignItems: 'center',
          gap: '0.65rem'
        }}
      >
        <Info size={16} color="var(--primary)" style={{ flexShrink: 0 }} />
        <span style={{ fontSize: '0.775rem', color: 'var(--text-muted)' }}>
          <strong>Safety Note:</strong> AI detection is a statistical estimate and may not always be correct. Model confidence is not absolute proof.
        </span>
      </div>
    </div>
  );
}
