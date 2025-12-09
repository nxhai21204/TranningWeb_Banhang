// /static/js/api.js
import { API_BASE_URL } from './config.js';

const DEFAULT_TIMEOUT = 10000;

async function fetchWithTimeout(resource, options = {}) {
  const { timeout = DEFAULT_TIMEOUT } = options;
  const controller = new AbortController();
  const id = setTimeout(() => controller.abort(), timeout);
  try {
    const res = await fetch(resource, { ...options, signal: controller.signal });
    clearTimeout(id);
    if (!res.ok) {
      const text = await res.text();
      throw new Error(text || res.statusText);
    }
    return res.json().catch(() => ({}));
  } finally {
    clearTimeout(id);
  }
}

export async function get(path) {
  return fetchWithTimeout(`${API_BASE_URL}${path}`, { method: 'GET', credentials: 'include' });
}

export async function post(path, body) {
  return fetchWithTimeout(`${API_BASE_URL}${path}`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

export async function put(path, body) {
  return fetchWithTimeout(`${API_BASE_URL}${path}`, {
    method: 'PUT',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

export async function del(path) {
  return fetchWithTimeout(`${API_BASE_URL}${path}`, {
    method: 'DELETE',
    credentials: 'include',
  });
}
