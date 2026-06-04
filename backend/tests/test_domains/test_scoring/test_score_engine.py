"""Tests for the scoring engine module."""

import pytest

from app.domains.scoring.score_engine import (
    WEIGHTS,
    compute_maturity_level,
    compute_scores,
    score_community,
    score_engineering,
    score_tech_stack,
)


class TestComputeMaturityLevel:
    def test_initial_level(self):
        assert compute_maturity_level(0) == "initial"
        assert compute_maturity_level(25) == "initial"

    def test_developing_level(self):
        assert compute_maturity_level(26) == "developing"
        assert compute_maturity_level(50) == "developing"

    def test_maturing_level(self):
        assert compute_maturity_level(51) == "maturing"
        assert compute_maturity_level(75) == "maturing"

    def test_advanced_level(self):
        assert compute_maturity_level(76) == "advanced"
        assert compute_maturity_level(90) == "advanced"

    def test_excellent_level(self):
        assert compute_maturity_level(91) == "excellent"
        assert compute_maturity_level(100) == "excellent"


class TestScoreCommunity:
    def test_no_repo_data(self):
        result = score_community(None)
        assert result["score"] == 0
        assert result["details"]["reason"] == "No repository data"

    def test_high_stars(self):
        repo = {"stars": 50000, "forks": 10000, "watchers": 5000, "open_issues": 50}
        result = score_community(repo)
        assert result["score"] > 60
        assert result["details"]["stars_score"] == 100

    def test_low_stars(self):
        repo = {"stars": 5, "forks": 1, "watchers": 0, "open_issues": 0}
        result = score_community(repo)
        assert result["score"] < 30

    def test_high_issue_ratio_penalty(self):
        repo = {"stars": 100, "forks": 10, "watchers": 5, "open_issues": 50}
        result = score_community(repo)
        assert result["details"]["issues_score"] == 15

    def test_low_issue_ratio(self):
        repo = {"stars": 1000, "forks": 100, "watchers": 50, "open_issues": 20}
        result = score_community(repo)
        assert result["details"]["issues_score"] == 70


class TestScoreTechStack:
    def test_no_analysis_data(self):
        result = score_tech_stack(None)
        assert result["score"] == 0

    def test_single_language(self):
        analysis = {"tech_stack": {"languages": {"Python": 100}, "frameworks": [], "build_tools": [], "package_managers": []}}
        result = score_tech_stack(analysis)
        assert result["score"] == 10  # 1 lang * 10

    def test_multiple_languages_and_frameworks(self):
        analysis = {
            "tech_stack": {
                "languages": {"Python": 50, "JavaScript": 30, "Go": 20},
                "frameworks": ["Django", "React"],
                "build_tools": ["webpack"],
                "package_managers": ["npm", "pip"],
            }
        }
        result = score_tech_stack(analysis)
        assert result["score"] >= 50

    def test_full_stack_bonus(self):
        analysis = {
            "tech_stack": {
                "languages": {"Python": 50, "TypeScript": 50},
                "frameworks": [],
                "build_tools": [],
                "package_managers": [],
            }
        }
        result = score_tech_stack(analysis)
        assert result["details"]["full_stack"] is True
        assert result["score"] >= 30  # 10 + 10 + 0 + 10 bonus


