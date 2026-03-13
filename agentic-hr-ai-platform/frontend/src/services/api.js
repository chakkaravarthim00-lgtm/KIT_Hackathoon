/**
 * API Service — Axios client for all backend calls.
 */

import axios from 'axios';

const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

// Auth token injection
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('hr_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Error normaliser
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const message = err.response?.data?.detail || err.message || 'An error occurred';
    return Promise.reject(new Error(message));
  }
);

// ── Chatbot ──────────────────────────────────────────────────
export const chatAPI = {
  sendMessage: (sessionId, message, employeeId, history = []) =>
    api.post('/chatbot/message', { session_id: sessionId, message, employee_id: employeeId, history }),

  createSession: () =>
    api.post('/chatbot/session'),
};

// ── Employees ────────────────────────────────────────────────
export const employeeAPI = {
  list:   (skip = 0, limit = 50)  => api.get('/employees/', { params: { skip, limit } }),
  get:    (id)                     => api.get(`/employees/${id}`),
  create: (data)                   => api.post('/employees/', data),
  update: (id, data)               => api.patch(`/employees/${id}`, data),
  deactivate: (id)                 => api.delete(`/employees/${id}`),
};

// ── Leave ─────────────────────────────────────────────────────
export const leaveAPI = {
  request:    (data)           => api.post('/leave/request', data),
  getByEmp:   (empId)          => api.get(`/leave/employee/${empId}`),
  getPending: ()               => api.get('/leave/pending'),
  approve:    (reqId, data)    => api.patch(`/leave/${reqId}/approve`, data),
  cancel:     (reqId)          => api.delete(`/leave/${reqId}/cancel`),
};

// ── Onboarding ────────────────────────────────────────────────
export const onboardingAPI = {
  start:        (empId)            => api.post(`/onboarding/${empId}/start`),
  getTasks:     (empId)            => api.get(`/onboarding/${empId}/tasks`),
  completeTask: (empId, taskId)    => api.patch(`/onboarding/${empId}/tasks/${taskId}/complete`),
};

export default api;
