export type TaskStatus =
  | 'pending'
  | 'fetching'
  | 'analyzing'
  | 'ai_reviewing'
  | 'scoring'
  | 'reporting'
  | 'completed'
  | 'failed';

export interface Task {
  id: string;
  repo_url: string;
  status: TaskStatus;
  progress: number;
  current_step: string | null;
  error_message: string | null;
  previous_task_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface TaskListResponse {
  items: Task[];
  total: number;
  page: number;
  per_page: number;
}

export interface CreateTaskRequest {
  repo_url: string;
}
