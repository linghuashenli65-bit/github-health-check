from app.domains.analysis.repository import AnalysisRepository
from app.domains.ai_review.interviewer import generate_interview_questions
from app.domains.ai_review.recruiter import generate_recruitment_evaluation
from app.domains.ai_review.repository import AIReviewRepository
from app.domains.github.repository import GitHubRepository
from app.domains.scoring.repository import ScoreRepository
from app.domains.scoring.score_engine import compute_scores


async def generate_score(ctx: dict) -> dict:
    update_status = ctx.get("update_status")
    task_id = ctx.get("task_id")
    repo_url = ctx.get("repo_url")

    await update_status(ctx, "scoring", 70, "正在计算综合评分...")

    session = ctx.get("session")
    if session is None:
        return {"status": "failed", "error": "No session available"}

    # Fetch repo data
    repo_repo = GitHubRepository(session)
    repo_data = await repo_repo.get_by_task_id(task_id)
    repo_dict = None
    if repo_data:
        repo_dict = {
            "stars": repo_data.stars,
            "forks": repo_data.forks,
            "watchers": repo_data.watchers,
            "open_issues": repo_data.open_issues,
            "description": repo_data.description,
            "language": repo_data.language,
        }

    # Fetch analysis data
    analysis_repo = AnalysisRepository(session)
    analysis_result = await analysis_repo.get_by_task_id(task_id)
    analysis_dict = None
    quality_result = None
    security_result = None
    ai_result = None
    if analysis_result:
        analysis_dict = {
            "tech_stack": analysis_result.tech_stack,
            "engineering": analysis_result.engineering,
        }
        quality_result = analysis_result.code_quality
        security_result = analysis_result.security
        ai_result = analysis_result.ai_analysis

    # Compute scores
    score_data = compute_scores(
        repo=repo_dict,
        analysis=analysis_dict,
        quality_result=quality_result,
        security_result=security_result,
        ai_result=ai_result,
    )

    # Save score to database
    score_repo = ScoreRepository(session)
    await score_repo.create(
        task_id=task_id,
        overall_score=score_data["overall_score"],
        maturity_level=score_data["maturity_level"],
        dimensions=score_data["dimensions"],
    )

    await update_status(ctx, "scoring", 80, "正在生成面试评价...")

    # Generate AI review (interview + recruitment)
    interview_questions = generate_interview_questions(
        repo=repo_dict,
        analysis=analysis_dict,
        quality_result=quality_result,
        security_result=security_result,
        ai_result=ai_result,
    )

    recruitment_eval = generate_recruitment_evaluation(
        repo=repo_dict,
        analysis=analysis_dict,
        quality_result=quality_result,
        security_result=security_result,
        ai_result=ai_result,
        score_result=score_data,
    )

    # Save AI review
    ai_review_repo = AIReviewRepository(session)
    await ai_review_repo.create(
        task_id=task_id,
        interview_questions={"questions": interview_questions},
        recruitment_evaluation=recruitment_eval,
    )

    await update_status(ctx, "scoring", 90, "评分完成")

    return {
        "status": "completed",
        "score": {
            "overall_score": score_data["overall_score"],
            "maturity_level": score_data["maturity_level"],
            "dimensions": score_data["dimensions"],
        },
    }
