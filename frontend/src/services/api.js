import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// ─── Demands ─────────────────────────────────────────────────────────────────
export const getDemands = (params = {}) => api.get('/demands/', { params })
export const getDemand = (demandId) => api.get(`/demands/${demandId}`)
export const createDemand = (data) => api.post('/demands/', data)
export const deleteDemand = (demandId) => api.delete(`/demands/${demandId}`)
export const getDashboard = () => api.get('/demands/dashboard')

// ─── Deduplication ────────────────────────────────────────────────────────────
export const runDeduplication = (demandId) => api.post(`/deduplication/analyze/${demandId}`)
export const getDedupResult = (demandId) => api.get(`/deduplication/result/${demandId}`)
export const getPendingDedup = () => api.get('/deduplication/pending')

// ─── DPI Scoring ─────────────────────────────────────────────────────────────
export const scoreDemand = (demandId) => api.post(`/scoring/score/${demandId}`)
export const getScore = (demandId) => api.get(`/scoring/result/${demandId}`)
export const getPendingScoring = () => api.get('/scoring/pending')
export const getLeaderboard = () => api.get('/scoring/leaderboard')

// ─── BRD Generator ───────────────────────────────────────────────────────────
export const generateBRD = (demandId) => api.post(`/brd/generate/${demandId}`)
export const getBRD = (demandId) => api.get(`/brd/result/${demandId}`)
export const getPendingBRD = () => api.get('/brd/pending')
export const updateBRDStatus = (brdId, status) => api.patch(`/brd/${brdId}/status?status=${status}`)

export default api
