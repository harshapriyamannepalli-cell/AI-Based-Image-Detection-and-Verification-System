/**
 * API Service Client for AI Image Detector Backend
 * Communicates with Flask REST endpoints.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api';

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
 * Analyze an uploaded image file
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

export const BACKEND_URL = API_BASE_URL.replace('/api', '');
