"""Tests for the rule-based suggestion generator."""

from app.domains.suggestions.generator import generate_suggestions


def test_no_data_returns_default_suggestions():
    """Given all None data, When generate_suggestions, Then defaults for missing items."""
    result = generate_suggestions(None, None, None, None)
    assert len(result) > 0
    titles = [s["title"] for s in result]
    assert "添加开源许可证" in titles
    assert "引入测试框架" in titles
    assert "配置 CI/CD 流水线" in titles


def test_empty_dicts_same_as_defaults():
    """Given empty dicts, When generate_suggestions, Then same as None defaults."""
    result = generate_suggestions({}, {}, {}, {})
    assert len(result) > 0
    titles = [s["title"] for s in result]
    assert "添加开源许可证" in titles


def test_secrets_critical():
    """Given secrets_count > 0, Then critical security suggestion."""
    result = generate_suggestions(None, {
        "security": {"secrets_count": 3, "dangerous_patterns": None, "dependency_issues_count": 0},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "移除硬编码密钥" in titles
    crit = [s for s in result if s["title"] == "移除硬编码密钥"][0]
    assert crit["priority"] == "critical"
    assert crit["category"] == "security"


def test_high_risk_dangerous_patterns():
    """Given high_risk patterns, Then critical security suggestion."""
    result = generate_suggestions(None, {
        "security": {
            "secrets_count": 0,
            "dangerous_patterns": {"high_risk": [{"type": "eval", "file": "app.py", "line": 10}], "total": 1},
            "dependency_issues_count": 0,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "修复高危安全模式" in titles


def test_dependency_issues_high():
    """Given dependency_issues_count > 0, Then high priority security suggestion."""
    result = generate_suggestions(None, {
        "security": {
            "secrets_count": 0, "dangerous_patterns": None,
            "dependency_issues_count": 5,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "更新存在漏洞的依赖" in titles
    s = [s for s in result if s["title"] == "更新存在漏洞的依赖"][0]
    assert s["priority"] == "high"


def test_no_license():
    """Given has_license=False, Then community suggestion to add license."""
    result = generate_suggestions(None, {
        "engineering": {"has_license": False},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "添加开源许可证" in titles


def test_has_license_no_suggestion():
    """Given has_license=True, Then no license suggestion."""
    result = generate_suggestions(None, {
        "engineering": {"has_license": True},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "添加开源许可证" not in titles


def test_contributing_guide_high_stars():
    """Given stars > 100 and no contributing guide, Then suggestion."""
    result = generate_suggestions(
        {"stars": 500},
        {"engineering": {"has_contributing": False}},
        None, None,
    )
    titles = [s["title"] for s in result]
    assert "添加贡献指南" in "".join(titles)


def test_no_contributing_suggestion_low_stars():
    """Given stars <= 100, Then no contributing guide suggestion."""
    result = generate_suggestions(
        {"stars": 50},
        {"engineering": {"has_contributing": False}},
        None, None,
    )
    titles = [s["title"] for s in result]
    assert "添加贡献指南" not in "".join(titles)


def test_no_test_framework():
    """Given no test_framework, Then engineering suggestion."""
    result = generate_suggestions(None, {
        "engineering": {"test_framework": None, "ci_cd": ["GitHub Actions"]},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "引入测试框架" in titles


def test_no_cicd():
    """Given empty ci_cd list, Then CI/CD suggestion."""
    result = generate_suggestions(None, {
        "engineering": {"test_framework": "pytest", "ci_cd": []},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "配置 CI/CD 流水线" in titles


def test_high_technical_debt():
    """Given total_count > 5, Then code_quality suggestion."""
    result = generate_suggestions(None, {
        "code_quality": {
            "technical_debt": {"total_count": 10, "items": []},
            "file_sizes": {}, "overall_score": 80,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "解决技术债务" in titles


def test_low_technical_debt_no_suggestion():
    """Given total_count <= 5, Then no tech debt suggestion."""
    result = generate_suggestions(None, {
        "code_quality": {
            "technical_debt": {"total_count": 3, "items": []},
            "file_sizes": {}, "overall_score": 80,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "解决技术债务" not in titles


def test_very_large_files():
    """Given very_large_files > 3, Then suggestion to split."""
    result = generate_suggestions(None, {
        "code_quality": {
            "file_sizes": {"very_large_files": 5},
            "technical_debt": None, "overall_score": 80,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "拆分超大文件" in titles


def test_crowded_directories():
    """Given crowded directories, Then code_quality suggestion."""
    result = generate_suggestions(None, {
        "code_quality": {
            "code_organization": {
                "crowded_directories": [{"path": "src/", "file_count": 30}],
            },
            "file_sizes": {}, "technical_debt": None, "overall_score": 80,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "优化目录结构" in titles


def test_low_quality_score():
    """Given overall_score < 50, Then quality improvement suggestion."""
    result = generate_suggestions(None, {
        "code_quality": {
            "overall_score": 35,
            "file_sizes": {}, "technical_debt": None,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "改善代码质量" in titles


def test_high_quality_score_no_suggestion():
    """Given overall_score >= 50, Then no quality improvement suggestion."""
    result = generate_suggestions(None, {
        "code_quality": {
            "overall_score": 75,
            "file_sizes": {}, "technical_debt": None,
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "改善代码质量" not in titles


def test_ai_low_readiness():
    """Given has_ai_components and ai_readiness_score < 40, Then AI suggestion."""
    result = generate_suggestions(None, {
        "ai_analysis": {
            "has_ai_components": True,
            "ai_readiness_score": 25,
            "capabilities": [],
            "frameworks": [{"name": "langchain", "category": "framework"}],
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "提升 AI 工程化水平" in titles


def test_ai_high_readiness_no_suggestion():
    """Given has_ai_components and score >= 40, Then no AI suggestion."""
    result = generate_suggestions(None, {
        "ai_analysis": {
            "has_ai_components": True,
            "ai_readiness_score": 60,
            "capabilities": ["rag"],
            "frameworks": [],
        },
    }, None, None)
    titles = [s["title"] for s in result]
    assert "提升 AI 工程化水平" not in titles


def test_no_docker():
    """Given no dockerfile, Then suggestion."""
    result = generate_suggestions(None, {
        "engineering": {"has_dockerfile": False, "test_framework": "pytest", "ci_cd": ["GA"], "has_license": True, "has_changelog": True},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "添加 Docker 支持" in titles


def test_no_changelog():
    """Given no changelog, Then suggestion."""
    result = generate_suggestions(None, {
        "engineering": {"has_changelog": False, "test_framework": "pytest", "ci_cd": ["GA"], "has_license": True},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "维护 CHANGELOG" in titles


def test_sorting_by_priority():
    """Given suggestions with mixed priorities, Then sorted critical > high > medium > low."""
    result = generate_suggestions(
        {"stars": 500},
        {
            "security": {"secrets_count": 1, "dangerous_patterns": None, "dependency_issues_count": 0},
            "engineering": {"has_contributing": False, "has_license": True,
                            "test_framework": "pytest", "ci_cd": ["GA"],
                            "has_dockerfile": False, "has_changelog": True, "has_code_of_conduct": True,
                            "has_docs_directory": True},
            "code_quality": {"overall_score": 80, "file_sizes": {}, "technical_debt": None},
        },
        None, None,
    )
    priorities = [s["priority"] for s in result]
    # Verify the first suggestion is "critical"
    assert priorities[0] == "critical"
    # Verify critical comes before high, high before medium, etc.
    seen = set()
    for p in priorities:
        if p == "critical":
            seen.add("critical")
        elif p == "high":
            assert "critical" in seen or len(seen) == 0  # high can come first if no critical
            seen.add("high")
        elif p == "medium":
            assert "high" in seen or "critical" in seen
            seen.add("medium")
        elif p == "low":
            seen.add("low")


def test_no_suggestions_for_perfect_project():
    """Given a project with everything in place, Then minimal suggestions."""
    result = generate_suggestions(
        {"stars": 50},
        {
            "engineering": {
                "has_license": True, "has_contributing": True, "has_changelog": True,
                "has_code_of_conduct": True, "has_readme": True, "has_docs_directory": True,
                "test_framework": "pytest", "ci_cd": ["GitHub Actions"],
                "has_dockerfile": True, "has_docker_compose": True,
            },
            "code_quality": {
                "overall_score": 85, "file_sizes": {"very_large_files": 1},
                "technical_debt": None,
            },
            "security": {"secrets_count": 0, "dangerous_patterns": None, "dependency_issues_count": 0},
        },
        {"dimensions": [{"name": "community_activity", "score": 80}]},
        None,
    )
    assert len(result) == 0


def test_community_score_low():
    """Given low community score and stars > 0, Then community suggestion."""
    result = generate_suggestions(
        {"stars": 200},
        {"engineering": {"has_license": True, "has_contributing": True}},
        {"dimensions": [{"name": "community_activity", "score": 30}]},
        None,
    )
    titles = [s["title"] for s in result]
    assert "改善社区活跃度" in titles


def test_code_of_conduct_with_stars():
    """Given stars > 50 and no code of conduct, Then suggestion."""
    result = generate_suggestions(
        {"stars": 100},
        {"engineering": {"has_code_of_conduct": False, "has_license": True,
                          "test_framework": "pytest", "ci_cd": ["GA"]}},
        None, None,
    )
    titles = [s["title"] for s in result]
    assert "添加行为准则" in "".join(titles)


def test_no_docs_directory():
    """Given has_docs_directory=False, Then low-priority suggestion."""
    result = generate_suggestions(None, {
        "engineering": {"has_docs_directory": False, "has_license": True,
                          "test_framework": "pytest", "ci_cd": ["GA"]},
    }, None, None)
    titles = [s["title"] for s in result]
    assert "创建文档目录" in titles
    s = [s for s in result if s["title"] == "创建文档目录"][0]
    assert s["priority"] == "low"
