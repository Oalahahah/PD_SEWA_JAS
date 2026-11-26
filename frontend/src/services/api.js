import axios from 'axios';

const API_BASE = '/api';

export const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

/* ===================== Ringkasan ===================== */
export const getSummaryStats = async () => {
  const response = await apiClient.get('/stats/summary');
  return response.data;
};

export const getRegresiRingkasan = async () => {
  const response = await apiClient.get('/regresi/ringkasan');
  return response.data;
};

/* ===================== Model & evaluasi ===================== */
export const getEvaluasiModel = async () => {
  const response = await apiClient.get('/regresi/evaluasi');
  return response.data;
};

export const getEvaluasiPerEvent = async () => {
  const response = await apiClient.get('/regresi/evaluasi-event');
  return response.data;
};

export const getWalkForward = async () => {
  const response = await apiClient.get('/regresi/walk-forward');
  return response.data;
};

/* ===================== Prediksi ===================== */
export const getPrediksi = async () => {
  const response = await apiClient.get('/regresi/prediksi');
  return response.data;
};

export const getPrediksiHarian = async () => {
  const response = await apiClient.get('/regresi/prediksi-harian');
  return response.data;
};

/* ===================== Eksplorasi & data ===================== */
export const getEdaRegresi = async () => {
  const response = await apiClient.get('/regresi/eda');
  return response.data;
};

export const getTrenPerEvent = async () => {
  const response = await apiClient.get('/regresi/tren');
  return response.data;
};

export const getDataHarian = async () => {
  const response = await apiClient.get('/regresi/harian');
  return response.data;
};

export const getEventHarian = async () => {
  const response = await apiClient.get('/regresi/event-harian');
  return response.data;
};

/* ===================== Grafik ===================== */
export const getGrafikRegresi = async () => {
  const response = await apiClient.get('/regresi/grafik');
  return response.data;
};
