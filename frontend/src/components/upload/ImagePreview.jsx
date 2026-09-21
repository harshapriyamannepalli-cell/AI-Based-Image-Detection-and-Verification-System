import React, { useEffect, useState } from 'react';
import { RefreshCw, Image as ImageIcon, Maximize2, HardDrive, FileType } from 'lucide-react';

export default function ImagePreview({ file, previewUrl, onReplace, isAnalyzing }) {
  const [dimensions, setDimensions] = useState(null);

  useEffect(() => {
    if (!previewUrl) {
      setDimensions(null);
      return;
    }
    const img = new Image();
    img.src = previewUrl;
    img.onload = () => {
      setDimensions({ width: img.naturalWidth, height: img.naturalHeight });
    };
  }, [previewUrl]);

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="preview-canvas-3d">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 700, fontSize: '1rem', color: 'var(--text-heading)' }}>
          <ImageIcon size={18} color="var(--primary)" />
          <span>Ingested Image Preview</span>
        </div>

        <button
          className="btn-3d btn-3d-secondary"
          style={{ padding: '0.35rem 0.75rem', fontSize: '0.75rem' }}
          onClick={onReplace}
          disabled={isAnalyzing}
          title="Select a different image"
        >
          <RefreshCw size={13} />
          Replace Image
        </button>
      </div>

      {/* 3D Framed Canvas */}
      <div className="preview-frame">
        <img src={previewUrl} alt="Inspection target" className="preview-img-tag" />
      </div>

      {/* Metadata Chips Grid */}
      <div className="file-meta-grid">
        <div className="meta-chip-3d">
          <div className="meta-chip-label">File Name</div>
          <div className="meta-chip-value" title={file.name}>{file.name}</div>
        </div>

        <div className="meta-chip-3d">
          <div className="meta-chip-label">File Size</div>
          <div className="meta-chip-value">{formatFileSize(file.size)}</div>
        </div>

        <div className="meta-chip-3d">
          <div className="meta-chip-label">Resolution</div>
          <div className="meta-chip-value">
            {dimensions ? `${dimensions.width} × ${dimensions.height} px` : 'Reading...'}
          </div>
        </div>

        <div className="meta-chip-3d">
          <div className="meta-chip-label">Format</div>
          <div className="meta-chip-value">
            {file.type ? file.type.replace('image/', '').toUpperCase() : 'IMAGE'}
          </div>
        </div>
      </div>
    </div>
  );
}
