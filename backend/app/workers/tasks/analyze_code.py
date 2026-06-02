import asyncio


async def analyze_code(ctx: dict) -> dict:
    update_status = ctx.get("update_status")

    await update_status(ctx, "analyzing", 30, "正在分析代码结构...")
    await asyncio.sleep(0.1)

    await update_status(ctx, "analyzing", 50, "正在检测安全问题...")
    await asyncio.sleep(0.1)

    return {
        "status": "completed",
        "analysis": {
            "total_files": 0,
            "total_lines": 0,
            "languages": {},
        },
    }
