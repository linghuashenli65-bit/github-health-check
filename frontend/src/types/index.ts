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

export interface Repository {
  id: string;
  task_id: string;
  owner: string;
  name: string;
  full_name: string;
  description: string | null;
  default_branch: string;
  license_name: string | null;
  stars: number;
  forks: number;
  watchers: number;
  open_issues: number;
  language: string | null;
  repo_created_at: string | null;
  repo_updated_at: string | null;
  fetched_at: string;
}

export interface TechStack {
  languages: Record<string, number>;
  frameworks: string[];
  build_tools: string[];
  package_managers: string[];
  dependencies: Record<string, string[]>;
}

export interface Engineering {
  test_framework: string | null;
  test_coverage_tool: string | null;
  has_readme: boolean;
  has_contributing: boolean;
  has_changelog: boolean;
  has_code_of_conduct: boolean;
  has_license: boolean;
  ci_cd: string[];
  code_style: string[];
  has_dockerfile: boolean;
  has_docker_compose: boolean;
  has_docs_directory: boolean;
}

export interface CodeQuality {
  overall_score: number;
  file_sizes: {
    small_files: number;
    medium_files: number;
    large_files: number;
    very_large_files: number;
    total_files: number;
    total_size_bytes: number;
    average_file_size_bytes: number;
  } | null;
  code_organization: {
    total_directories: number;
    max_depth: number;
    average_depth: number;
    crowded_directories: { path: string; file_count: number }[];
    test_directory_count: number;
    test_file_count: number;
  } | null;
  technical_debt: {
    total_count: number;
    items: { file: string; line: number; pattern: string; text: string }[];
    by_pattern: Record<string, number>;
  } | null;
  total_source_files: number;
}

export interface Security {
  overall_score: number;
  secrets_count: number;
  dangerous_patterns: {
    high_risk: { file: string; line: number; type: string; risk: string; description: string }[];
    medium_risk: { file: string; line: number; type: string; risk: string; description: string }[];
    total: number;
    by_type: Record<string, number>;
  } | null;
  dependency_issues_count: number;
  dependency_issues: {
    package: string;
    current_version: string;
    vulnerability: string;
    severity: string;
    type: string;
  }[];
  security_config: {
    has_security_config: boolean;
    files_found: string[];
  } | null;
  has_security_issues: boolean;
}

export interface AIAnalysis {
  has_ai_components: boolean;
  frameworks: { name: string; category: string; version: string }[];
  source_patterns: {
    categories: Record<string, { file: string; pattern_name: string }[]>;
    total_matches: number;
  } | null;
  model_files: { count: number; files: { path: string; size_bytes: number }[]; total_size_bytes: number } | null;
  ai_config: { has_ai_config: boolean; config_files: string[]; indicators: string[] } | null;
  capabilities: string[];
  ai_readiness_score: number;
}

export interface DimensionScore {
  name: string;
  score: number;
  weight: number;
  weighted_score: number;
  details: Record<string, unknown> | null;
}

export interface Score {
  id: string;
  task_id: string;
  overall_score: number;
  maturity_level: string;
  dimensions: DimensionScore[];
  scored_at: string;
}

export interface InterviewQuestion {
  category: string;
  question: string;
  difficulty: string;
  relevance: string;
  source: string | null;
}

export interface TechnicalSkillScore {
  skill: string;
  score: number;
  description: string;
}

export interface RecruitmentEvaluation {
  overall_recommendation: string;
  technical_summary: string;
  role_fit: string[];
  strengths: string[];
  concerns: string[];
  skill_scores: TechnicalSkillScore[];
  recommended_roles: string[];
}

export interface AIReview {
  id: string;
  task_id: string;
  interview_questions: InterviewQuestion[];
  recruitment_evaluation: RecruitmentEvaluation | null;
  reviewed_at: string;
}

export interface Suggestion {
  category: string;
  priority: string;
  title: string;
  description: string;
  impact: string;
}

export interface Report {
  id: string;
  task_id: string;
  report_data: Record<string, unknown>;
  generated_at: string;
}

export interface Analysis {
  id: string;
  task_id: string;
  tech_stack: TechStack;
  engineering: Engineering;
  code_quality: CodeQuality | null;
  security: Security | null;
  ai_analysis: AIAnalysis | null;
  analyzed_at: string;
}
