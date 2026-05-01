import axios from 'axios'
import { userStore } from '@/stores/user'
import router from '@/router'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor - attach JWT token
api.interceptors.request.use(
  config => {
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  error => Promise.reject(error)
)

// Response interceptor - handle 401
api.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response?.status === 401) {
      userStore.logout()
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

// ==================== House APIs ====================
export function getHouses(params) {
  return api.get('/houses', { params })
}

export function getRegions() {
  return api.get('/houses/regions')
}

// ==================== Chart APIs ====================
export function getCharts() {
  return api.get('/charts')
}

export function getStats(type) {
  return api.get('/stats', { params: { type } })
}

// ==================== Auth APIs ====================
export function register(data) {
  return api.post('/auth/register', data)
}

export function login(data) {
  return api.post('/auth/login', data)
}

// ==================== User APIs ====================
export function getUserInfo() {
  return api.get('/users/me')
}

export function updateProfile(data) {
  return api.put('/users/me', data)
}

export function getUsers(params) {
  return api.get('/users', { params })
}

export function updateUser(id, data) {
  return api.put(`/users/${id}`, data)
}

export function deleteUser(id) {
  return api.delete(`/users/${id}`)
}

// ==================== Prediction APIs ====================
export function predictPrice(data) {
  return api.post('/predict', data)
}

export function getPredictOptions() {
  return api.get('/predict/options')
}

export function getMyPredictions(params) {
  return api.get('/predictions', { params })
}

export function getAllPredictions(params) {
  return api.get('/predictions/all', { params })
}

export function deletePrediction(id) {
  return api.delete(`/predictions/${id}`)
}

// ==================== Valuation APIs ====================
export function valuationSingle(params) {
  return api.get('/valuation/single', { params })
}

export function valuationBatch(params) {
  return api.get('/valuation/batch', { params })
}

export function getFeatureImportance() {
  return api.get('/valuation/feature-importance')
}

export function getWhatifAnalysis(params) {
  return api.get('/valuation/whatif', { params })
}

export function getDeviationStats(params) {
  return api.get('/valuation/deviation-stats', { params })
}

export default api
