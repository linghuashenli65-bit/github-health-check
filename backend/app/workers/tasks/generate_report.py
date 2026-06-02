import asyncio


async def generate_report(ctx: dict) -> dict:
    update_status = ctx.get("update_status")

    await update_status(ctx, "reporting", 90, "正在生成报告...")
    await asyncio.sleep(0.1)

    return {
        "status": "completed",
        "report_url": f"/reports/{ctx.get('task_id')}",
    }
