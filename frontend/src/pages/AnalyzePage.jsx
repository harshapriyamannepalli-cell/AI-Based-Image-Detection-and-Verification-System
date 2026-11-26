import React, { useState, useEffect } from 'react';
import {
  Play,
  RotateCcw,
  AlertCircle,
  Loader2,
  Sparkles,
  Scan,
  Cpu,
  Layers,
  ShieldCheck,
  CheckCircle2,
  HelpCircle,
  Files,
  FileCheck,
  Bot,
  ArrowRight,
  Zap,
  Download,
  Info
} from 'lucide-react';
import DropZone from '../components/upload/DropZone';
import ImagePreview from '../components/upload/ImagePreview';
import ResultCard from '../components/results/ResultCard';
import { predictImage, predictBatch, getSampleImages, fetchSampleAsFile } from '../services/api';

export default function AnalyzePage({
  selectedFile,
  previewUrl,
  onFileSelected,
  onClearFile,
  isBackendOnline,
  onScanCompleted,
}) {
  const [scanMode, setScanMode] = useState('single'); // 'single' | 'batch'
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStepIndex, setAnalysisStepIndex] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const ANALYSIS_STEPS = [
    { title: 'Image Preprocessing', desc: 'Validating image matrix and resizing to 224x224 RGB tensor' },
    { title: 'EfficientNetV2B0 Inference', desc: 'Extracting convolutional features & calculating raw generation probability' },
    { title: 'Multi-Spectrum Forensics', desc: 'Computing Error Level Analysis (ELA), noise residual & FFT spectrum' },
    { title: 'Metadata & Hash Integrity', desc: 'Parsing EXIF headers, camera device signatures, and SHA-256 fingerprint' },
    { title: 'Explainable AI Saliency', desc: 'Generating Grad-CAM class activation thermal heatmaps' },
    { title: 'Authenticity Report Synthesis', desc: 'Calibrating multi-domain Bayesian risk and issuing audit record' },
  ];

  // Batch analysis state
  const [batchFiles, setBatchFiles] = useState([]);
  const [batchResults, setBatchResults] = useState(null);
  const [isBatchAnalyzing, setIsBatchAnalyzing] = useState(false);

  // Sample benchmarks
  const [samples, setSamples] = useState([]);
  const [loadingSample, setLoadingSample] = useState(null);

  useEffect(() => {
    getSampleImages()
      .then((res) => setSamples(res.samples || []))
      .catch((err) => console.log('Samples offline fallback', err));
  }, []);

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    setIsAnalyzing(true);
    setAnalysisStepIndex(0);
    setError(null);

    const stepInterval = setInterval(() => {
      setAnalysisStepIndex((prev) => (prev < ANALYSIS_STEPS.length - 1 ? prev + 1 : prev));
    }, 650);

    try {
      const data = await predictImage(selectedFile);
      setResult(data);
      if (onScanCompleted) {
        onScanCompleted();
      }
    } catch (err) {
      setError(err.message || 'Failed to analyze image. Please ensure the backend server is running on port 5000.');
    } finally {
      clearInterval(stepInterval);
      setIsAnalyzing(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
    onClearFile();
  };

  const handleSelectSample = async (sample) => {
    setLoadingSample(sample.id);
    try {
      const file = await fetchSampleAsFile(sample.url, sample.filename);
      onFileSelected(file);
      setResult(null);
      setError(null);
    } catch (err) {
      console.error('Failed to load sample:', err);
      setError('Failed to fetch benchmark sample image.');
    } finally {
      setLoadingSample(null);
    }
  };

  const handleBatchFileSelect = (e) => {
    const files = Array.from(e.target.files);
    if (files.length > 0) {
      setBatchFiles(files.slice(0, 10));
      setBatchResults(null);
      setError(null);
    }
  };

  const handleRunBatch = async () => {
    if (!batchFiles.length) return;
    setIsBatchAnalyzing(true);
    setError(null);
    try {
      const data = await predictBatch(batchFiles);
      setBatchResults(data);
      if (onScanCompleted) onScanCompleted();
    } catch (err) {
      setError(err.message || 'Batch verification failed.');
    } finally {
      setIsBatchAnalyzing(false);
    }
  };

  const handleExportBatchCSV = () => {
    if (!batchResults || !batchResults.results) return;
    const headers = ["Filename", "Prediction", "Confidence_Percent", "Verification_Status"];
    const rows = batchResults.results.map(r => [
      `"${r.filename}"`,
      r.prediction,
      r.confidence,
      `"${r.verification_status}"`
    ]);
    const csvContent = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows.map(e => e.join(","))].join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `batch_verification_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div>
      {/* Workspace Header */}
      <div style={{ marginBottom: '1.75rem', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.8125rem', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.25rem' }}>
            <Scan size={16} />
            <span>Forensic Verification Workspace</span>
          </div>
          <h1 style={{ fontSize: '2.15rem', fontWeight: 900, color: 'var(--text-heading)', letterSpacing: '-0.035em', margin: 0 }}>
            AI Media Authenticity Verification Lab
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9375rem', marginTop: '0.35rem' }}>
            Powered by <strong>EfficientNetV2B0 Deep Transfer Learning</strong> with Multi-Spectrum Signal Forensics & Grad-CAM.
          </p>
        </div>

        {/* Scan Mode Switcher (Single vs Batch) */}
        <div style={{ display: 'flex', gap: '0.35rem', backgroundColor: 'var(--bg-secondary)', padding: '0.3rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
          <button
            className={`btn-3d ${scanMode === 'single' ? 'btn-3d-primary' : ''}`}
            style={{ fontSize: '0.8125rem', padding: '0.45rem 0.95rem', border: 'none', background: scanMode === 'single' ? 'var(--primary)' : 'transparent', color: scanMode === 'single' ? '#fff' : 'var(--text-muted)' }}
            onClick={() => setScanMode('single')}
          >
            <Scan size={15} />
            Single Scan
          </button>
          <button
            className={`btn-3d ${scanMode === 'batch' ? 'btn-3d-primary' : ''}`}
            style={{ fontSize: '0.8125rem', padding: '0.45rem 0.95rem', border: 'none', background: scanMode === 'batch' ? 'var(--primary)' : 'transparent', color: scanMode === 'batch' ? '#fff' : 'var(--text-muted)' }}
            onClick={() => setScanMode('batch')}
          >
            <Files size={15} />
            Batch Verification
          </button>
        </div>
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

      {/* Mode A: Single Image Scan Mode */}
      {scanMode === 'single' && (
        selectedFile && previewUrl ? (
          <div className="workspace-grid">
            {/* Left Column: Uploaded Image Preview & Action */}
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
                    style={{ width: '100%', padding: '0.9rem', fontSize: '1rem' }}
                    onClick={handleAnalyze}
                    disabled={isAnalyzing || !isBackendOnline}
                  >
                    {isAnalyzing ? (
                      <>
                        <Loader2 size={20} className="spin" />
                        Executing EfficientNetV2B0 Inference...
                      </>
                    ) : (
                      <>
                        <Play size={20} />
                        Run Authenticity Verification
                      </>
                    )}
                  </button>
                </div>
              )}
            </div>

            {/* Right Column: Results Dashboard */}
            <div>
              {isAnalyzing && (
                <div className="lab-card-3d" style={{ padding: '2.5rem 2rem' }}>
                  <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
                    <Loader2 size={40} className="spin" color="var(--primary)" style={{ margin: '0 auto 1rem' }} />
                    <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-heading)', margin: '0 0 0.35rem 0' }}>
                      Executing Multi-Layer Verification Pipeline
                    </h3>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.8125rem', margin: 0 }}>
                      Processing image through deep transfer learning, forensic signal extractors, and integrity validation.
                    </p>
                  </div>

                  {/* Progressive Pipeline Steps */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', maxWidth: '440px', margin: '0 auto' }}>
                    {ANALYSIS_STEPS.map((step, idx) => {
                      const isDone = idx < analysisStepIndex;
                      const isCurrent = idx === analysisStepIndex;
                      return (
                        <div
                          key={idx}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.75rem',
                            padding: '0.65rem 0.85rem',
                            borderRadius: 'var(--radius-sm)',
                            backgroundColor: isCurrent ? 'rgba(37, 99, 235, 0.08)' : isDone ? 'rgba(22, 163, 74, 0.06)' : 'var(--bg-subtle)',
                            border: `1px solid ${isCurrent ? 'var(--primary)' : isDone ? '#bbf7d0' : 'var(--border-light)'}`,
                            transition: 'all 0.3s ease'
                          }}
                        >
                          <div
                            style={{
                              width: '24px',
                              height: '24px',
                              borderRadius: '50%',
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center',
                              fontSize: '0.7rem',
                              fontWeight: 800,
                              flexShrink: 0,
                              backgroundColor: isDone ? '#16a34a' : isCurrent ? 'var(--primary)' : '#e2e8f0',
                              color: isDone || isCurrent ? '#ffffff' : '#64748b'
                            }}
                          >
                            {isDone ? <CheckCircle2 size={14} /> : isCurrent ? <Loader2 size={13} className="spin" /> : idx + 1}
                          </div>
                          <div style={{ flex: 1, minWidth: 0 }}>
                            <div style={{ fontSize: '0.8rem', fontWeight: 700, color: isCurrent ? 'var(--primary)' : 'var(--text-heading)' }}>
                              {step.title}
                            </div>
                            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                              {step.desc}
                            </div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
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
                  }}
                >
                  <AlertCircle size={20} style={{ flexShrink: 0, marginTop: '2px' }} />
                  <div>
                    <strong>Verification Error:</strong> {error}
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
                <div className="lab-card-3d" style={{ textAlign: 'center', padding: '3.75rem 2rem' }}>
                  <div className="feature-icon-box-3d blue" style={{ margin: '0 auto 1.25rem' }}>
                    <Sparkles size={24} />
                  </div>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.5rem' }}>
                    Image Ready for Verification
                  </h3>
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '360px', margin: '0 auto 1.5rem', lineHeight: '1.6' }}>
                    Click <strong>"Run Authenticity Verification"</strong> to inspect through the deep learning model.
                  </p>
                  <button
                    className="btn-3d btn-3d-primary"
                    onClick={handleAnalyze}
                    disabled={!isBackendOnline}
                  >
                    <Play size={18} />
                    Verify Authenticity
                  </button>
                </div>
              )}
            </div>
          </div>
        ) : (
          /* Empty State: Select Image + Quick Benchmarks */
          <div>
            <div className="lab-card-3d" style={{ maxWidth: '840px', margin: '0 auto 2rem' }}>
              <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
                <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.35rem' }}>
                  Upload an Image to Begin Verification
                </h3>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                  Drag and drop an image file (PNG, JPG, JPEG, WEBP) to inspect for AI synthesis markers.
                </p>
              </div>
              <DropZone onFileSelected={onFileSelected} />
            </div>

            {/* Quick Benchmark Picker */}
            {samples.length > 0 && (
              <div className="lab-card-3d" style={{ maxWidth: '840px', margin: '0 auto', padding: '1.5rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--primary)', fontWeight: 700, fontSize: '0.75rem', textTransform: 'uppercase', marginBottom: '0.75rem' }}>
                  <Zap size={14} />
                  <span>Or Load a Benchmark Image Instantly</span>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(120px, 1fr))', gap: '0.75rem' }}>
                  {samples.map((sample) => (
                    <button
                      key={sample.id}
                      onClick={() => handleSelectSample(sample)}
                      disabled={loadingSample === sample.id}
                      style={{
                        padding: '0.5rem',
                        borderRadius: 'var(--radius-sm)',
                        border: '1px solid var(--border-light)',
                        backgroundColor: 'var(--bg-subtle)',
                        textAlign: 'center',
                        cursor: 'pointer',
                        display: 'flex',
                        flexDirection: 'column',
                        alignItems: 'center',
                        gap: '0.35rem',
                        transition: 'all 0.15s ease'
                      }}
                      className="benchmark-btn-hover"
                    >
                      <span
                        style={{
                          fontSize: '0.65rem',
                          fontWeight: 800,
                          padding: '0.1rem 0.4rem',
                          borderRadius: '9999px',
                          backgroundColor: sample.type === 'REAL' ? '#dcfce7' : '#f3e8ff',
                          color: sample.type === 'REAL' ? '#16a34a' : '#7c3aed'
                        }}
                      >
                        {sample.type === 'REAL' ? 'REAL' : 'AI'}
                      </span>
                      <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-heading)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '100%' }}>
                        {sample.title}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            )}
            {/* Safety & Transparency Disclaimer */}
            <div
              className="lab-card-3d"
              style={{
                maxWidth: '840px',
                margin: '1.25rem auto 0',
                padding: '0.875rem 1.25rem',
                backgroundColor: '#f8fafc',
                border: '1px solid var(--border-light)',
                display: 'flex',
                alignItems: 'center',
                gap: '0.65rem'
              }}
            >
              <Info size={18} color="var(--primary)" style={{ flexShrink: 0 }} />
              <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
                <strong>Community Notice:</strong> AI detection is an estimate and may not always be correct.
              </span>
            </div>
          </div>
        )
      )}

      {/* Mode B: Batch Multi-Image Verification */}
      {scanMode === 'batch' && (
        <div style={{ maxWidth: '900px', margin: '0 auto' }}>
          {batchFiles.length === 0 ? (
            <div className="lab-card-3d" style={{ textAlign: 'center', padding: '3.5rem 2rem' }}>
              <div className="feature-icon-box-3d blue" style={{ margin: '0 auto 1.25rem' }}>
                <Files size={28} />
              </div>
              <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-heading)', marginBottom: '0.5rem' }}>
                Batch Multi-Image Verification Suite
              </h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '420px', margin: '0 auto 1.75rem' }}>
                Select up to 10 images at once to run high-throughput parallel inference and generate aggregate audit telemetry.
              </p>

              <label className="btn-3d btn-3d-primary" style={{ display: 'inline-flex', padding: '0.875rem 2rem', cursor: 'pointer' }}>
                <Files size={18} />
                <span>Select Multiple Files</span>
                <input
                  type="file"
                  multiple
                  accept="image/png,image/jpeg,image/jpg,image/webp"
                  style={{ display: 'none' }}
                  onChange={handleBatchFileSelect}
                />
              </label>
            </div>
          ) : (
            <div className="lab-card-3d" style={{ padding: '1.75rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.75rem' }}>
                <div>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-heading)', margin: 0 }}>
                    Batch Queue ({batchFiles.length} Images Loaded)
                  </h3>
                  <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                    Ready for batch evaluation through EfficientNetV2B0
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  {batchResults && (
                    <button
                      className="btn-3d btn-3d-secondary"
                      onClick={handleExportBatchCSV}
                      title="Export batch results as CSV"
                    >
                      <Download size={15} />
                      Export CSV
                    </button>
                  )}

                  <button
                    className="btn-3d btn-3d-primary"
                    onClick={handleRunBatch}
                    disabled={isBatchAnalyzing || !isBackendOnline}
                  >
                    {isBatchAnalyzing ? (
                      <>
                        <Loader2 size={16} className="spin" />
                        Processing Queue...
                      </>
                    ) : (
                      <>
                        <Play size={16} />
                        Run Batch Verification
                      </>
                    )}
                  </button>

                  <button
                    className="btn-3d btn-3d-secondary"
                    onClick={() => { setBatchFiles([]); setBatchResults(null); }}
                    disabled={isBatchAnalyzing}
                  >
                    <RotateCcw size={16} />
                    Reset
                  </button>
                </div>
              </div>

              {/* Batch Summary Telemetry */}
              {batchResults && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '0.75rem', marginBottom: '1.5rem' }}>
                  <div style={{ padding: '0.875rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                    <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Total Processed</div>
                    <div style={{ fontSize: '1.5rem', fontWeight: 900 }}>{batchResults.total_analyzed}</div>
                  </div>
                  <div style={{ padding: '0.875rem', backgroundColor: 'rgba(22, 163, 74, 0.08)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(22, 163, 74, 0.2)' }}>
                    <div style={{ fontSize: '0.7rem', fontWeight: 700, color: '#16a34a', textTransform: 'uppercase' }}>Verified Real</div>
                    <div style={{ fontSize: '1.5rem', fontWeight: 900, color: '#16a34a' }}>{batchResults.real_count}</div>
                  </div>
                  <div style={{ padding: '0.875rem', backgroundColor: 'rgba(220, 38, 38, 0.08)', borderRadius: 'var(--radius-md)', border: '1px solid rgba(220, 38, 38, 0.2)' }}>
                    <div style={{ fontSize: '0.7rem', fontWeight: 700, color: '#dc2626', textTransform: 'uppercase' }}>AI-Generated Flagged</div>
                    <div style={{ fontSize: '1.5rem', fontWeight: 900, color: '#dc2626' }}>{batchResults.ai_count}</div>
                  </div>
                </div>
              )}

              {/* Grid of Queued Images */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))', gap: '0.875rem' }}>
                {batchFiles.map((file, idx) => {
                  const itemResult = batchResults?.results?.find(r => r.filename === file.name);
                  const isItemReal = itemResult?.prediction === 'REAL';
                  const isItemAi = itemResult?.prediction === 'AI_GENERATED';

                  return (
                    <div
                      key={idx}
                      style={{
                        border: '1px solid var(--border-color)',
                        borderRadius: 'var(--radius-md)',
                        padding: '0.75rem',
                        backgroundColor: 'var(--bg-secondary)',
                        textAlign: 'center'
                      }}
                    >
                      <img
                        src={URL.createObjectURL(file)}
                        alt={file.name}
                        style={{ width: '100%', height: '110px', objectFit: 'cover', borderRadius: 'var(--radius-sm)', marginBottom: '0.5rem' }}
                      />
                      <div style={{ fontSize: '0.75rem', fontWeight: 700, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {file.name}
                      </div>

                      {itemResult ? (
                        <div style={{ marginTop: '0.4rem' }}>
                          <span
                            style={{
                              fontSize: '0.7rem',
                              fontWeight: 900,
                              color: isItemReal ? '#16a34a' : '#dc2626',
                              backgroundColor: isItemReal ? '#dcfce7' : '#fee2e2',
                              padding: '0.2rem 0.5rem',
                              borderRadius: '9999px',
                              display: 'inline-block'
                            }}
                          >
                            {isItemReal ? 'REAL' : 'AI'} ({itemResult.confidence}%)
                          </span>
                        </div>
                      ) : (
                        <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
                          Pending Analysis
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
