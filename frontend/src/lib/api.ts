import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';
import { mockAdapter } from './mock';

const baseURL = import.meta.env.VITE_API_URL ?? 'http://localhost:4000/api';
const useMock = import.meta.env.VITE_MOCK === 'true';
export const api = axios.create({ baseURL, ...(useMock ? { adapter: mockAdapter as never } : {}) });

export const isAuthed = () => !!localStorage.getItem('mm_refresh');
export function setTokens(access?: string, refresh?: string) {
  access ? localStorage.setItem('mm_access', access) : localStorage.removeItem('mm_access');
  refresh ? localStorage.setItem('mm_refresh', refresh) : localStorage.removeItem('mm_refresh');
}

api.interceptors.request.use((cfg) => {
  const t = localStorage.getItem('mm_access');
  if (t) cfg.headers.Authorization = `Bearer ${t}`;
  return cfg;
});

let refreshing: Promise<void> | null = null;
api.interceptors.response.use(
  (r) => r,
  async (err: AxiosError) => {
    const cfg = err.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined;
    const refreshToken = localStorage.getItem('mm_refresh');
    if (err.response?.status === 401 && cfg && !cfg._retry && refreshToken) {
      cfg._retry = true;
      // plain axios here so a failed refresh can't loop through this interceptor
      refreshing ??= axios
        .post(`${baseURL}/auth/refresh`, { refreshToken })
        .then((r) => setTokens(r.data.accessToken, r.data.refreshToken))
        .finally(() => { refreshing = null; });
      try { await refreshing; return api(cfg); }
      catch { setTokens(); window.location.href = '/login'; }
    }
    return Promise.reject(err);
  }
);

export const epley = (weight: number, reps: number) => (reps <= 1 ? weight : weight * (1 + reps / 30));
