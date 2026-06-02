import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GitHubUrlInfo:
    owner: str
    name: str
    branch: str | None = None


GITHUB_URL_PATTERN = re.compile(
    r"^https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?(?:/tree/([^/]+))?(?:/.*)?$"
)


def parse_github_url(url: str) -> GitHubUrlInfo:
    if "github.com" not in url:
        raise ValueError("URL must be a GitHub URL")

    match = GITHUB_URL_PATTERN.match(url)
    if not match:
        raise ValueError(f"GitHub URL could not be parsed: {url}")

    owner, name, branch = match.group(1), match.group(2), match.group(3)
    return GitHubUrlInfo(owner=owner, name=name, branch=branch)
