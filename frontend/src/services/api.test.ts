import { describe, it, expect, vi, beforeEach } from 'vitest'
import { api } from './api'

const mockFetch = vi.fn()
globalThis.fetch = mockFetch

beforeEach(() => {
  mockFetch.mockReset()
})

describe('api', () => {
  it('createTask sends POST request', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: '1', repo_url: 'https://github.com/owner/repo' }),
    })
    const result = await api.createTask({ repo_url: 'https://github.com/owner/repo' })
    expect(mockFetch).toHaveBeenCalledWith('/api/tasks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ repo_url: 'https://github.com/owner/repo' }),
    })
    expect(result.id).toBe('1')
  })

  it('getTask sends GET request', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: '1', status: 'pending' }),
    })
    const result = await api.getTask('1')
    expect(mockFetch).toHaveBeenCalledWith('/api/tasks/1', {
      headers: { 'Content-Type': 'application/json' },
    })
    expect(result.status).toBe('pending')
  })

  it('listTasks sends GET with query params', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ items: [], total: 0, page: 1, per_page: 20 }),
    })
    await api.listTasks(1, 20)
    expect(mockFetch).toHaveBeenCalledWith('/api/tasks?page=1&per_page=20', {
      headers: { 'Content-Type': 'application/json' },
    })
  })

  it('retryTask sends POST to retry', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: '2', previous_task_id: '1' }),
    })
    const result = await api.retryTask('1')
    expect(mockFetch).toHaveBeenCalledWith('/api/tasks/1/retry', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    })
    expect(result.previous_task_id).toBe('1')
  })

  it('returns download URL for report', () => {
    const url = api.getReportDownloadUrl('abc')
    expect(url).toBe('/api/report/abc/download')
  })

  it('returns PDF download URL', () => {
    const url = api.getReportPdfDownloadUrl('abc')
    expect(url).toBe('/api/report/abc/pdf')
  })

  it('throws error on failed request (new format)', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 404,
      json: async () => ({ code: 'TASK_NOT_FOUND', message: '任务不存在' }),
    })
    await expect(api.getTask('nonexistent')).rejects.toThrow('任务不存在')
  })

  it('throws error on failed request (old format)', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 404,
      json: async () => ({ detail: { message: 'Not found' } }),
    })
    await expect(api.getTask('nonexistent')).rejects.toThrow('Not found')
  })

  it('handles error without message', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 500,
      json: async () => ({}),
    })
    await expect(api.getTask('x')).rejects.toThrow('Request failed (HTTP 500)')
  })

  it('handles JSON parse error on failure', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 500,
      json: async () => { throw new Error('parse error') },
    })
    await expect(api.getTask('x')).rejects.toThrow('Request failed (HTTP 500)')
  })
})
