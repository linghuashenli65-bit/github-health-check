import asyncio


async def generate_score(ctx: dict) -> dict:
    update_status = ctx.get("update_status")

    await update_status(ctx, "scoring", 70, "正在计算综合评分...")
    await asyncio.sleep(0.1)

    return {
        "status": "completed",
        "score": {
            "total": 0,
            "maturity": 0,
            "quality": 0,
            "activity": 0,
        },
    }
