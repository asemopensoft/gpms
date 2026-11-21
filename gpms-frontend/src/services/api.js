/**
 * API Service - Axios Instance
 * Central API configuration with interceptors
 */

import axios from 'axios'

// Create axios instance with base configuration
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || window.location.origin + '/api',
  timeout: 30_000,
  withCredentials: true,
  headers: {
    // "Content-Type": "application/json", // Let axios set this automatically
  },
})

// Request interceptor - Add auth token
api.interceptors.request.use(
  config => {
    return config
  },
  error => Promise.reject(error),
)

// Response interceptor - Handle errors globally
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
    return Promise.reject(error)
  },
)

export default api
