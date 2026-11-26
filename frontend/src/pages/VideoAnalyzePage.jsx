import React, { useState } from 'react';
import {
  Video,
  Play,
  RotateCcw,
  AlertCircle,
  Loader2,
  CheckCircle2,
  Bot,
  AlertTriangle,
  Clock,
  Film,
  Eye,
  ShieldCheck,
  Sparkles,
  Layers,
  X,
  Cpu,
  Info
} from 'lucide-react';
import { predictVideo } from '../services/api';

export default function VideoAnalyzePage({ isBackendOnline, onScanCompleted }) {
  const [videoFile, setVideoFile] = useState(null);
  const [videoPreviewUrl, setVideoPreviewUrl] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [activeFrameModal, setActiveFrameModal] = useState(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setVideoFile(file);
      if (videoPreviewUrl) URL.revokeObjectURL(videoPreviewUrl);
      setVideoPreviewUrl(URL.createObjectURL(file));
      setResult(null);
      setError(null);
    }
  };

  const handleReset = () => {
    setVideoFile(null);
    if (videoPreviewUrl) URL.revokeObjectURL(videoPreviewUrl);
    setVideoPreviewUrl(null);
    setResult(null);
    setError(null);
    setActiveFrameModal(null);
  };

  const handleAnalyze = async () => {
    if (!videoFile) return;
    setIsAnalyzing(true);
    setError(null);

    try {
      const data = await predictVideo(videoFile);
      setResult(data);
      if (onScanCompleted) {
        onScanCompleted();
      }
    } catch (err) {
      setError(err.message || 'Failed to analyze video stream.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div>
      {/* Workspace Header */}
      <div style={{ marginBottom: '1.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.8125rem', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.25rem' }}>
          <Video size={16} />
          <span>Video Forensics Workspace</span>
        </div>
        <h1 style={{ fontSize: '2.15rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.035em', margin: 0 }}>
          Video Stream & Deepfake AI Detection
        </h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', marginTop: '0.35rem' }}>
          High-throughput keyframe extraction and temporal synthesis evaluation powered by <strong>EfficientNetV2B0 Deep Transfer Learning</strong>.
        </p>
      </div>

      {/* Active Engine Card */}
      <div className="lab-card-3d" style={{ marginBottom: '1.75rem', padding: '1.25rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div className="feature-icon-box-3d blue" style={{ width: '40px', height: '40px', margin: 0 }}>
              <Cpu size={20} />
            </div>
            <div>
              <div style={{ fontWeight: 800, fontSize: '0.9375rem', color: 'var(--text-heading)' }}>
                Active Deep CNN Core: EfficientNetV2B0
              </div>
              <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
                6.09M Parameters &bull; Fused-MBConv Saliency &bull; 224&times;224 Keyframe Geometry
              </div>
            </div>
          </div>

          <span style={{ fontSize: '0.75rem', fontWeight: 800, color: '#16a34a', backgroundColor: '#dcfce7', padding: '0.3rem 0.75rem', borderRadius: '9999px', border: '1px solid rgba(22, 163, 74, 0.3)' }}>
            Deepfake Engine Active
          </span>
        </div>
      </div>

      {/* Main Workspace Layout */}
      {videoFile ? (
        <div className="workspace-grid">
          {/* Left Column: Video Preview */}
          <div>
            <div className="lab-card-3d" style={{ padding: '1.25rem' }}>
              <div style={{ fontWeight: 800, fontSize: '0.9375rem', color: 'var(--text-heading)', marginBottom: '0.75rem' }}>
                Uploaded Video Source
              </div>

              <div style={{ borderRadius: 'var(--radius-sm)', overflow: 'hidden', backgroundColor: '#000', maxHeight: '280px', textAlign: 'center' }}>
                <video
                  src={videoPreviewUrl}
                  controls
                  style={{ width: '100%', maxHeight: '280px', objectFit: 'contain' }}
                />
              </div>

              <div style={{ marginTop: '0.75rem', fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
                <strong>File:</strong> {videoFile.name} &bull; {(videoFile.size / (1024 * 1024)).toFixed(2)} MB
              </div>

              <div style={{ marginTop: '1rem', display: 'flex', gap: '0.5rem' }}>
                {!result && (
                  <button
                    className="btn-3d btn-3d-primary"
                    style={{ flex: 1, padding: '0.75rem' }}
                    onClick={handleAnalyze}
                    disabled={isAnalyzing || !isBackendOnline}
                  >
                    {isAnalyzing ? (
                      <>
                        <Loader2 size={18} className="spin" />
                        Analyzing Keyframes...
                      </>
                    ) : (
                      <>
                        <Play size={18} />
                        Run Video Analysis
                      </>
                    )}
                  </button>
                )}

                <button
                  className="btn-3d btn-3d-secondary"
                  style={{ padding: '0.75rem' }}
                  onClick={handleReset}
                  disabled={isAnalyzing}
                >
                  <RotateCcw size={16} />
                </button>
              </div>
            </div>
          </div>

          {/* Right Column: Results */}
          <div>
            {isAnalyzing && (
              <div className="lab-card-3d" style={{ textAlign: 'center', padding: '4rem 2rem' }}>
                <Loader2 size={48} className="spin" color="var(--primary)" style={{ margin: '0 auto 1.5rem' }} />
                <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.5rem' }}>
                  Extracting & Evaluating Keyframes
                </h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '380px', margin: '0 auto' }}>
                  Sampling frames, computing EfficientNetV2B0 convolutional activations, and compiling temporal deepfake probability vectors...
                </p>
              </div>
            )}

            {error && (
              <div
                style={{
                  backgroundColor: 'var(--danger-bg)',
                  border: '1px solid var(--danger-border)',
                  borderRadius: 'var(--radius-md)',
                  padding: '1.25rem',
                  color: 'var(--danger-color)',
                  fontSize: '0.875rem',
                }}
              >
                <AlertCircle size={20} style={{ marginBottom: '0.5rem' }} />
                <div><strong>Video Error:</strong> {error}</div>
              </div>
            )}

            {!isAnalyzing && result && (
              <div>
                {/* Verdict Card */}
                <div className={`result-box-3d ${result.overall_verdict === 'REAL' ? 'real' : 'ai'}`}>
                  <div className="verdict-header">
                    <div>
                      <div style={{ fontSize: '0.75rem', fontWeight: 800, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                        Video Stream Authenticity Verdict
                      </div>
                      <div className={`verdict-badge-3d ${result.overall_verdict === 'REAL' ? 'real' : 'ai'}`}>
                        {result.overall_verdict === 'REAL' ? <CheckCircle2 size={24} /> : <Bot size={24} />}
                        <span>{result.verdict_badge}</span>
                      </div>
                    </div>

                    <div style={{ textAlign: 'right' }}>
                      <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                        Mean Confidence
                      </div>
                      <div style={{ fontSize: '2.25rem', fontWeight: 900, color: result.overall_verdict === 'REAL' ? 'var(--real-color)' : 'var(--ai-color)' }}>
                        {result.average_confidence}%
                      </div>
                    </div>
                  </div>

                  {/* Frame Breakdown Metrics */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '0.75rem', marginTop: '1.25rem' }}>
                    <div style={{ padding: '0.75rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                      <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Frames Analyzed</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 900, color: 'var(--text-heading)' }}>
                        {result.video_metadata?.frames_analyzed || 0}
                      </div>
                    </div>

                    <div style={{ padding: '0.75rem', backgroundColor: 'rgba(22, 163, 74, 0.08)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(22, 163, 74, 0.2)' }}>
                      <div style={{ fontSize: '0.7rem', fontWeight: 700, color: '#16a34a', textTransform: 'uppercase' }}>Real Frames</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 900, color: '#16a34a' }}>
                        {result.frame_breakdown?.real_percentage}% ({result.frame_breakdown?.real_frames_count})
                      </div>
                    </div>

                    <div style={{ padding: '0.75rem', backgroundColor: 'rgba(220, 38, 38, 0.08)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(220, 38, 38, 0.2)' }}>
                      <div style={{ fontSize: '0.7rem', fontWeight: 700, color: '#dc2626', textTransform: 'uppercase' }}>AI Synthesized</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 900, color: '#dc2626' }}>
                        {result.frame_breakdown?.ai_percentage}% ({result.frame_breakdown?.ai_frames_count})
                      </div>
                    </div>
                  </div>

                  {/* Top Suspicious Frames */}
                  {result.top_suspicious_frames && result.top_suspicious_frames.length > 0 && (
                    <div style={{ marginTop: '1.5rem' }}>
                      <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                        <AlertTriangle size={16} color="#dc2626" />
                        <span>Top Suspicious Keyframes with Grad-CAM (Click to Inspect)</span>
                      </div>

                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '0.75rem' }}>
                        {result.top_suspicious_frames.map((frame, fIdx) => (
                          <div
                            key={fIdx}
                            style={{
                              border: '1px solid var(--border-color)',
                              borderRadius: 'var(--radius-sm)',
                              overflow: 'hidden',
                              backgroundColor: 'var(--bg-secondary)',
                              cursor: 'pointer',
                              transition: 'transform 0.15s'
                            }}
                            onClick={() => setActiveFrameModal(frame)}
                          >
                            <img
                              src={frame.gradcam_overlay || frame.thumbnail_base64}
                              alt={`Suspicious frame ${frame.frame_number}`}
                              style={{ width: '100%', height: '85px', objectFit: 'cover' }}
                            />
                            <div style={{ padding: '0.4rem', fontSize: '0.7rem' }}>
                              <div style={{ fontWeight: 800, color: '#dc2626' }}>{frame.confidence_score}% AI</div>
                              <div style={{ color: 'var(--text-muted)' }}>{frame.timestamp_label}</div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Frame Timeline Grid */}
                  {result.timeline && result.timeline.length > 0 && (
                    <div style={{ marginTop: '1.5rem' }}>
                      <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--text-heading)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                        <Clock size={16} color="var(--primary)" />
                        <span>Temporal Keyframe Scrubber ({result.timeline.length} Frames sampled)</span>
                      </div>

                      <div style={{ display: 'flex', gap: '0.5rem', overflowX: 'auto', paddingBottom: '0.5rem' }}>
                        {result.timeline.map((f, i) => (
                          <div
                            key={i}
                            style={{
                              minWidth: '70px',
                              textAlign: 'center',
                              border: `1px solid ${f.prediction === 'REAL' ? 'rgba(22, 163, 74, 0.3)' : 'rgba(220, 38, 38, 0.3)'}`,
                              borderRadius: 'var(--radius-xs)',
                              padding: '0.35rem',
                              backgroundColor: f.prediction === 'REAL' ? 'rgba(22, 163, 74, 0.05)' : 'rgba(220, 38, 38, 0.05)',
                              cursor: 'pointer'
                            }}
                            onClick={() => setActiveFrameModal(f)}
                          >
                            <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>{f.timestamp_label}</div>
                            <div style={{ fontSize: '0.75rem', fontWeight: 800, color: f.prediction === 'REAL' ? '#16a34a' : '#dc2626' }}>
                              {f.prediction === 'REAL' ? 'REAL' : 'AI'}
                            </div>
                            <div style={{ fontSize: '0.65rem', fontWeight: 700 }}>{f.confidence_score}%</div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  <div style={{ marginTop: '1.5rem' }}>
                    <button className="btn-3d btn-3d-secondary" style={{ width: '100%', padding: '0.75rem' }} onClick={handleReset}>
                      <RotateCcw size={16} />
                      Analyze Another Video
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Video Upload Dropzone */
        <div className="lab-card-3d" style={{ maxWidth: '800px', margin: '0 auto', textAlign: 'center', padding: '3rem 2rem' }}>
          <div className="feature-icon-box-3d blue" style={{ margin: '0 auto 1.25rem' }}>
            <Film size={28} />
          </div>
          <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.5rem' }}>
            Upload Video for Frame-by-Frame AI Detection
          </h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '420px', margin: '0 auto 1.5rem' }}>
            Supports MP4, MOV, AVI, and WEBM formats up to 16MB for automated keyframe deepfake evaluation.
          </p>

          <label className="btn-3d btn-3d-primary" style={{ display: 'inline-flex', padding: '0.875rem 2rem', cursor: 'pointer' }}>
            <Video size={18} />
            <span>Select Video File</span>
            <input
              type="file"
              accept="video/mp4,video/quicktime,video/x-msvideo,video/webm"
              style={{ display: 'none' }}
              onChange={handleFileChange}
            />
          </label>

          {/* Safety & Transparency Notice */}
          <div
            style={{
              marginTop: '1.75rem',
              padding: '0.875rem 1.25rem',
              backgroundColor: '#f8fafc',
              border: '1px solid var(--border-light)',
              borderRadius: 'var(--radius-md)',
              display: 'flex',
              alignItems: 'center',
              gap: '0.65rem',
              textAlign: 'left'
            }}
          >
            <Info size={18} color="var(--primary)" style={{ flexShrink: 0 }} />
            <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
              <strong>Community Notice:</strong> AI detection is an estimate and may not always be correct.
            </span>
          </div>
        </div>
      )}

      {/* Frame Inspection Modal */}
      {activeFrameModal && (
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
          onClick={() => setActiveFrameModal(null)}
        >
          <div
            className="lab-card-3d"
            style={{ maxWidth: '640px', width: '100%', padding: '1.5rem', position: 'relative' }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Eye size={18} color="var(--primary)" />
                <h3 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 800 }}>
                  Keyframe #{activeFrameModal.frame_number} Inspection ({activeFrameModal.timestamp_label})
                </h3>
              </div>
              <button
                onClick={() => setActiveFrameModal(null)}
                style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}
              >
                <X size={20} />
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.35rem' }}>Original Frame</div>
                <img
                  src={activeFrameModal.thumbnail_base64}
                  alt="Original keyframe"
                  style={{ width: '100%', height: '170px', objectFit: 'cover', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}
                />
              </div>

              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.35rem' }}>Grad-CAM Saliency Overlay</div>
                {activeFrameModal.gradcam_overlay ? (
                  <img
                    src={activeFrameModal.gradcam_overlay}
                    alt="Grad-cam overlay"
                    style={{ width: '100%', height: '170px', objectFit: 'cover', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-light)' }}
                  />
                ) : (
                  <div style={{ height: '170px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#f1f5f9', borderRadius: 'var(--radius-sm)', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    No Saliency Map
                  </div>
                )}
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', backgroundColor: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: 'var(--radius-md)' }}>
              <div>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Frame Prediction:</span>
                <div style={{ fontSize: '1rem', fontWeight: 900, color: activeFrameModal.prediction === 'REAL' ? '#16a34a' : '#dc2626' }}>
                  {activeFrameModal.prediction}
                </div>
              </div>
              <div>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', fontWeight: 700 }}>Confidence Score:</span>
                <div style={{ fontSize: '1rem', fontWeight: 900, color: 'var(--text-heading)' }}>
                  {activeFrameModal.confidence_score}%
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
