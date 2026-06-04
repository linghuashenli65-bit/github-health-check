"""Unified exception hierarchy for the application.

All domain and API exceptions inherit from AppError, which carries
a machine-readable code, a human-readable message, and an HTTP status.
A single FastAPI exception handler (registered in main.py) converts
any AppError to the matching JSON response.
"""

from typing import Any


class AppError(Exception):
    """Base exception for all application-level errors.

    Subclasses set ``code``, ``message``, and ``http_status`` so that
    the global exception handler can produce a consistent response body.
    """

    code: str = "INTERNAL_ERROR"
    message: str = "服务器内部错误"
    http_status: int = 500

    def __init__(self, message: str | None = None, detail: Any = None):
        if message is not None:
            self.message = message
        self.detail = detail
        super().__init__(self.message)


# ---------------------------------------------------------------------------
# 404 — Not Found
# ---------------------------------------------------------------------------

class NotFoundError(AppError):
    """Resource not found (generic 404)."""

    http_status = 404


class TaskNotFoundError(NotFoundError):
    code = "TASK_NOT_FOUND"
    message = "任务不存在"


class RepositoryNotFoundError(NotFoundError):
    code = "REPOSITORY_NOT_FOUND"
    message = "仓库信息不存在"


class AnalysisNotFoundError(NotFoundError):
    code = "ANALYSIS_NOT_FOUND"
    message = "分析结果不存在"


class ScoreNotFoundError(NotFoundError):
    code = "SCORE_NOT_FOUND"
    message = "评分结果不存在，任务可能尚未完成评分阶段"


class AIReviewNotFoundError(NotFoundError):
    code = "AI_REVIEW_NOT_FOUND"
    message = "AI 评价不存在，任务可能尚未完成评分阶段"


class ReportNotFoundError(NotFoundError):
    code = "REPORT_NOT_FOUND"
    message = "报告不存在，任务可能尚未完成"


# ---------------------------------------------------------------------------
# 422 — Validation
# ---------------------------------------------------------------------------

class ValidationError(AppError):
    """Request validation failed."""

    http_status = 422


class InvalidGitHubUrlError(ValidationError):
    code = "INVALID_URL"
    message = "无效的 GitHub 仓库地址"

    def __init__(self, repo_url: str, reason: str | None = None):
        self.repo_url = repo_url
        msg = self.message
        if reason:
            msg = f"{msg}: {reason}"
        super().__init__(message=msg, detail={"repo_url": repo_url})


# ---------------------------------------------------------------------------
# 409 — Conflict
# ---------------------------------------------------------------------------

class ConflictError(AppError):
    """Resource conflict."""

    http_status = 409


# ---------------------------------------------------------------------------
# 502 / 503 — External services
# ---------------------------------------------------------------------------

class ExternalServiceError(AppError):
    """Downstream service call failed."""

    http_status = 502


class GitHubAPIError(ExternalServiceError):
    """GitHub API returned an error."""

    code = "GITHUB_API_ERROR"

    def __init__(self, message: str = "GitHub API 调用失败", status_code: int | None = None):
        self.status_code = status_code
        super().__init__(message=message)


class GitHubRepoNotFoundError(GitHubAPIError):
    code = "GITHUB_REPO_NOT_FOUND"
    http_status = 404

    def __init__(self, owner: str, name: str):
        self.owner = owner
        self.name = name
        super().__init__(message=f"GitHub 仓库 {owner}/{name} 不存在", status_code=404)


class GitHubRateLimitError(GitHubAPIError):
    code = "GITHUB_RATE_LIMIT"
    http_status = 429

    def __init__(self):
        super().__init__(message="GitHub API 请求频率超限，请稍后重试", status_code=429)


class LLMAPIError(ExternalServiceError):
    """LLM / AI API call failed."""

    code = "LLM_API_ERROR"
    message = "AI 服务调用失败，将使用规则引擎兜底"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def not_found_or_raise(
    result: Any,
    exc_class: type[NotFoundError] = NotFoundError,
    message: str | None = None,
) -> Any:
    """If *result* is None, raise *exc_class*; otherwise return it."""
    if result is None:
        raise exc_class(message=message)
    return result
