"""Scoring engine: computes weighted scores from all analysis dimensions."""

from typing import Any

# Dimension weights (must sum to 1.0)
WEIGHTS: dict[str, float] = {
    "community_activity": 0.15,
    "tech_stack": 0.10,
    "engineering_standards": 0.20,
    "code_quality": 0.25,
    "security": 0.20,
    "ai_readiness": 0.10,
}

MATURITY_LEVELS: list[dict[str, Any]] = [
    {"min": 0, "max": 25, "level": "initial", "label": "初始", "description": "项目处于早期阶段，需要建立基础工程实践"},
    {"min": 26, "max": 50, "level": "developing", "label": "发展中", "description": "项目有一定基础，但仍需改进多个方面"},
    {"min": 51, "max": 75, "level": "maturing", "label": "成熟中", "description": "项目工程实践良好，具备较高成熟度"},
    {"min": 76, "max": 90, "level": "advanced", "label": "先进", "description": "项目工程实践优秀，接近行业领先水平"},
    {"min": 91, "max": 100, "level": "excellent", "label": "卓越", "description": "项目达到行业顶级工程水平"},
]

# Stars thresholds for scoring
STARS_SCORE_MAP = [
    (50000, 100), (10000, 90), (5000, 80), (1000, 60),
    (500, 50), (100, 35), (10, 20), (0, 5),
]


def compute_maturity_level(score: float) -> str:
    for m in MATURITY_LEVELS:
        if m["min"] <= score <= m["max"]:
            return m["level"]
    return "initial"


def score_community(repo: dict | None) -> dict[str, Any]:
    """Score community activity from repository data."""
    if not repo:
        return {"score": 0, "details": {"reason": "No repository data"}}

    stars = repo.get("stars", 0) or 0
    forks = repo.get("forks", 0) or 0
    watchers = repo.get("watchers", 0) or 0
    open_issues = repo.get("open_issues", 0) or 0

    # Stars score
    stars_score = 0
    for threshold, s in STARS_SCORE_MAP:
        if stars >= threshold:
            stars_score = s
            break

    # Forks score (proportion of stars)
    fork_ratio = forks / max(stars, 1)
    forks_score = min(fork_ratio * 100, 50)

    # Watchers score
    watchers_score = min(watchers / max(stars, 1) * 50, 30)

    # Issue health: low issues relative to stars is good
    issue_ratio = open_issues / max(stars, 1)
    if issue_ratio < 0.01:
        issues_score = 90
    elif issue_ratio < 0.05:
        issues_score = 70
    elif issue_ratio < 0.1:
        issues_score = 50
    elif issue_ratio < 0.2:
        issues_score = 30
    else:
        issues_score = 15

    total = round(stars_score * 0.4 + forks_score * 0.25 + watchers_score * 0.1 + issues_score * 0.25, 1)
    return {
        "score": min(total, 100),
        "details": {
            "stars_score": stars_score,
            "forks_score": forks_score,
            "watchers_score": watchers_score,
            "issues_score": issues_score,
            "stars": stars,
            "forks": forks,
        },
    }


def score_tech_stack(analysis: dict | None) -> dict[str, Any]:
    """Score tech stack diversity and quality."""
    if not analysis:
        return {"score": 0, "details": {"reason": "No analysis data"}}

    tech_stack = analysis.get("tech_stack", {})
    languages = tech_stack.get("languages", {})
    frameworks = tech_stack.get("frameworks", [])
    build_tools = tech_stack.get("build_tools", [])
    package_managers = tech_stack.get("package_managers", [])

    lang_count = len(languages)
    fw_count = len(frameworks)
    tool_count = len(build_tools) + len(package_managers)

    # Score based on diversity (more languages/tools = more mature project)
    lang_score = min(lang_count * 10, 40)
    fw_score = min(fw_count * 10, 30)
    tool_score = min(tool_count * 5, 20)

    # Bonus for having both frontend and backend languages
    frontend_langs = {"JavaScript", "TypeScript", "Vue", "JSX", "CSS", "HTML"}
    backend_langs = {"Python", "Go", "Java", "Rust", "C++", "C#", "Ruby", "PHP", "Scala", "Kotlin"}
    has_frontend = bool(set(languages) & frontend_langs)
    has_backend = bool(set(languages) & backend_langs)
    full_stack_bonus = 10 if has_frontend and has_backend else 0

    total = round(lang_score + fw_score + tool_score + full_stack_bonus, 1)
    return {
        "score": min(total, 100),
        "details": {
            "language_count": lang_count,
            "framework_count": fw_count,
            "tool_count": tool_count,
            "full_stack": has_frontend and has_backend,
        },
    }


