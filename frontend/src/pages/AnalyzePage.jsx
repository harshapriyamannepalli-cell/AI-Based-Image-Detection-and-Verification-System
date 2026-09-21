import React, { useState } from 'react';
import { Play, RotateCcw, AlertCircle, Loader2, Sparkles, Scan, FileQuestion, ArrowLeft } from 'lucide-react';
import DropZone from '../components/upload/DropZone';
import ImagePreview from '../components/upload/ImagePreview';
import ResultCard from '../components/results/ResultCard';
import { predictImage } from '../services/api';

export default function AnalyzePage({
  selectedFile,
  previewUrl,
  onFileSelected,
  onClearFile,
  isBackendOnline,
  onScanCompleted,
}) {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    setIsAnalyzing(true);
    setError(null);

    try {
      const data = await predictImage(selectedFile);
      setResult(data);
      if (onScanCompleted) {
        onScanCompleted();
      }
    } catch (err) {
      setError(err.message || 'Failed to analyze image. Please ensure the backend server is running on port 5000.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
    onClearFile();
  };

  return (
    <div>
      {/* Workspace Header */}
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.8125rem', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.25rem' }}>
          <Scan size={16} />
          <span>Verification Workspace</span>
        </div>
        <h1 style={{ fontSize: '2rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.03em', margin: 0 }}>
          Image Authenticity Analysis
        </h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', marginTop: '0.25rem' }}>
          Execute deep convolutional feature inspection to detect AI synthesis artifacts and compute classification certainty.
        </p>
      </div>

      {/* Backend Offline Banner */}
      {!isBackendOnline && (
        <div
          style={{
            backgroundColor: 'var(--danger-bg)',
            border: '1px solid var(--danger-border)',
            borderRadius: 'var(--radius-md)',
            padding: '0.875rem 1.25rem',
            marginBottom: '1.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.75rem',
            color: 'var(--danger-color)',
            fontSize: '0.875rem',
            boxShadow: 'var(--shadow-3d-xs)',
          }}
        >
          <AlertCircle size={18} />
          <div>
            <strong>Backend Offline:</strong> Flask API is not reachable on port 5000. Please start backend with <code>python app.py</code>.
          </div>
        </div>
      )}

      {/* Main 2-Column Dedicated Workspace */}
      {selectedFile && previewUrl ? (
        <div className="workspace-grid">
          {/* Left Column: Uploaded Image Preview & Metadata */}
          <div>
            <ImagePreview
              file={selectedFile}
              previewUrl={previewUrl}
              onReplace={handleReset}
              isAnalyzing={isAnalyzing}
            />

            {!result && (
              <div style={{ marginTop: '1.25rem' }}>
                <button
                  className="btn-3d btn-3d-primary"
                  style={{ width: '100%', padding: '0.875rem', fontSize: '1rem' }}
                  onClick={handleAnalyze}
                  disabled={isAnalyzing || !isBackendOnline}
                >
                  {isAnalyzing ? (
                    <>
                      <Loader2 size={20} className="spin" />
                      Analyzing with MobileNetV2...
                    </>
                  ) : (
                    <>
                      <Play size={20} />
                      Run Authenticity Analysis
                    </>
                  )}
                </button>
              </div>
            )}
          </div>

          {/* Right Column: Live Prediction Results or Ready State */}
          <div>
            {isAnalyzing && (
              <div className="lab-card-3d" style={{ textAlign: 'center', padding: '4rem 2rem' }}>
                <Loader2 size={48} className="spin" color="var(--primary)" style={{ margin: '0 auto 1.5rem' }} />
                <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.5rem' }}>
                  Extracting Deep CNN Feature Tensors
                </h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '380px', margin: '0 auto' }}>
                  Evaluating spatial boundaries, frequency artifacts, and Sigmoid classification probabilities...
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
                  display: 'flex',
                  alignItems: 'flex-start',
                  gap: '0.75rem',
                  boxShadow: 'var(--shadow-3d-xs)',
                }}
              >
                <AlertCircle size={20} style={{ flexShrink: 0, marginTop: '2px' }} />
                <div>
                  <strong>Analysis Error:</strong> {error}
                  <div style={{ marginTop: '0.75rem' }}>
                    <button className="btn-3d btn-3d-secondary" style={{ fontSize: '0.75rem', padding: '0.35rem 0.75rem' }} onClick={handleAnalyze}>
                      Retry Analysis
                    </button>
                  </div>
                </div>
              </div>
            )}

            {!isAnalyzing && result && (
              <ResultCard result={result} onAnalyzeAgain={handleReset} />
            )}

            {!isAnalyzing && !result && !error && (
              <div className="lab-card-3d" style={{ textAlign: 'center', padding: '3.5rem 2rem' }}>
                <div className="feature-icon-box-3d blue" style={{ margin: '0 auto 1.25rem' }}>
                  <Sparkles size={24} />
                </div>
                <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.5rem' }}>
                  Image Ready for Verification
                </h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '360px', margin: '0 auto 1.5rem', lineHeight: '1.6' }}>
                  Click <strong>"Run Authenticity Analysis"</strong> to execute inference through the trained CNN model.
                </p>
                <button
                  className="btn-3d btn-3d-primary"
                  onClick={handleAnalyze}
                  disabled={!isBackendOnline}
                >
                  <Play size={18} />
                  Analyze Image
                </button>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* Empty State: Prompt User to Select Image */
        <div className="lab-card-3d" style={{ maxWidth: '800px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.25rem' }}>
              Select an Image to Begin Verification
            </h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
              Drag and drop an image below or choose one of our benchmark presets.
            </p>
          </div>
          <DropZone onFileSelected={onFileSelected} />
        </div>
      )}
    </div>
  );
}
