import base64
import fnmatch
import logging
from typing import Any

from httpx import AsyncClient, Timeout

from app.core.config import settings

logger = logging.getLogger(__name__)


class GitHubContentsService:
    """Service for reading file contents from GitHub repos using the Contents API."""

    def __init__(self, client: AsyncClient | None = None):
        self._client = client
        self._tree_cache: dict[str, list[dict[str, Any]]] = {}

    async def _get_client(self) -> AsyncClient:
        if self._client is None:
            headers = {"Accept": "application/vnd.github.v3+json"}
            if settings.github_token:
                headers["Authorization"] = "Bearer {}".format(settings.github_token)
                logger.debug("GitHubContentsService: 使用认证 token")
            else:
                logger.warning("GitHubContentsService: 未配置 token，使用未认证请求")
            self._client = AsyncClient(
                base_url="https://api.github.com",
                headers=headers,
                timeout=Timeout(30.0),
            )
        return self._client

    async def get_file_tree(
        self, owner: str, name: str, branch: str = "main"
    ) -> list[dict[str, Any]]:
        """Get full file tree using Git Trees API (recursive).

        Tries the given branch first, then falls back to "main" → "master".
        """
        cache_key = f"{owner}/{name}/{branch}"
        if cache_key in self._tree_cache:
            return self._tree_cache[cache_key]

        client = await self._get_client()

        async def _try_fetch(br: str) -> list[dict[str, Any]]:
            resp = await client.get(
                f"/repos/{owner}/{name}/git/trees/{br}?recursive=1"
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("truncated"):
                    logger.warning(
                        "Tree for %s/%s@%s is truncated (too large) — "
                        "results may be incomplete",
                        owner, name, br,
                    )
                return data.get("tree", [])
            logger.info(
                "Git Trees API returned %d for %s/%s@%s",
                resp.status_code, owner, name, br,
            )
            return []

        branches_to_try = [branch]
        if branch != "main":
            branches_to_try.append("main")
        if branch != "master":
            branches_to_try.append("master")
        # Deduplicate while preserving order
        seen = set()
        unique_branches = []
        for b in branches_to_try:
            if b not in seen:
                seen.add(b)
                unique_branches.append(b)

        for br in unique_branches:
            tree = await _try_fetch(br)
            if tree:
                self._tree_cache[cache_key] = tree
                if br != branch:
                    logger.info(
                        "Used fallback branch '%s' for %s/%s (requested '%s')",
                        br, owner, name, branch,
                    )
                return tree

        return []

    async def file_exists(
        self, owner: str, name: str, path: str, branch: str = "main"
    ) -> bool:
        """Check if a file exists in the repo."""
        tree = await self.get_file_tree(owner, name, branch)
        return any(item.get("path") == path for item in tree)

    async def read_file(
        self, owner: str, name: str, path: str, branch: str = "main"
    ) -> str | None:
        """Read a file's content from the repo. Returns None if file doesn't exist."""
        client = await self._get_client()
        resp = await client.get(f"/repos/{owner}/{name}/contents/{path}", params={"ref": branch})
        if resp.status_code != 200:
            return None
        data = resp.json()
        if data.get("encoding") == "base64":
            content = data.get("content", "")
            return base64.b64decode(content).decode("utf-8", errors="replace")
        return data.get("content")

    async def find_files(
        self, owner: str, name: str, patterns: list[str], branch: str = "main"
    ) -> list[str]:
        """Find files matching glob patterns in the repo."""
        tree = await self.get_file_tree(owner, name, branch)
        matched = []
        for item in tree:
            if item.get("type") != "blob":
                continue
            path = item.get("path", "")
            for pattern in patterns:
                if fnmatch.fnmatch(path, pattern):
                    matched.append(path)
                    break
        return matched
