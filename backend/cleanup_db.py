"""Clean all data from database tables."""
import asyncio
from sqlalchemy import text
from app.core.database import engine


async def cleanup():
    async with engine.begin() as conn:
        for table in ("ai_reviews", "reports", "score_results",
                       "analysis_results", "repositories", "tasks"):
            await conn.execute(text(f"DELETE FROM {table}"))
            print(f"  ✓ {table}")
    print("Database cleaned.")


asyncio.run(cleanup())
