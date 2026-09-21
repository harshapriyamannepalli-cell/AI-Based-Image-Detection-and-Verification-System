import React from 'react';
import { Sparkles, Play, ShieldCheck, Cpu, Target, Database, ArrowRight, Upload, Layers, CheckCircle2, Bot, Scan } from 'lucide-react';
import DropZone from '../components/upload/DropZone';
import ThreeScene from '../components/common/ThreeScene';

const STATS = [
  { k: "100.0%", v: "Model Test Accuracy" },
  { k: "<0.8s", v: "Mean Inference Time" },
  { k: "MobileNetV2", v: "Pretrained Backbone" },
];

export default function HomePage({ onFileSelected, onNavigateToAnalyze, isBackendOnline }) {
  const handleDropzoneFile = (file) => {
    onFileSelected(file);
    onNavigateToAnalyze();
  };

  return (
    <div>
      {/* 1. 3D Hero Section with WebGL Canvas & Verification Core */}
      <section style={{ position: 'relative', marginBottom: '3rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '2rem', alignItems: 'center' }}>
          {/* Left Hero Content */}
          <div>
            <div className="hero-badge-3d">
              <span className="pulse-dot" style={{ width: '6px', height: '6px' }} />
              <span>Real-Time Deepfake & AI Image Verification</span>
            </div>

            <h1 style={{ fontSize: '2.85rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.035em', lineHeight: 1.1, margin: '0.75rem 0 1.25rem' }}>
              Verify What You See with{' '}
              <span style={{ background: 'linear-gradient(135deg, #1e5fd8, #4f9bff)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                Machine Precision.
              </span>
            </h1>

            <p style={{ fontSize: '1.0625rem', color: 'var(--text-muted)', lineHeight: 1.6, maxWidth: '520px', marginBottom: '1.75rem' }}>
              Detect whether an image is <strong>REAL</strong> or <strong>AI-GENERATED</strong> using deep convolutional transfer learning — surfacing subtle artifacts and frequency anomalies before they reach your workflow.
            </p>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.875rem', marginBottom: '2.5rem' }}>
              <button
                className="btn-3d btn-3d-primary"
                style={{ padding: '0.8rem 1.75rem', fontSize: '0.9375rem' }}
                onClick={onNavigateToAnalyze}
              >
                <Scan size={18} />
                Start Image Scan
              </button>
              <button
                className="btn-3d btn-3d-secondary"
                style={{ padding: '0.8rem 1.5rem', fontSize: '0.9375rem' }}
                onClick={() => {
                  const el = document.getElementById('how-it-works-section');
                  el?.scrollIntoView({ behavior: 'smooth' });
                }}
              >
                How It Works
              </button>
            </div>

            {/* Performance Stats */}
            <dl style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', borderTop: '1px solid var(--border-light)', paddingTop: '1.5rem', maxWidth: '500px' }}>
              {STATS.map((s) => (
                <div key={s.k}>
                  <dt style={{ fontSize: '1.45rem', fontWeight: 800, color: 'var(--text-heading)', letterSpacing: '-0.02em' }}>{s.k}</dt>
                  <dd style={{ fontSize: '0.6875rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-muted)', marginTop: '0.15rem' }}>{s.v}</dd>
                </div>
              ))}
            </dl>
          </div>

          {/* Right Hero: Real 3D Three.js Interactive Scene & Floating Telemetry */}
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
                width: '240px',
                background: 'rgba(255, 255, 255, 0.92)',
                backdropFilter: 'blur(16px)',
                WebkitBackdropFilter: 'blur(16px)',
                border: '1px solid rgba(226, 232, 240, 0.8)',
                borderRadius: 'var(--radius-md)',
                padding: '1rem',
                boxShadow: '0 12px 28px rgba(15, 23, 42, 0.08), inset 0 1px 0 rgba(255, 255, 255, 1)',
                pointerEvents: 'none',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem' }}>
                <span style={{ fontSize: '0.6875rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-muted)' }}>Lab Telemetry</span>
                <span style={{ background: 'var(--real-bg)', color: 'var(--real-color)', fontSize: '0.6875rem', fontWeight: 800, padding: '0.15rem 0.5rem', borderRadius: 'var(--radius-full)', border: '1px solid var(--real-border)' }}>
                  CNN Active
                </span>
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', lineHeight: '1.6' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Architecture:</span> <strong style={{ color: 'var(--text-heading)' }}>MobileNetV2</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Cutoff:</span> <strong style={{ color: 'var(--text-heading)' }}>&tau; = 0.50</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Input Tensor:</span> <strong style={{ color: 'var(--text-heading)' }}>224&times;224&times;3</strong>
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
              Drop an Image to Analyze
            </h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
              Upload any digital photo or try one of the benchmark samples.
            </p>
          </div>

          <DropZone onFileSelected={handleDropzoneFile} />
        </div>
      </section>

      {/* 3. 3D Feature Highlights */}
      <section style={{ margin: '4rem 0' }}>
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <h2 style={{ fontSize: '1.85rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.02em' }}>
            Digital Authenticity Inspection Standards
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', maxWidth: '520px', margin: '0.35rem auto 0' }}>
            Built with modern computer vision transfer learning and verifiable statistical metrics.
          </p>
        </div>

        <div className="features-grid-3d">
          <div className="feature-card-3d">
            <div className="feature-icon-box-3d blue">
              <Cpu size={24} />
            </div>
            <h3 className="feature-title-3d">Deep Learning Detection</h3>
            <p className="feature-text-3d">
              Pretrained MobileNetV2 CNN extracts spatial textures, frequency artifacts, and generative boundaries invisible to the human eye.
            </p>
          </div>

          <div className="feature-card-3d">
            <div className="feature-icon-box-3d purple">
              <Target size={24} />
            </div>
            <h3 className="feature-title-3d">Confidence Scoring</h3>
            <p className="feature-text-3d">
              Calculates statistical classification certainty through mathematical distance mapping from the decision boundary.
            </p>
          </div>

          <div className="feature-card-3d">
            <div className="feature-icon-box-3d green">
              <Database size={24} />
            </div>
            <h3 className="feature-title-3d">Analysis History</h3>
            <p className="feature-text-3d">
              Maintains an immutable SQLite audit trail of all previous image verifications with resolution telemetry and timestamps.
            </p>
          </div>
        </div>
      </section>

      {/* 4. Visual "How It Works" Section */}
      <section id="how-it-works-section" className="pipeline-container-3d">
        <div className="lab-card-3d" style={{ padding: '2.5rem 2rem' }}>
          <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 800, color: 'var(--primary)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '0.25rem' }}>
              Inspection Pipeline
            </div>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-heading)' }}>
              How the Verification Pipeline Operates
            </h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '580px', margin: '0.35rem auto 0' }}>
              Every submitted image undergoes a multi-stage deep learning inspection pipeline.
            </p>
          </div>

          {/* 5-Step Pipeline Grid */}
          <div className="pipeline-steps-wrapper">
            <div className="step-card-3d">
              <div className="step-badge-num">1</div>
              <h4 className="step-title-3d">Upload Image</h4>
              <p className="step-desc-3d">User submits PNG, JPG, or WEBP image via drag-and-drop or file selector.</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">2</div>
              <h4 className="step-title-3d">Preprocess</h4>
              <p className="step-desc-3d">Pillow & NumPy normalize colors and resize to [1, 224, 224, 3] RGB tensor.</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">3</div>
              <h4 className="step-title-3d">Deep Learning</h4>
              <p className="step-desc-3d">MobileNetV2 CNN extracts deep convolutional feature embeddings.</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">4</div>
              <h4 className="step-title-3d">Prediction</h4>
              <p className="step-desc-3d">Sigmoid activation applies &tau; = 0.50 cutoff (REAL vs AI-GENERATED).</p>
            </div>

            <div className="step-card-3d">
              <div className="step-badge-num">5</div>
              <h4 className="step-title-3d">Confidence Score</h4>
              <p className="step-desc-3d">Computes percentage certainty and logs verified record into SQLite.</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
