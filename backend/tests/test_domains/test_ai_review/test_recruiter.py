"""Tests for the recruitment evaluation generator."""

import pytest

from app.domains.ai_review.recruiter import generate_recruitment_evaluation


class TestGenerateRecruitmentEvaluation:
    def test_minimal_data(self):
        result = generate_recruitment_evaluation(None, None, None, None, None, None)
        assert "overall_recommendation" in result
        assert "technical_summary" in result
        assert "role_fit" in result
        assert "strengths" in result
        assert "concerns" in result
        assert "skill_scores" in result
        assert "recommended_roles" in result

    def test_high_score_recommendation(self):
        score = {"overall_score": 85, "maturity_level": "advanced", "dimensions": []}
        result = generate_recruitment_evaluation(None, None, None, None, None, score)
        assert "强烈推荐" in result["overall_recommendation"]

    def test_medium_score_recommendation(self):
        score = {"overall_score": 60, "maturity_level": "maturing", "dimensions": []}
        result = generate_recruitment_evaluation(None, None, None, None, None, score)
        assert "推荐" in result["overall_recommendation"]

    def test_low_score_recommendation(self):
        score = {"overall_score": 20, "maturity_level": "initial", "dimensions": []}
        result = generate_recruitment_evaluation(None, None, None, None, None, score)
        assert "审慎评估" in result["overall_recommendation"]

    def test_strengths_from_frameworks_and_testing(self):
        analysis = {
            "tech_stack": {"languages": {}, "frameworks": ["React", "FastAPI"]},
            "engineering": {"test_framework": "pytest", "ci_cd": ["GitHub Actions"], "has_dockerfile": True, "has_readme": True},
        }
        score = {"overall_score": 75, "maturity_level": "maturing", "dimensions": [
            {"name": "engineering_standards", "score": 80},
        ]}
        result = generate_recruitment_evaluation(None, analysis, None, None, None, score)
        assert len(result["strengths"]) > 0
        assert "React" in str(result["strengths"])

    def test_concerns_from_issues(self):
        quality = {"technical_debt": {"total_count": 20}}
        security = {"secrets_count": 3, "dependency_issues_count": 5}
        score = {"overall_score": 40, "maturity_level": "developing", "dimensions": []}
        result = generate_recruitment_evaluation(None, None, quality, security, None, score)
        assert len(result["concerns"]) > 0
        assert "20" in str(result["concerns"])

    def test_no_concerns_when_clean(self):
        analysis = {
            "tech_stack": {"languages": {}, "frameworks": []},
            "engineering": {"test_framework": "pytest", "ci_cd": ["GitHub Actions"]},
        }
        quality = {"technical_debt": {"total_count": 0}}
        security = {"secrets_count": 0, "dependency_issues_count": 0}
        score = {"overall_score": 90, "maturity_level": "advanced", "dimensions": []}
        result = generate_recruitment_evaluation(None, analysis, quality, security, None, score)
        assert "未发现明显问题" in result["concerns"]

    def test_recommended_roles_include_languages(self):
        analysis = {
            "tech_stack": {"languages": {"Python": 80, "TypeScript": 20}, "frameworks": []},
            "engineering": {},
        }
        score = {"overall_score": 60, "maturity_level": "developing", "dimensions": []}
        result = generate_recruitment_evaluation(None, analysis, None, None, None, score)
        assert "后端工程师" in result["recommended_roles"]
        assert "前端工程师" in result["recommended_roles"]
        assert "全栈工程师" in result["recommended_roles"]

    def test_skill_scores_include_engineering(self):
        analysis = {
            "tech_stack": {"languages": {"Python": 100}, "frameworks": []},
            "engineering": {"test_framework": "pytest"},
        }
        dims = [
            {"name": "tech_stack", "score": 60},
            {"name": "engineering_standards", "score": 70},
            {"name": "code_quality", "score": 50},
            {"name": "security", "score": 80},
        ]
        score = {"overall_score": 65, "maturity_level": "maturing", "dimensions": dims}
        result = generate_recruitment_evaluation(None, analysis, None, None, None, score)
        assert len(result["skill_scores"]) >= 3

    def test_ai_skill_score(self):
        analysis = {
            "tech_stack": {"languages": {"Python": 100}, "frameworks": []},
            "engineering": {},
        }
        ai = {"has_ai_components": True, "frameworks": [{"name": "LangChain"}], "capabilities": ["RAG"]}
        dims = [
            {"name": "tech_stack", "score": 60},
            {"name": "ai_readiness", "score": 45},
        ]
        score = {"overall_score": 55, "maturity_level": "maturing", "dimensions": dims}
        result = generate_recruitment_evaluation(None, analysis, None, None, ai, score)
        ai_skills = [s for s in result["skill_scores"] if s["skill"] == "AI/ML 能力"]
        assert len(ai_skills) > 0

    def test_role_fit_for_ai_projects(self):
        analysis = {
            "tech_stack": {"languages": {"Python": 100}, "frameworks": []},
            "engineering": {},
        }
        ai = {"has_ai_components": True, "frameworks": [], "capabilities": []}
        score = {"overall_score": 60, "maturity_level": "developing", "dimensions": []}
        result = generate_recruitment_evaluation(None, analysis, None, None, ai, score)
        assert "AI 项目经验丰富" in str(result["role_fit"])

    def test_technical_summary(self):
        analysis = {
            "tech_stack": {"languages": {"Python": 100, "JavaScript": 80}, "frameworks": ["FastAPI", "React"]},
            "engineering": {},
        }
        score = {"overall_score": 75, "maturity_level": "maturing", "dimensions": []}
        result = generate_recruitment_evaluation(None, analysis, None, None, None, score)
        summary = result["technical_summary"]
        assert "Python" in summary
        assert "FastAPI" in summary
        assert "75" in summary
