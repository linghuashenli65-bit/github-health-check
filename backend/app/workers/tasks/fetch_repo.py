import asyncio


async def fetch_repo(ctx: dict) -> dict:
    update_status = ctx.get("update_status")

    await update_status(ctx, "fetching", 10, "正在获取仓库信息...")
    await asyncio.sleep(0.1)

    await update_status(ctx, "fetching", 25, "正在克隆仓库代码...")
    await asyncio.sleep(0.1)

    return {
        "status": "completed",
        "repo_info": {
            "owner": "unknown",
            "name": "unknown",
            "stars": 0,
            "forks": 0,
        },
    }
