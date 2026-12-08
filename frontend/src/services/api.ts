import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  headers: { Accept: 'application/json' },
  timeout: 120_000,
})

export function getApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail: unknown = error.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) {
      const messages = detail
        .map((item) =>
          typeof item === 'object' && item !== null && 'msg' in item
            ? String(item.msg)
            : '',
        )
        .filter(Boolean)
      if (messages.length) return messages.join(' ')
    }
    if (error.code === 'ECONNABORTED') {
      return 'Analysis exceeded the request time limit. Check your datasets before retrying, as the upload may still finish.'
    }
    if (error.message === 'Network Error') {
      return 'Could not reach the API. Check that the backend is running and the API URL is configured.'
    }
    return error.message || 'The API request failed.'
  }
  return error instanceof Error ? error.message : 'Something went wrong.'
}
