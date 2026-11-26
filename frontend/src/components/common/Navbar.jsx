import React from 'react';
import { ShieldCheck, History, BarChart3, Sparkles, Scan, Home, Video } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, isBackendOnline }) {
  return (
    <header className="navbar">
      <div className="navbar-inner">
        {/* Brand Identity */}
        <div className="navbar-brand" onClick={() => setActiveTab('home')}>
          <div className="brand-logo-3d">
            <ShieldCheck size={24} />
          </div>
          <div className="brand-title-group">
            <div className="brand-title-main">
              <span>VERUSCAN</span>
              <span className="brand-title-tag">AI</span>
            </div>
            <span className="brand-subtitle-text">Verify What You See.</span>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="navbar-nav">
          <button
            className={`nav-link-btn ${activeTab === 'home' ? 'active' : ''}`}
            onClick={() => setActiveTab('home')}
          >
            <Home size={16} />
            Home
          </button>
          <button
            className={`nav-link-btn ${activeTab === 'analyze' ? 'active' : ''}`}
            onClick={() => setActiveTab('analyze')}
          >
            <Scan size={16} />
            Image Verify
          </button>
          <button
            className={`nav-link-btn ${activeTab === 'video' ? 'active' : ''}`}
            onClick={() => setActiveTab('video')}
          >
            <Video size={16} />
            Video Verify
          </button>
          <button
            className={`nav-link-btn ${activeTab === 'history' ? 'active' : ''}`}
            onClick={() => setActiveTab('history')}
          >
            <History size={16} />
            History
          </button>
          <button
            className={`nav-link-btn ${activeTab === 'analytics' ? 'active' : ''}`}
            onClick={() => setActiveTab('analytics')}
          >
            <BarChart3 size={16} />
            Analytics
          </button>
        </nav>

        {/* Right Actions */}
        <div className="navbar-actions">
          <div className="system-status-pill" title={isBackendOnline ? 'Flask Backend API Online' : 'Flask Backend API Offline'}>
            <span className={`pulse-dot ${isBackendOnline ? '' : 'offline'}`}></span>
            <span>{isBackendOnline ? 'Lab Online' : 'Offline'}</span>
          </div>

          <button
            className="btn-3d btn-3d-primary"
            style={{ padding: '0.45rem 0.95rem', fontSize: '0.8125rem' }}
            onClick={() => setActiveTab('analyze')}
          >
            <Sparkles size={14} />
            Verify Now
          </button>
        </div>
      </div>
    </header>
  );
}
