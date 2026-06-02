import pytest
from app.domains.github.parser import parse_github_url, GitHubUrlInfo


def test_parse_valid_github_url():
    """Given a valid GitHub URL, When parsed, Then owner and repo are extracted."""
    result = parse_github_url("https://github.com/owner/repo")
    assert result == GitHubUrlInfo(owner="owner", name="repo", branch=None)


def test_parse_url_with_branch():
    """Given a GitHub URL with branch, When parsed, Then branch is extracted."""
    result = parse_github_url("https://github.com/owner/repo/tree/main")
    assert result == GitHubUrlInfo(owner="owner", name="repo", branch="main")


def test_parse_invalid_url_not_github():
    """Given a non-GitHub URL, When parsed, Then ValueError is raised."""
    with pytest.raises(ValueError, match="must be a GitHub URL"):
        parse_github_url("https://gitlab.com/owner/repo")


def test_parse_invalid_url_missing_repo():
    """Given a GitHub URL without repo, When parsed, Then ValueError is raised."""
    with pytest.raises(ValueError, match="could not be parsed"):
        parse_github_url("https://github.com/owner")


def test_parse_url_with_git_suffix():
    """Given a GitHub URL with .git suffix, When parsed, Then owner and repo are extracted."""
    result = parse_github_url("https://github.com/owner/repo.git")
    assert result == GitHubUrlInfo(owner="owner", name="repo", branch=None)
