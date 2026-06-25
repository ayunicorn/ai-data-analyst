const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

async function parseResponse(response) {
  if (response.ok) return response.json()
  let message = 'Something went wrong. Please try again.'
  try { message = (await response.json()).detail || message } catch { /* invalid error body */ }
  throw new Error(message)
}

export async function uploadDataset(file) {
  const body = new FormData()
  body.append('file', file)
  return parseResponse(await fetch(`${API_BASE}/analyses`, { method: 'POST', body }))
}

export async function getHistory() {
  return parseResponse(await fetch(`${API_BASE}/analyses?limit=8`))
}

export async function getHealth() {
  return parseResponse(await fetch(`${API_BASE}/health`))
}

export async function getAnalysis(id) {
  return parseResponse(await fetch(`${API_BASE}/analyses/${id}`))
}

export function reportUrl(id) { return `${API_BASE}/analyses/${id}/report` }
