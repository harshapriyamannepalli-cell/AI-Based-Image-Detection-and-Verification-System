import React from 'react';
import { ShieldCheck } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="footer-3d">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem', fontWeight: 700, color: 'var(--text-heading)', marginBottom: '0.35rem' }}>
        <ShieldCheck size={18} color="var(--primary)" />
        <span>VERUSCAN AI &bull; Digital Authenticity Laboratory</span>
      </div>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.8125rem', maxWidth: '600px', margin: '0 auto' }}>
        AI-Powered Image Authenticity Verification &bull; EfficientNetV2B0 Deep Transfer Learning Pipeline &bull; Multi-Spectrum Signal Forensics &bull; SQLite Audit Records
      </p>
    </footer>
  );
}