def score_engineering(analysis: dict | None) -> dict[str, Any]:
    """Score engineering standards from analysis data."""
    if not analysis:
        return {"score": 0, "details": {"reason": "No analysis data"}}

    eng = analysis.get("engineering", {})

    # Documentation (30 pts)
    doc_score = 0
    for key in ["has_readme", "has_contributing", "has_changelog", "has_license", "has_code_of_conduct"]:
        if eng.get(key):
            doc_score += 6

    # Testing (25 pts)
    test_score = 0
    if eng.get("test_framework"):
        test_score += 15
    if eng.get("test_coverage_tool"):
        test_score += 10

    # CI/CD (20 pts)
    ci_cd = eng.get("ci_cd", [])
    ci_score = min(len(ci_cd) * 10, 20)

    # Code style (10 pts)
    code_style = eng.get("code_style", [])
    style_score = min(len(code_style) * 5, 10)

    # Docker (15 pts)
    docker_score = 0
    if eng.get("has_dockerfile"):
        docker_score += 10
    if eng.get("has_docker_compose"):
        docker_score += 5

    total = round(doc_score + test_score + ci_score + style_score + docker_score, 1)
    return {
        "score": min(total, 100),
        "details": {
            "documentation": doc_score,
            "testing": test_score,
            "ci_cd": ci_score,
            "code_style": style_score,
            "docker": docker_score,
        },
    }


def score_custom(name: str, default_score: int = 50) -> dict[str, Any]:
    """Placeholder for custom scoring dimensions."""

    def _inner(data: Any | None) -> dict[str, Any]:
        if data is None:
            return {"score": 0, "details": {"reason": "No data available"}}

        if isinstance(data, dict) and "overall_score" in data:
            return {"score": data["overall_score"], "details": data}

        return {"score": default_score, "details": {"note": f"Using default for {name}"}}

    return _inner


# Map of dimension names to scoring functions
SCORERS = {
    "community_activity": score_community,
    "tech_stack": score_tech_stack,
    "engineering_standards": score_engineering,
    "code_quality": score_custom("code_quality", 50),
    "security": score_custom("security", 50),
    "ai_readiness": score_custom("ai_readiness", 0),
}


def compute_scores(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
) -> dict[str, Any]:
    """Compute all dimension scores and overall score."""
    extra_data = {
        "code_quality": quality_result,
        "security": security_result,
        "ai_readiness": ai_result,
    }

    dimensions = []
    total_weighted = 0.0

    for dim_name, weight in WEIGHTS.items():
        if dim_name in SCORERS:
            scorer = SCORERS[dim_name]
            if dim_name == "community_activity":
                result = scorer(repo)
            elif dim_name == "engineering_standards" or dim_name == "tech_stack":
                result = scorer(analysis)
            else:
                result = scorer(extra_data.get(dim_name))
        else:
            result = {"score": 0, "details": {}}

        dim_score = result["score"]
        weighted = round(dim_score * weight, 1)
        total_weighted += weighted

        dimensions.append({
            "name": dim_name,
            "score": dim_score,
            "weight": weight,
            "weighted_score": weighted,
            "details": result.get("details"),
        })

    overall_score = round(total_weighted, 1)
    maturity_level = compute_maturity_level(overall_score)

    return {
        "overall_score": overall_score,
        "maturity_level": maturity_level,
        "dimensions": dimensions,
    }
