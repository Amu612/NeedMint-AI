import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const client = axios.create({
  baseURL: API_BASE,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Response interceptor for sanitizing errors
client.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred';
    return Promise.reject(new Error(message));
  }
);

export const api = {
  getHealth: () => client.get('/health'),
  uploadCSV: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return client.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
  },
  startAnalysis: (jobId, config) => client.post(`/analyze/${jobId}`, config),
  getJobStatus: (jobId) => client.get(`/jobs/${jobId}`),
  getOpportunities: (jobId) => client.get(`/jobs/${jobId}/opportunities`),
  listOpportunities: (jobId) => client.get(`/jobs/${jobId}/opportunities`),
  getOpportunityDetail: (jobId, opportunityId) => client.get(`/jobs/${jobId}/opportunities/${opportunityId}`),
  runAgents: (jobId) => client.post(`/jobs/${jobId}/agents/run`),
  askRAG: (jobId, question, opportunityId = '') => client.post('/rag/ask', {
    job_id: jobId,
    opportunity_id: opportunityId,
    question
  }),
  getReport: (jobId) => client.get(`/jobs/${jobId}/report`)
};

export default api;
