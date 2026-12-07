import axios from 'axios';

// رابط الـ API: نستخدم متغير البيئة إذا وجد، وإلا نرجع للرابط المحلي
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
  timeout: 600000, // 5 دقائق (لأن حساب المسارات الطويلة قد يستغرق وقتاً)
});

export async function planTrip({ origin, destination, departure, loadLb, intervalMiles = 25 }) {
  const response = await api.post('/plan', {
    origin,
    destination,
    departure,
    load_lb: loadLb,
    interval_miles: intervalMiles,
  });
  return response.data;
}

export async function geocode(query) {
  const response = await api.get('/geocode', { params: { q: query } });
  return response.data;
}

export async function health() {
  const response = await api.get('/health');
  return response.data;
}
