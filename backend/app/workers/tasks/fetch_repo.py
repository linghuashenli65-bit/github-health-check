from datetime import datetime, timezone

from app.domains.github.parser import parse_github_url
from app.domains.github.repository import GitHubRepository
from app.domains.github.service import GitHubService


def _parse_naive(raw: str | None) -> datetime | None:
    """Parse a GitHub ISO-8601 timestamp string to a naive UTC datetime.

    All repo timestamps are stored as naive UTC — asyncpg rejects
    timezone-aware values for TIMESTAMP WITHOUT TIME ZONE columns.
    """
    if not raw:
        return None
    return datetime.fromisoformat(raw.replace("Z", "+00:00")).replace(tzinfo=None)


async def fetch_repo(ctx: dict) -> dict:
    update_status = ctx.get("update_status")
    task_id = ctx.get("task_id")
    repo_url = ctx.get("repo_url")
    github_service = ctx.get("github_service", GitHubService())

    await update_status(ctx, "fetching", 10, "正在获取仓库信息...")

    info = parse_github_url(repo_url)
    repo_data = await github_service.fetch_repository(info.owner, info.name)

    await update_status(ctx, "fetching", 60, "正在保存仓库数据...")

    # Save to database if session is available
    session = ctx.get("session")
    if session is not None:
        repo_repo = GitHubRepository(session)
        await repo_repo.create(
            task_id=task_id,
            owner=info.owner,
            name=info.name,
            full_name=repo_data.get("full_name", f"{info.owner}/{info.name}"),
            description=repo_data.get("description"),
            default_branch=repo_data.get("default_branch", "main"),
            license_name=(
                repo_data["license"]["spdx_id"]
                if repo_data.get("license") and repo_data["license"].get("spdx_id")
                else None
            ),
            stars=repo_data.get("stargazers_count", 0),
            forks=repo_data.get("forks_count", 0),
            watchers=repo_data.get("subscribers_count", 0),
            open_issues=repo_data.get("open_issues_count", 0),
            language=repo_data.get("language"),
            repo_created_at=_parse_naive(repo_data.get("created_at")),
            repo_updated_at=_parse_naive(repo_data.get("updated_at")),
        )

    await update_status(ctx, "fetching", 90, "仓库信息获取完成")

    return {
        "status": "completed",
        "repo_info": {
            "owner": info.owner,
            "name": info.name,
            "default_branch": repo_data.get("default_branch", "main"),
            "stars": repo_data.get("stargazers_count", 0),
            "forks": repo_data.get("forks_count", 0),
        },
    }
