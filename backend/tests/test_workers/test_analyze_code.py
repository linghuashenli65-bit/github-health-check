import pytest
from httpx import AsyncClient, MockTransport, Response

from app.domains.github.contents_service import GitHubContentsService
from app.workers.tasks.analyze_code import analyze_code


@pytest.mark.asyncio
async def test_analyze_code_returns_analysis():
    """Given a task context, When analyze_code runs, Then it returns analysis data."""
    updates = {}

    async def update_status(ctx, status, progress, current_step=None, error=None):
        updates["status"] = status
        updates["progress"] = progress

    async def handler(request):
        if "git/trees" in str(request.url):
            return Response(200, json={
                "sha": "abc",
                "tree": [
                    {"path": "src/main.py", "type": "blob"},
                    {"path": "README.md", "type": "blob"},
                    {"path": "package.json", "type": "blob"},
                    {"path": "requirements.txt", "type": "blob"},
                ],
                "truncated": False,
            })
        if "contents/package.json" in str(request.url):
            return Response(200, json={
                "content": "ewogICJuYW1lIjogInRlc3QiLAogICJkZXBlbmRlbmNpZXMiOiB7InJlYWN0IjogIl4xOCJ9Cn0=",
                "encoding": "base64",
            })
        if "contents/requirements.txt" in str(request.url):
            return Response(200, json={
                "content": "ZmFzdGFwaT09MC4xMTUuMApzdXZpaW9yPT0wLjMyLjAK",
                "encoding": "base64",
            })
        return Response(200, json={"name": "test", "content": ""})

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        contents_service = GitHubContentsService(client=client)
        ctx = {
            "update_status": update_status,
            "task_id": "test-456",
            "state": {
                "repo_info": {"owner": "owner", "name": "repo"},
            },
            "contents_service": contents_service,
        }
        result = await analyze_code(ctx)
        assert result["status"] == "completed"
        assert "analysis" in result
        assert "languages" in result["analysis"]
        assert "frameworks" in result["analysis"]
        assert result["analysis"]["languages"].get("Python", 0) > 0
        assert result["analysis"]["frameworks"] is not None
