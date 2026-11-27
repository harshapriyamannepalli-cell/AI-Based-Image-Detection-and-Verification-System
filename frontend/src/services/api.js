/**
 * API Service Client for VeruScan AI — Image & Video Authenticity Verification
 * Communicates with Flask REST endpoints.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://ai-based-image-detection-and.onrender.com/api';
export const BACKEND_URL = API_BASE_URL.replace('/api', '');

/**
 * Health check & status
 */
export async function checkHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) {
    throw new Error(`Health check failed with status ${response.status}`);
  }
  return response.json();
}

/**
 * ML Model subsystem status
 */
export async function getMLStatus() {
  const response = await fetch(`${API_BASE_URL}/ml/status`);
  if (!response.ok) {
    throw new Error(`Failed to fetch ML status: ${response.status}`);
  }
  return response.json();
}

/**
 * Analyze single uploaded image file via EfficientNetV2B0
 */
export async function predictImage(file) {
  const formData = new FormData();
  formData.append('image', file);

  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `Prediction request failed with status ${response.status}`);
  }
  return data;
}

/**
 * Batch analysis of multiple image files
 */
export async function predictBatch(files) {
  const formData = new FormData();
  for (let i = 0; i < files.length; i++) {
    formData.append('images', files[i]);
  }

  const response = await fetch(`${API_BASE_URL}/predict-batch`, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `Batch request failed with status ${response.status}`);
  }
  return data;
}

/**
 * Analyze uploaded video file with frame-by-frame AI detection
 */
export async function predictVideo(file) {
  const formData = new FormData();
  formData.append('video', file);

  const response = await fetch(`${API_BASE_URL}/predict-video`, {
    method: 'POST',
    body: formData,
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `Video analysis request failed with status ${response.status}`);
  }
  return data;
}

/**
 * Fetch dataset composition statistics
 */
export async function getDatasetStats() {
  const response = await fetch(`${API_BASE_URL}/dataset/stats`);
  if (!response.ok) {
    throw new Error(`Failed to fetch dataset stats: ${response.status}`);
  }
  return response.json();
}

/**
 * Fetch scan history
 */
export async function getHistory(limit = 50, offset = 0) {
  const response = await fetch(`${API_BASE_URL}/history?limit=${limit}&offset=${offset}`);
  if (!response.ok) {
    throw new Error(`Failed to load history: ${response.status}`);
  }
  return response.json();
}

/**
 * Fetch specific scan details
 */
export async function getScanDetails(scanId) {
  const response = await fetch(`${API_BASE_URL}/history/${scanId}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch scan #${scanId}: ${response.status}`);
  }
  return response.json();
}

/**
 * Delete a scan from history
 */
export async function deleteScan(scanId) {
  const response = await fetch(`${API_BASE_URL}/history/${scanId}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error(`Failed to delete scan #${scanId}`);
  }
  return response.json();
}

/**
 * Fetch summary analytics
 */
export async function getAnalytics() {
  const response = await fetch(`${API_BASE_URL}/analytics`);
  if (!response.ok) {
    throw new Error(`Failed to fetch analytics: ${response.status}`);
  }
  return response.json();
}

export function getReportUrl(scanId, format = 'html') {
  return `${API_BASE_URL}/report/${scanId}?format=${format}`;
}

/**
 * Fetch forensic details for a specific scan
 */
export async function getForensicsDetail(scanId) {
  const response = await fetch(`${API_BASE_URL}/verification/${scanId}/forensics`);
  if (!response.ok) {
    throw new Error(`Failed to fetch forensics for scan #${scanId}: ${response.status}`);
  }
  return response.json();
}

/**
 * Fetch curated sample images
 */
export async function getSampleImages() {
  const response = await fetch(`${API_BASE_URL}/samples`);
  if (!response.ok) {
    throw new Error(`Failed to fetch samples: ${response.status}`);
  }
  return response.json();
}

/**
 * Download sample image and convert to File object
 */
export async function fetchSampleAsFile(sampleUrl, filename) {
  const fullUrl = `${BACKEND_URL}${sampleUrl}`;
  const response = await fetch(fullUrl);
  const blob = await response.blob();
  return new File([blob], filename, { type: blob.type || 'image/png' });
}
