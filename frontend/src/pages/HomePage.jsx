import React, { useEffect, useState } from 'react';
import {
  Sparkles,
  Play,
  ShieldCheck,
  Cpu,
  Target,
  Database,
  ArrowRight,
  Upload,
  Layers,
  CheckCircle2,
  Bot,
  Scan,
  Activity,
  FileCheck,
  Lock,
  Search,
  Eye,
  Zap,
  Award
} from 'lucide-react';
import DropZone from '../components/upload/DropZone';
import ThreeScene from '../components/common/ThreeScene';
import { getSampleImages, fetchSampleAsFile } from '../services/api';

const STATS = [
  { k: "6.09M", v: "Model Parameters" },
  { k: "<0.5s", v: "Mean Latency" },
  { k: "EfficientNetV2B0", v: "Deep CNN Core" },
];

export default function HomePage({ onFileSelected, onNavigateToAnalyze, isBackendOnline }) {
  const [samples, setSamples] = useState([]);
  const [loadingSample, setLoadingSample] = useState(null);

  useEffect(() => {
    getSampleImages()
      .then((res) => setSamples(res.samples || []))
      .catch((err) => console.log('Samples loaded offline fallback', err));
  }, []);

  const handleDropzoneFile = (file) => {
    onFileSelected(file);
    onNavigateToAnalyze();
  };

  const handleSelectSample = async (sample) => {
    setLoadingSample(sample.id);
    try {
      const file = await fetchSampleAsFile(sample.url, sample.filename);
      onFileSelected(file);
      onNavigateToAnalyze();
    } catch (err) {
      console.error('Error loading sample:', err);
      alert('Could not load sample image.');
    } finally {
      setLoadingSample(null);
    }
  };

  return (
    <div>
      {/* 1. Executive 3D Hero Section */}
      <section style={{ position: 'relative', marginBottom: '3rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '2rem', alignItems: 'center' }}>
          {/* Left Hero Content */}
          <div>
            <div className="hero-badge-3d">
              <span className="pulse-dot" style={{ width: '6px', height: '6px' }} />
              <span>Multi-Spectral AI & Synthetic Media Forensics</span>
            </div>

            <h1 style={{ fontSize: '2.85rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.035em', lineHeight: 1.1, margin: '0.75rem 0 1.25rem' }}>
              Verify What You See with{' '}
              <span style={{ background: 'linear-gradient(135deg, #1e5fd8, #4f9bff)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                Forensic Certainty.
              </span>
            </h1>

            <p style={{ fontSize: '1.0625rem', color: 'var(--text-muted)', lineHeight: 1.6, maxWidth: '540px', marginBottom: '1.75rem' }}>
              Detect whether an image is <strong>REAL</strong> or <strong>AI-GENERATED</strong> using high-precision <strong>EfficientNetV2B0 Deep Transfer Learning</strong>, Error Level Analysis (ELA), and Grad-CAM interpretability heatmaps.
            </p>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.875rem', marginBottom: '2.5rem' }}>
              <button
                className="btn-3d btn-3d-primary"
                style={{ padding: '0.8rem 1.75rem', fontSize: '0.9375rem' }}
                onClick={onNavigateToAnalyze}
              >
                <Scan size={18} />
                Launch Image Inspector
              </button>
              <button
                className="btn-3d btn-3d-secondary"
                style={{ padding: '0.8rem 1.5rem', fontSize: '0.9375rem' }}
                onClick={() => {
                  const el = document.getElementById('benchmark-samples-section');
                  el?.scrollIntoView({ behavior: 'smooth' });
                }}
              >
                <Zap size={18} />
                Try Benchmark Samples
              </button>
            </div>

            {/* Performance Stats */}
            <dl style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', borderTop: '1px solid var(--border-light)', paddingTop: '1.5rem', maxWidth: '500px' }}>
              {STATS.map((s) => (
                <div key={s.k}>
                  <dt style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', letterSpacing: '-0.02em' }}>{s.k}</dt>
                  <dd style={{ fontSize: '0.6875rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-muted)', marginTop: '0.15rem' }}>{s.v}</dd>
                </div>
              ))}
            </dl>
          </div>

          {/* Right Hero: Real 3D WebGL Canvas & Verified Telemetry */}
          <div style={{ position: 'relative', minHeight: '440px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div style={{ width: '100%', height: '440px', borderRadius: 'var(--radius-xl)', overflow: 'hidden', background: 'radial-gradient(circle at center, rgba(239, 246, 255, 0.6) 0%, rgba(248, 250, 252, 0.2) 70%)' }}>
              <ThreeScene />
            </div>

            {/* Floating 3D Verified Telemetry Badge */}
            <div
              style={{
                position: 'absolute',
                bottom: '15px',
                right: '15px',
                width: '260px',
                background: 'rgba(255, 255, 255, 0.94)',
                backdropFilter: 'blur(16px)',
                WebkitBackdropFilter: 'blur(16px)',
                border: '1px solid rgba(226, 232, 240, 0.9)',
                borderRadius: 'var(--radius-md)',
                padding: '1rem',
                boxShadow: '0 12px 28px rgba(15, 23, 42, 0.08), inset 0 1px 0 rgba(255, 255, 255, 1)',
                pointerEvents: 'none',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem' }}>
                <span style={{ fontSize: '0.6875rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-muted)' }}>Forensic Engine</span>
                <span style={{ background: 'var(--real-bg)', color: 'var(--real-color)', fontSize: '0.6875rem', fontWeight: 800, padding: '0.15rem 0.5rem', borderRadius: 'var(--radius-full)', border: '1px solid var(--real-border)' }}>
                  Active v2.0
                </span>
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', lineHeight: '1.6' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Architecture:</span> <strong style={{ color: 'var(--text-heading)' }}>EfficientNetV2B0</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Parameters:</span> <strong style={{ color: 'var(--text-heading)' }}>6.09 Million</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Input Tensor:</span> <strong style={{ color: 'var(--text-heading)' }}>224&times;224&times;3 RGB</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Forensics:</span> <strong style={{ color: 'var(--primary)' }}>Grad-CAM + ELA</strong>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. Interactive Ingestion Dropzone */}
      <section style={{ margin: '3.5rem 0' }}>
        <div className="lab-card-3d" style={{ maxWidth: '860px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
            <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.35rem' }}>
              Upload Image for Authenticity Inspection
            </h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
              Inspect digital photos, agricultural captures, or web media for synthetic generative markers.
            </p>
          </div>

          <DropZone onFileSelected={handleDropzoneFile} />
        </div>
      </section>

      {/* 3. One-Click Curated Benchmark Samples Gallery */}
      {samples.length > 0 && (
        <section id="benchmark-samples-section" style={{ margin: '4rem 0' }}>
          <div className="lab-card-3d" style={{ padding: '2rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                  <Zap size={15} />
                  <span>Instant Verification Test Bench</span>
                </div>
                <h3 style={{ fontSize: '1.45rem', fontWeight: 900, color: 'var(--text-heading)', margin: '0.25rem 0 0' }}>
                  Curated Evaluation Benchmarks
                </h3>
              </div>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.8125rem', margin: 0 }}>
                Click any benchmark image to evaluate instantly without manual file searching.
              </p>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '1rem' }}>
              {samples.map((sample) => (
                <div
                  key={sample.id}
                  onClick={() => handleSelectSample(sample)}
                  style={{
                    borderRadius: 'var(--radius-md)',
                    border: '1px solid var(--border-light)',
                    backgroundColor: 'var(--bg-subtle)',
                    padding: '0.75rem',
                    cursor: 'pointer',
                    transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
                    position: 'relative',
                    overflow: 'hidden',
                  }}
                  className="benchmark-card-hover"
                >
                  <div style={{ height: '110px', borderRadius: 'var(--radius-sm)', overflow: 'hidden', marginBottom: '0.6rem', backgroundColor: '#e2e8f0', position: 'relative' }}>
                    <img
                      src={`http://127.0.0.1:5000${sample.url}`}
                      alt={sample.title}
                      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                      onError={(e) => { e.target.src = sample.url; }}
                    />
                    <div style={{ position: 'absolute', top: '5px', right: '5px' }}>
                      <span
                        style={{
                          fontSize: '0.65rem',
                          fontWeight: 800,
                          padding: '0.15rem 0.45rem',
                          borderRadius: 'var(--radius-full)',
                          backgroundColor: sample.type === 'REAL' ? 'rgba(22, 163, 74, 0.9)' : 'rgba(124, 58, 237, 0.9)',
                          color: '#ffffff',
                          backdropFilter: 'blur(4px)',
                        }}
                      >
                        {sample.type === 'REAL' ? 'REAL' : 'AI'}
                      </span>
                    </div>
                  </div>

                  <div style={{ fontSize: '0.8125rem', fontWeight: 700, color: 'var(--text-heading)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {sample.title}
                  </div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'flex', justifyContent: 'space-between', marginTop: '0.2rem' }}>
                    <span>{sample.category}</span>
                    <span style={{ color: 'var(--primary)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '2px' }}>
                      Test <ArrowRight size={10} />
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* 4. Executive 4-Pillar Security & Forensics Features */}
      <section style={{ margin: '4rem 0' }}>
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <h2 style={{ fontSize: '1.85rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.02em' }}>
            Multi-Spectrum Digital Forensics Standards
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', maxWidth: '560px', margin: '0.35rem auto 0' }}>
            Combines deep convolutional spatial representations with classical signal processing for tamper-proof detection.
          </p>
        </div>

        <div className="features-grid-3d">
          <div className="feature-card-3d">
            <div className="feature-icon-box-3d blue">
              <Cpu size={24} />
            </div>
            <h3 className="feature-title-3d">EfficientNetV2B0 CNN</h3>
            <p className="feature-text-3d">
              Utilizes progressive neural scaling with Fused-MBConv layers for high-precision detection of generative synthesis artifacts.
            </p>
          </div>

          <div className="feature-card-3d">
            <div className="feature-icon-box-3d purple">
              <Eye size={24} />
            </div>
            <h3 className="feature-title-3d">Grad-CAM Saliency</h3>
            <p className="feature-text-3d">
              Extracts high-resolution gradient heatmaps from upper convolutional filters, visualizing the exact visual regions driving the decision.
            </p>
          </div>

          <div className="feature-card-3d">
            <div className="feature-icon-box-3d green">
              <Activity size={24} />
            </div>
            <h3 className="feature-title-3d">Error Level Analysis (ELA)</h3>
            <p className="feature-text-3d">
              Recompresses image matrix at 95% JPEG quality to highlight non-uniform compression quantization inconsistencies in synthetic media.
            </p>
          </div>

          <div className="feature-card-3d">
            <div className="feature-icon-box-3d blue" style={{ background: 'linear-gradient(135deg, #f0fdf4, #dcfce7)', color: '#16a34a' }}>
              <Award size={24} />
            </div>
            <h3 className="feature-title-3d">Audit Certificates</h3>
            <p className="feature-text-3d">
              Generates printable formal verification certificates with SHA-256 cryptographic hashes and mathematical risk radar breakdowns.
            </p>
          </div>
        </div>
      </section>

      {/* 5. 5-Stage Verification Pipeline */}
      <section id="how-it-works-section" className="pipeline-container-3d">
        <div className="lab-card-3d" style={{ padding: '2.5rem 2rem' }}>
          <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 800, color: 'var(--primary)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '0.25rem' }}>
              System Architecture
            </div>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-heading)' }}>
              End-to-End Verification Pipeline
            </h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '580px', margin: '0.35rem auto 0' }}>
              Every submitted media file passes through five calibrated inspection checkpoints.
            </p>
          </div>

          <div className="pipeline-steps-wrapper">
            <div className="step-card-3d">
              <div className="step-badge-num">1</div>
              <h4 className="step-title-3d">Input Ingestion</h4>
              <p className="step-desc-3d">PNG, JPG, WEBP validated and normalized to [1, 224, 224, 3] RGB tensor.</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">2</div>
              <h4 className="step-title-3d">Feature Extraction</h4>
              <p className="step-desc-3d">EfficientNetV2B0 extracts multi-scale convolutional texture representations.</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">3</div>
              <h4 className="step-title-3d">Signal Forensics</h4>
              <p className="step-desc-3d">Computes 95% ELA residue, Laplacian blur variance, and EXIF integrity.</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">4</div>
              <h4 className="step-title-3d">Calibrated Decision</h4>
              <p className="step-desc-3d">Sigmoid activation with 3-tier confidence classification (High, Moderate, Uncertain).</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">5</div>
              <h4 className="step-title-3d">Audit & Certificate</h4>
              <p className="step-desc-3d">SHA-256 fingerprint saved to SQLite and formal PDF/HTML certificate issued.</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
