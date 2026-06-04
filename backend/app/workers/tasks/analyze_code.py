from app.domains.analysis.ai_analyzer import AIAnalyzer
from app.domains.analysis.analyzer import RepoAnalyzer
from app.domains.analysis.quality_analyzer import QualityAnalyzer
from app.domains.analysis.repository import AnalysisRepository
from app.domains.analysis.security_analyzer import SecurityAnalyzer
from app.domains.github.contents_service import GitHubContentsService
from app.domains.github.parser import parse_github_url


async def analyze_code(ctx: dict) -> dict:
    update_status = ctx.get("update_status")
    task_id = ctx.get("task_id")
    repo_url = ctx.get("repo_url")
    repo_info = ctx.get("state", {}).get("repo_info", {})
    owner = repo_info.get("owner")
    name = repo_info.get("name")
    branch = repo_info.get("default_branch", "main")

    # Fall back to parsing URL if repo_info not available
    if not owner or not name:
        if repo_url:
            info = parse_github_url(repo_url)
            owner = info.owner
            name = info.name
        else:
            return {"status": "failed", "error": "No repo info available"}

    contents_service = ctx.get("contents_service", GitHubContentsService())

    # Step 1: Tech stack analysis
    await update_status(ctx, "analyzing", 15, "正在分析技术栈...")
    analyzer = RepoAnalyzer(contents_service)
    analysis = await analyzer.analyze(owner, name)
    tree = analysis.get("_tree", [])

    # Step 2: Code quality analysis
    await update_status(ctx, "analyzing", 30, "正在分析代码质量...")
    quality_analyzer = QualityAnalyzer(contents_service)
    quality_result = await quality_analyzer.analyze(owner, name, branch, tree)

    # Step 3: Security analysis
    await update_status(ctx, "analyzing", 45, "正在进行安全分析...")
    security_analyzer = SecurityAnalyzer(contents_service)
    security_result = await security_analyzer.analyze(owner, name, branch, tree)

    # Step 4: AI project analysis
    await update_status(ctx, "analyzing", 60, "正在分析AI能力...")
    ai_analyzer = AIAnalyzer(contents_service)
    ai_result = await ai_analyzer.analyze(owner, name, branch, tree)

    await update_status(ctx, "analyzing", 70, "正在检测工程规范...")

    # Save to database if session is available
    session = ctx.get("session")
    if session is not None:
        repo = AnalysisRepository(session)
        await repo.create(
            task_id=task_id,
            tech_stack=analysis.get("tech_stack", {}),
            engineering=analysis.get("engineering", {}),
            code_quality=quality_result,
            security=security_result,
            ai_analysis=ai_result,
        )

    await update_status(ctx, "analyzing", 90, "分析完成")

    return {
        "status": "completed",
        "analysis": {
            "languages": analysis.get("tech_stack", {}).get("languages", {}),
            "frameworks": analysis.get("tech_stack", {}).get("frameworks", []),
            "build_tools": analysis.get("tech_stack", {}).get("build_tools", []),
            "package_managers": analysis.get("tech_stack", {}).get("package_managers", []),
            "has_readme": analysis.get("engineering", {}).get("has_readme", False),
            "has_dockerfile": analysis.get("engineering", {}).get("has_dockerfile", False),
            "test_framework": analysis.get("engineering", {}).get("test_framework"),
            "ci_cd": analysis.get("engineering", {}).get("ci_cd", []),
        },
    }
