import React, { useState, useEffect, useCallback } from 'react';
import Navbar from './components/common/Navbar';
import Footer from './components/common/Footer';
import HomePage from './pages/HomePage';
import AnalyzePage from './pages/AnalyzePage';
import VideoAnalyzePage from './pages/VideoAnalyzePage';
import HistoryPage from './pages/HistoryPage';
import AnalyticsPage from './pages/AnalyticsPage';
import { checkHealth, getMLStatus } from './services/api';
import './styles/App.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('home');
  const [isBackendOnline, setIsBackendOnline] = useState(false);
  const [mlStatus, setMlStatus] = useState(null);
  const [lastScanRefresh, setLastScanRefresh] = useState(0);

  // Shared file state between Home and Analyze workspaces
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);

  const verifyBackendConnectivity = useCallback(async () => {
    try {
      const health = await checkHealth();
      if (health.status === 'online') {
        setIsBackendOnline(true);
        const ml = await getMLStatus();
        setMlStatus(ml);
      } else {
        setIsBackendOnline(false);
      }
    } catch (err) {
      setIsBackendOnline(false);
      setMlStatus(null);
    }
  }, []);

  useEffect(() => {
    verifyBackendConnectivity();
    const interval = setInterval(verifyBackendConnectivity, 10000);
    return () => clearInterval(interval);
  }, [verifyBackendConnectivity]);

  const handleFileSelected = (file) => {
    setSelectedFile(file);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleClearFile = () => {
    setSelectedFile(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
  };

  const handleScanCompleted = () => {
    setLastScanRefresh((prev) => prev + 1);
  };

  return (
    <div className="app-container">
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        isBackendOnline={isBackendOnline}
      />

      <main className="main-content">
        {activeTab === 'home' && (
          <HomePage
            onFileSelected={handleFileSelected}
            onNavigateToAnalyze={() => setActiveTab('analyze')}
            isBackendOnline={isBackendOnline}
          />
        )}

        {activeTab === 'analyze' && (
          <AnalyzePage
            selectedFile={selectedFile}
            previewUrl={previewUrl}
            onFileSelected={handleFileSelected}
            onClearFile={handleClearFile}
            isBackendOnline={isBackendOnline}
            onScanCompleted={handleScanCompleted}
          />
        )}

        {activeTab === 'video' && (
          <VideoAnalyzePage
            isBackendOnline={isBackendOnline}
            onScanCompleted={handleScanCompleted}
          />
        )}

        {activeTab === 'history' && (
          <HistoryPage key={lastScanRefresh} />
        )}

        {activeTab === 'analytics' && (
          <AnalyticsPage key={lastScanRefresh} />
        )}
      </main>

      <Footer />
    </div>
  );
}
