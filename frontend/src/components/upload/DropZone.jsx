import React, { useState, useRef } from 'react';
import { UploadCloud, Image as ImageIcon, FolderOpen, Sparkles } from 'lucide-react';

export default function DropZone({ onFileSelected, disabled, onSampleSelected }) {
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    if (!disabled) setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (disabled) return;

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const file = e.dataTransfer.files[0];
      validateAndPassFile(file);
    }
  };

  const handleInputChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      const file = e.target.files[0];
      validateAndPassFile(file);
    }
  };

  const validateAndPassFile = (file) => {
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/webp'];
    if (!validTypes.includes(file.type)) {
      alert('Please upload a valid image format (PNG, JPG, JPEG, WEBP).');
      return;
    }
    if (file.size > 16 * 1024 * 1024) {
      alert('File size exceeds the 16MB maximum limit.');
      return;
    }
    onFileSelected(file);
  };

  // Helper to generate benchmark preset samples directly
  const handlePresetClick = (e, type) => {
    e.stopPropagation();
    if (onSampleSelected) {
      onSampleSelected(type);
      return;
    }

    const canvas = document.createElement('canvas');
    canvas.width = 224;
    canvas.height = 224;
    const ctx = canvas.getContext('2d');

    if (type === 'real') {
      const grad = ctx.createLinearGradient(0, 0, 224, 224);
      grad.addColorStop(0, '#4682b4');
      grad.addColorStop(0.5, '#87ceeb');
      grad.addColorStop(1, '#228b22');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 224, 224);
      ctx.fillStyle = '#8b4513';
      ctx.beginPath();
      ctx.arc(112, 160, 40, 0, Math.PI * 2);
      ctx.fill();
    } else {
      const grad = ctx.createLinearGradient(0, 0, 224, 224);
      grad.addColorStop(0, '#ff007f');
      grad.addColorStop(0.5, '#00ffff');
      grad.addColorStop(1, '#7928ca');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 224, 224);
      ctx.fillStyle = '#ffffff';
      for (let i = 0; i < 224; i += 8) {
        ctx.fillRect(i, 0, 2, 224);
        ctx.fillRect(0, i, 224, 2);
      }
    }

    canvas.toBlob((blob) => {
      const filename = type === 'real' ? 'benchmark_real_photo.png' : 'benchmark_ai_diffusion.png';
      const file = new File([blob], filename, { type: 'image/png' });
      validateAndPassFile(file);
    }, 'image/png');
  };

  return (
    <div
      className={`dropzone-3d ${isDragging ? 'active' : ''}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={() => !disabled && fileInputRef.current?.click()}
      role="button"
      tabIndex={0}
    >
      <input
        ref={fileInputRef}
        type="file"
        accept="image/png, image/jpeg, image/jpg, image/webp"
        style={{ display: 'none' }}
        onChange={handleInputChange}
        disabled={disabled}
      />

      <div className="dropzone-icon-box-3d">
        <UploadCloud size={32} />
      </div>

      <div className="dropzone-title">Drop image here or browse your system</div>
      <div className="dropzone-desc">Supports PNG, JPG, JPEG, WEBP (Max 16MB)</div>

      <button
        type="button"
        className="btn-3d btn-3d-secondary"
        style={{ marginBottom: '1.25rem' }}
        onClick={(e) => {
          e.stopPropagation();
          fileInputRef.current?.click();
        }}
        disabled={disabled}
      >
        <FolderOpen size={16} />
        Browse Image
      </button>

      {/* Preset Benchmark Quick Select */}
      <div
        style={{
          borderTop: '1px dashed var(--border-light)',
          paddingTop: '1rem',
          marginTop: '0.5rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '0.75rem',
          flexWrap: 'wrap',
        }}
      >
        <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>
          Or test sample presets:
        </span>

        <button
          type="button"
          className="btn-3d btn-3d-secondary"
          style={{ padding: '0.35rem 0.75rem', fontSize: '0.75rem' }}
          onClick={(e) => handlePresetClick(e, 'real')}
          disabled={disabled}
        >
          <ImageIcon size={13} color="var(--real-color)" />
          Sample Real Photo
        </button>

        <button
          type="button"
          className="btn-3d btn-3d-secondary"
          style={{ padding: '0.35rem 0.75rem', fontSize: '0.75rem' }}
          onClick={(e) => handlePresetClick(e, 'ai')}
          disabled={disabled}
        >
          <Sparkles size={13} color="var(--ai-color)" />
          Sample AI Artifact
        </button>
      </div>
    </div>
  );
}
