import calendar
import logging
from datetime import datetime, timezone

from app.domains.analysis.repository import AnalysisRepository
from app.domains.suggestions.generator import generate_suggestions
from app.domains.github.repository import GitHubRepository
from app.domains.report.repository import ReportRepository
from app.domains.scoring.repository import ScoreRepository
from app.domains.ai_review.repository import AIReviewRepository

logger = logging.getLogger(__name__)


def _to_timestamp(dt: datetime) -> float:
    """Convert any datetime (naive or aware) to a UTC POSIX timestamp.

    Avoids datetime subtraction entirely so tzinfo mismatches cannot
    cause TypeError.
    """
    if dt.tzinfo is None:
        return calendar.timegm(dt.utctimetuple()) + dt.microsecond / 1e6
    return dt.timestamp()


def _now_ts() -> float:
    """Current time as a UTC POSIX timestamp."""
    return datetime.now(timezone.utc).timestamp()


def _build_repo_section(repo_data) -> dict | None:
    if repo_data is None:
        return None
    created = repo_data.repo_created_at
    age = None
    if created:
        logger.info(
            "repo_created_at type=%s tzinfo=%s value=%r",
            type(created).__name__, created.tzinfo, created,
        )
        age = int((_now_ts() - _to_timestamp(created)) / 86400) // 365
    return {
        "owner": repo_data.owner,
        "name": repo_data.name,
        "full_name": repo_data.full_name,
        "description": repo_data.description,
        "default_branch": repo_data.default_branch,
        "language": repo_data.language,
        "license_name": repo_data.license_name,
        "stars": repo_data.stars,
        "forks": repo_data.forks,
        "watchers": repo_data.watchers,
        "open_issues": repo_data.open_issues,
        "repo_created_at": repo_data.repo_created_at.isoformat() if repo_data.repo_created_at else None,
        "repo_updated_at": repo_data.repo_updated_at.isoformat() if repo_data.repo_updated_at else None,
        "repo_age_years": age,
    }


def _build_analysis_section(analysis_result) -> dict | None:
    if analysis_result is None:
        return None
    return {
        "tech_stack": analysis_result.tech_stack or {},
        "engineering": analysis_result.engineering or {},
        "code_quality": analysis_result.code_quality,
        "security": analysis_result.security,
        "ai_analysis": analysis_result.ai_analysis,
    }


def _build_score_section(score_result) -> dict | None:
    if score_result is None:
        return None
    return {
        "overall_score": score_result.overall_score,
        "maturity_level": score_result.maturity_level,
        "dimensions": score_result.dimensions,
        "scored_at": score_result.scored_at.isoformat() if score_result.scored_at else None,
    }


def _build_ai_review_section(ai_review_result) -> dict | None:
    if ai_review_result is None:
        return None
    return {
        "interview_questions": ai_review_result.interview_questions,
        "recruitment_evaluation": ai_review_result.recruitment_evaluation,
        "reviewed_at": ai_review_result.reviewed_at.isoformat() if ai_review_result.reviewed_at else None,
    }


async def generate_report(ctx: dict) -> dict:
    import traceback as _tb

    update_status = ctx.get("update_status")
    task_id = ctx.get("task_id")

    await update_status(ctx, "reporting", 90, "正在生成报告...")

    session = ctx.get("session")
    if session is None:
        return {"status": "failed", "error": "No session available"}

    try:
        # Fetch all data from upstream pipeline stages
        logger.info("[generate_report] step 1: fetching repo data")
        repo_repo = GitHubRepository(session)
        repo_data = await repo_repo.get_by_task_id(task_id)

        logger.info("[generate_report] step 2: fetching analysis data")
        analysis_repo = AnalysisRepository(session)
        analysis_result = await analysis_repo.get_by_task_id(task_id)

        logger.info("[generate_report] step 3: fetching score data")
        score_repo = ScoreRepository(session)
        score_result = await score_repo.get_by_task_id(task_id)

        logger.info("[generate_report] step 4: fetching ai_review data")
        ai_review_repo = AIReviewRepository(session)
        ai_review_result = await ai_review_repo.get_by_task_id(task_id)

        # Build sections
        logger.info("[generate_report] step 5: building repo section")
        repo_section = _build_repo_section(repo_data)

        logger.info("[generate_report] step 6: building analysis section")
        analysis_section = _build_analysis_section(analysis_result)

        logger.info("[generate_report] step 7: building score section")
        score_section = _build_score_section(score_result)

        logger.info("[generate_report] step 8: building ai_review section")
        ai_review_section = _build_ai_review_section(ai_review_result)

        # Generate improvement suggestions from all available data
        logger.info("[generate_report] step 9: generating suggestions")
        suggestions = generate_suggestions(repo_section, analysis_section, score_section, ai_review_section)

        # Compose comprehensive report data
        logger.info("[generate_report] step 10: composing report data")
        report_data = {
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            "repository": repo_section,
            "analysis": analysis_section,
            "score": score_section,
            "ai_review": ai_review_section,
            "suggestions": suggestions,
        }

        # Persist to database
        logger.info("[generate_report] step 11: persisting report to database")
        report_repo = ReportRepository(session)
        report = await report_repo.create(task_id=task_id, report_data=report_data)

        logger.info("[generate_report] step 12: updating status to completed")
        await update_status(ctx, "reporting", 95, "报告生成完成")

        return {
            "status": "completed",
            "report_url": f"/api/report/{task_id}",
            "report_id": report.id,
        }
    except Exception:
        logger.error(
            "[generate_report] FAILED at task %s:\n%s",
            task_id, _tb.format_exc(),
        )
        raise
