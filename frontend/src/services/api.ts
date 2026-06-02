import type { Task, TaskListResponse, CreateTaskRequest } from '../types';

const BASE_URL = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(error.detail?.message || error.detail || 'Request failed');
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
};
