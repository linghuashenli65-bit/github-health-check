import type { AIReview, Analysis, Report, Repository, Score, Task, TaskListResponse, CreateTaskRequest } from '../types';

const BASE_URL = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    // Backend returns { code, message, detail? } — extract message regardless of shape
    const message =
      body.message
      || body.detail?.message
      || (typeof body.detail === 'string' ? body.detail : null)
      || `Request failed (HTTP ${response.status})`;
    throw new Error(message);
  }
  return response.json();
}

export const api = {
  createTask(data: CreateTaskRequest): Promise<Task> {
    return request<Task>('/tasks', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  getTask(id: string): Promise<Task> {
    return request<Task>(`/tasks/${id}`);
  },

  listTasks(page = 1, perPage = 20): Promise<TaskListResponse> {
    return request<TaskListResponse>(`/tasks?page=${page}&per_page=${perPage}`);
  },

  retryTask(id: string): Promise<Task> {
    return request<Task>(`/tasks/${id}/retry`, { method: 'POST' });
  },

  getRepository(taskId: string): Promise<Repository> {
    return request<Repository>(`/repositories/${taskId}`);
  },

  getAnalysis(taskId: string): Promise<Analysis> {
    return request<Analysis>(`/analysis/${taskId}`);
  },

  getScore(taskId: string): Promise<Score> {
    return request<Score>(`/score/${taskId}`);
  },

  getAIReview(taskId: string): Promise<AIReview> {
    return request<AIReview>(`/ai-review/${taskId}`);
  },

  getReport(taskId: string): Promise<Report> {
    return request<Report>(`/report/${taskId}`);
  },

  getReportDownloadUrl(taskId: string): string {
    return `${BASE_URL}/report/${taskId}/download`;
  },

  getReportPdfDownloadUrl(taskId: string): string {
    return `${BASE_URL}/report/${taskId}/pdf`;
  },
};
