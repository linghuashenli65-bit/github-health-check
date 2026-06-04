import logging

from httpx import AsyncClient, Timeout

from app.core.config import settings
from app.core.exceptions import GitHubRateLimitError, GitHubRepoNotFoundError

logger = logging.getLogger(__name__)


class GitHubService:
    def __init__(self, client: AsyncClient | None = None):
        self._client = client

    async def _get_client(self) -> AsyncClient:
        if self._client is None:
            headers = {"Accept": "application/vnd.github.v3+json"}
            if settings.github_token:
                headers["Authorization"] = "Bearer {}".format(settings.github_token)
                logger.info("GitHubService: 使用认证 token")
            else:
                logger.warning("GitHubService: 未配置 token，使用未认证请求")
            self._client = AsyncClient(
                base_url="https://api.github.com",
                headers=headers,
                timeout=Timeout(30.0),
            )
        return self._client

    def _check_response(self, resp, owner: str, name: str):
        if resp.status_code != 200:
            rl_remaining = resp.headers.get("X-RateLimit-Remaining", "?")
            rl_limit = resp.headers.get("X-RateLimit-Limit", "?")
            logger.warning(
                "GitHub %s for %s/%s — RateLimit: %s/%s, Body: %s",
                resp.status_code, owner, name,
                rl_remaining, rl_limit,
                resp.text[:200],
            )
        if resp.status_code == 404:
            raise GitHubRepoNotFoundError(owner, name)
        if resp.status_code == 403:
            raise GitHubRateLimitError()
        resp.raise_for_status()

    async def fetch_repository(self, owner: str, name: str) -> dict:
        client = await self._get_client()
        logger.info("fetch_repository: requesting /repos/%s/%s with headers=%s",
                    owner, name, client.headers)
        resp = await client.get(f"/repos/{owner}/{name}")
        logger.info("fetch_repository: status=%s, rate-limit-remaining=%s",
                    resp.status_code, resp.headers.get("X-RateLimit-Remaining", "?"))
        self._check_response(resp, owner, name)
        return resp.json()

    async def fetch_community_metrics(self, owner: str, name: str) -> dict:
        client = await self._get_client()

        resp = await client.get(f"/repos/{owner}/{name}")
        self._check_response(resp, owner, name)
        data = resp.json()

        # Count open PRs via search API
        search_resp = await client.get(
            "/search/issues",
            params={"q": f"repo:{owner}/{name}+type:pr+state:open"},
        )
        pr_count = 0
        if search_resp.status_code == 200:
            pr_count = search_resp.json().get("total_count", 0)

        return {
            "stars": data.get("stargazers_count", 0),
            "forks": data.get("forks_count", 0),
            "watchers": data.get("subscribers_count", 0),
            "open_issues": data.get("open_issues_count", 0),
            "open_prs": pr_count,
            "subscribers_count": data.get("subscribers_count"),
        }