class TestScoreEngineering:
    def test_no_analysis_data(self):
        result = score_engineering(None)
        assert result["score"] == 0

    def test_full_engineering_score(self):
        analysis = {
            "engineering": {
                "has_readme": True,
                "has_contributing": True,
                "has_changelog": True,
                "has_license": True,
                "has_code_of_conduct": True,
                "test_framework": "pytest",
                "test_coverage_tool": "coverage",
                "ci_cd": ["GitHub Actions", "Jenkins"],
                "code_style": ["eslint", "prettier"],
                "has_dockerfile": True,
                "has_docker_compose": True,
            }
        }
        result = score_engineering(analysis)
        # doc=30, testing=25, ci_cd=20, style=10, docker=15 = 100
        assert result["score"] == 100

    def test_no_engineering_practices(self):
        analysis = {
            "engineering": {
                "has_readme": False,
                "has_contributing": False,
                "has_changelog": False,
                "has_license": False,
                "has_code_of_conduct": False,
                "test_framework": None,
                "test_coverage_tool": None,
                "ci_cd": [],
                "code_style": [],
                "has_dockerfile": False,
                "has_docker_compose": False,
            }
        }
        result = score_engineering(analysis)
        assert result["score"] == 0
        assert result["details"]["documentation"] == 0

    def test_partial_engineering(self):
        analysis = {
            "engineering": {
                "has_readme": True,
                "has_contributing": False,
                "has_changelog": False,
                "has_license": True,
                "has_code_of_conduct": False,
                "test_framework": "pytest",
                "test_coverage_tool": None,
                "ci_cd": ["GitHub Actions"],
                "code_style": [],
                "has_dockerfile": True,
                "has_docker_compose": False,
            }
        }
        result = score_engineering(analysis)
        # doc=12, testing=15, ci_cd=10, style=0, docker=10 = 47
        assert result["score"] == 47


class TestComputeScores:
    def test_all_none_data(self):
        result = compute_scores(None, None, None, None, None)
        assert result["overall_score"] == 0
        assert result["maturity_level"] == "initial"
        assert len(result["dimensions"]) == len(WEIGHTS)

    def test_high_performance_project(self):
        repo = {"stars": 50000, "forks": 10000, "watchers": 5000, "open_issues": 50}
        analysis = {
            "tech_stack": {"languages": {"Python": 50, "TypeScript": 30, "Go": 20}, "frameworks": ["FastAPI", "React"], "build_tools": ["webpack"], "package_managers": ["npm", "pip"]},
            "engineering": {"has_readme": True, "has_contributing": True, "has_changelog": True, "has_license": True, "has_code_of_conduct": True, "test_framework": "pytest", "test_coverage_tool": "coverage", "ci_cd": ["GitHub Actions", "Jenkins"], "code_style": ["eslint", "prettier"], "has_dockerfile": True, "has_docker_compose": True},
        }
        quality = {"overall_score": 95}
        security = {"overall_score": 95}
        ai = {"overall_score": 80, "has_ai_components": True}

        result = compute_scores(repo, analysis, quality, security, ai)
        assert result["overall_score"] >= 70
        assert result["maturity_level"] in ("maturing", "advanced", "excellent")

    def test_low_performance_project(self):
        repo = {"stars": 0, "forks": 0, "watchers": 0, "open_issues": 0}
        analysis = {
            "tech_stack": {"languages": {"Python": 100}, "frameworks": [], "build_tools": [], "package_managers": []},
            "engineering": {"has_readme": False, "has_contributing": False, "has_changelog": False, "has_license": False, "has_code_of_conduct": False, "test_framework": None, "test_coverage_tool": None, "ci_cd": [], "code_style": [], "has_dockerfile": False, "has_docker_compose": False},
        }
        quality = {"overall_score": 10}
        security = {"overall_score": 20}
        ai = {"overall_score": 0}

        result = compute_scores(repo, analysis, quality, security, ai)
        assert result["overall_score"] < 30
        assert result["maturity_level"] == "initial"

    def test_dimension_names(self):
        result = compute_scores(None, None, None, None, None)
        dim_names = {d["name"] for d in result["dimensions"]}
        expected = {"community_activity", "tech_stack", "engineering_standards", "code_quality", "security", "ai_readiness"}
        assert dim_names == expected

    def test_weights_sum_to_one(self):
        total = sum(WEIGHTS.values())
        assert abs(total - 1.0) < 0.001

    def test_score_custom_with_overall(self):
        from app.domains.scoring.score_engine import score_custom
        scorer = score_custom("test", 50)
        result = scorer({"overall_score": 80})
        assert result["score"] == 80

    def test_score_custom_no_data(self):
        from app.domains.scoring.score_engine import score_custom
        scorer = score_custom("test", 50)
        result = scorer(None)
        assert result["score"] == 0

    def test_score_custom_default(self):
        from app.domains.scoring.score_engine import score_custom
        scorer = score_custom("test", 50)
        result = scorer({"other_field": 100})
        assert result["score"] == 50
