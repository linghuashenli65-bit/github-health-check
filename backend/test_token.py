"""Test GitHubService exactly as the worker uses it."""
import asyncio
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

from app.domains.github.service import GitHubService
from app.core.config import settings

print(f"Token from settings: {settings.github_token[:12]}...")
print(f"Token length: {len(settings.github_token) if settings.github_token else 0}")

async def test():
    svc = GitHubService()
    try:
        data = await svc.fetch_repository("pallets", "flask")
        print(f"SUCCESS: {data.get('full_name')}, stars={data.get('stargazers_count')}")
    except Exception as e:
        print(f"FAILED: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(test())
