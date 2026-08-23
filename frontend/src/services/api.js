const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function handleResponse(res) {
  if (!res.ok) {
    let errorMsg = `HTTP Error ${res.status}`;
    try {
      const data = await res.json();
      errorMsg = data.detail || data.message || errorMsg;
    } catch {
      // fallback
    }
    throw new Error(errorMsg);
  }
  return await res.json();
}

export const api = {
  // System Status
  async getSystemStatus() {
    const res = await fetch(`${API_BASE_URL}/api/system/status`);
    return handleResponse(res);
  },

  // Samples
  async getSamples() {
    const res = await fetch(`${API_BASE_URL}/api/samples`);
    return handleResponse(res);
  },

  async loadSample(sampleId) {
    const res = await fetch(`${API_BASE_URL}/api/samples/${sampleId}/load`, {
      method: 'POST'
    });
    return handleResponse(res);
  },

  // Upload
  async uploadCSV(file) {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE_URL}/api/upload`, {
      method: 'POST',
      body: formData
    });
    return handleResponse(res);
  },

  // Runs Management (Lifecycle & Events)
  async createRun(datasetId, targetColumn, problemType, runMode = 'fast') {
    const res = await fetch(`${API_BASE_URL}/api/runs`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        dataset_id: datasetId,
        target_column: targetColumn || null,
        problem_type: problemType || null,
        run_mode: runMode || 'fast'
      })
    });
    return handleResponse(res);
  },

  async getRun(runId) {
    const res = await fetch(`${API_BASE_URL}/api/runs/${runId}`);
    return handleResponse(res);
  },

  async getRunEvents(runId, sinceIndex = 0) {
    const res = await fetch(`${API_BASE_URL}/api/runs/${runId}/events?since_index=${sinceIndex}`);
    return handleResponse(res);
  },

  async getRunActivity(runId) {
    const res = await fetch(`${API_BASE_URL}/api/runs/${runId}/activity`);
    return handleResponse(res);
  },

  async getRunResults(runId) {
    const res = await fetch(`${API_BASE_URL}/api/runs/${runId}/results`);
    return handleResponse(res);
  },

  // Backward compatibility alias for runPipeline
  async runPipeline(datasetId, targetColumn, problemType, runMode = 'fast') {
    return this.createRun(datasetId, targetColumn, problemType, runMode);
  },

  // Prediction
  async predict(runId, features) {
    const res = await fetch(`${API_BASE_URL}/api/predict/${runId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ features })
    });
    return handleResponse(res);
  },

  // Report
  async getReport(runId) {
    const res = await fetch(`${API_BASE_URL}/api/report/${runId}`);
    return handleResponse(res);
  },

  getReportMarkdownUrl(runId) {
    return `${API_BASE_URL}/api/report/${runId}/markdown`;
  }
};
