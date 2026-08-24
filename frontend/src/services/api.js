import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Authentication API
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getCurrentUser: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
};

// Certificates API
export const certificatesAPI = {
  upload: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/certificates/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  getAll: () => api.get('/certificates/'),
  getById: (id) => api.get(`/certificates/${id}`),
  delete: (id) => api.delete(`/certificates/${id}`),
};

// Verification API
export const verifyAPI = {
  verify: (certificateId) => api.post('/verify/', { certificate_id: certificateId }),
};

// Reports API
export const reportsAPI = {
  getById: (id) => api.get(`/reports/${id}`),
  getByCertificate: (certificateId) => api.get(`/reports/certificate/${certificateId}`),
  getAll: () => api.get('/reports/'),
};

// Admin API
export const adminAPI = {
  getUsers: () => api.get('/admin/users'),
  getLogs: (limit = 100) => api.get(`/admin/logs?limit=${limit}`),
  getStats: () => api.get('/admin/stats'),
  deleteUser: (userId) => api.delete(`/admin/users/${userId}`),
  verifyUser: (userId) => api.patch(`/admin/users/${userId}/verify`),
};

export default api;
