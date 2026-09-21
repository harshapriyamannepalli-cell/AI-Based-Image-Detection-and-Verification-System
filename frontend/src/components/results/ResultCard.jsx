import React from 'react';
import { CheckCircle2, Bot, Clock, RotateCcw, ShieldAlert, Cpu, Hash, Activity } from 'lucide-react';
import CircularConfidenceMeter from '../common/CircularConfidenceMeter';

export default function ResultCard({ result, onAnalyzeAgain }) {
  if (!result) return null;

  const isReal = result.prediction === 'REAL';
  const isAi = result.prediction === 'AI_GENERATED';
  const confidence = result.confidence ?? result.confidence_score ?? 0;
  const rawProb = result.raw_probability !== undefined ? result.raw_probability : (isAi ? confidence / 100 : (100 - confidence) / 100);

  const formatDate = (dateStr) => {
    if (!dateStr) return new Date().toLocaleTimeString();
    const d = new Date(dateStr);
    return isNaN(d.getTime()) ? dateStr : d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  };

  return (
    <div className={`result-box-3d ${isReal ? 'real' : (isAi ? 'ai' : '')}`}>
      {/* Top Classification Verdict */}
      <div className="verdict-header">
        <div>
          <div style={{ fontSize: '0.75rem', fontWeight: 800, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.35rem' }}>
            Authenticity Verdict
          </div>
          <div className={`verdict-badge-3d ${isReal ? 'real' : (isAi ? 'ai' : '')}`}>
            {isReal ? <CheckCircle2 size={24} /> : <Bot size={24} />}
            <span>{isReal ? 'REAL' : (isAi ? 'AI-GENERATED' : result.prediction)}</span>
          </div>
        </div>

        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Confidence Level
          </div>
          <div style={{ fontSize: '2.25rem', fontWeight: 900, color: isReal ? 'var(--real-color)' : (isAi ? 'var(--ai-color)' : 'var(--text-heading)'), lineHeight: 1.1 }}>
            {confidence}%
          </div>
        </div>
      </div>

      {/* Circular SVG Confidence Meter */}
      <div className="gauge-section">
        <CircularConfidenceMeter
          confidence={confidence}
          prediction={result.prediction}
          size={190}
          strokeWidth={16}
        />
      </div>

      {/* Linear Progress Bar */}
      <div style={{ marginTop: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8125rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.25rem' }}>
          <span>Statistical Confidence Ratio</span>
          <span>{confidence}%</span>
        </div>
        <div className="progress-track-3d">
          <div
            className={`progress-fill-3d ${isReal ? 'real' : (isAi ? 'ai' : '')}`}
            style={{ width: `${confidence}%` }}
          ></div>
        </div>
      </div>

      {/* Actual Telemetry Data from Backend */}
      <div className="telemetry-grid-3d">
        <div className="telemetry-item-3d">
          <div className="telemetry-label">Deep Learning Model</div>
          <div className="telemetry-val">MobileNetV2 CNN</div>
        </div>

        <div className="telemetry-item-3d">
          <div className="telemetry-label">Decision Boundary</div>
          <div className="telemetry-val">&tau; = 0.50</div>
        </div>

        <div className="telemetry-item-3d">
          <div className="telemetry-label">Raw Probability (&sigma;)</div>
          <div className="telemetry-val">{Number(rawProb).toFixed(4)}</div>
        </div>

        <div className="telemetry-item-3d">
          <div className="telemetry-label">Scan ID / Time</div>
          <div className="telemetry-val">
            #{result.scan_id || '1'} &bull; {formatDate(result.timestamp || result.created_at)}
          </div>
        </div>
      </div>

      {/* Analyze Again CTA */}
      {onAnalyzeAgain && (
        <div style={{ marginTop: '1.5rem', textAlign: 'center' }}>
          <button
            className="btn-3d btn-3d-secondary"
            style={{ width: '100%', padding: '0.75rem' }}
            onClick={onAnalyzeAgain}
          >
            <RotateCcw size={16} />
            Analyze Another Image
          </button>
        </div>
      )}
    </div>
  );
}
