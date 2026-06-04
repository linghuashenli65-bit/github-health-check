"""Generates recruitment evaluation based on project analysis results.

Uses LLM for intelligent evaluation, with rule-based fallback.
"""

import asyncio
import concurrent.futures
import json
import logging
import os
from typing import Any

from app.core.ai_client import chat_completion

logger = logging.getLogger(__name__)


async def generate_recruitment_evaluation_async(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
    score_result: dict | None,
) -> dict[str, Any]:
    """Async version: generate recruitment evaluation using LLM."""
    context = _build_context(repo, analysis, quality_result, security_result, ai_result, score_result)
    result = await _generate_via_llm_async(context)
    if result is not None:
        return result
    return _generate_via_rules(repo, analysis, quality_result, security_result, ai_result, score_result)


def generate_recruitment_evaluation(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
    score_result: dict | None,
) -> dict[str, Any]:
    """Generate recruitment evaluation based on project analysis."""
    context = _build_context(repo, analysis, quality_result, security_result, ai_result, score_result)
    result = _generate_via_llm(context)
    if result is not None:
        return result
    return _generate_via_rules(repo, analysis, quality_result, security_result, ai_result, score_result)


def _build_context(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
    score_result: dict | None,
) -> dict[str, Any]:
    tech_stack = (analysis or {}).get("tech_stack", {})
    eng = (analysis or {}).get("engineering", {})
    quality = quality_result or {}
    security = security_result or {}
    ai = ai_result or {}
    score = score_result or {}

    return {
        "repo": {
            "stars": (repo or {}).get("stars", 0),
            "forks": (repo or {}).get("forks", 0),
            "watchers": (repo or {}).get("watchers", 0),
            "open_issues": (repo or {}).get("open_issues", 0),
            "description": (repo or {}).get("description"),
            "language": (repo or {}).get("language"),
            "license": (repo or {}).get("license_name"),
        },
        "tech_stack": {
            "languages": list(tech_stack.get("languages", {}).keys()),
            "frameworks": tech_stack.get("frameworks", []),
            "build_tools": tech_stack.get("build_tools", []),
        },
        "engineering": {
            "has_readme": eng.get("has_readme", False),
            "has_contributing": eng.get("has_contributing", False),
            "has_changelog": eng.get("has_changelog", False),
            "has_license": eng.get("has_license", False),
            "has_code_of_conduct": eng.get("has_code_of_conduct", False),
            "test_framework": eng.get("test_framework"),
            "has_dockerfile": eng.get("has_dockerfile", False),
            "ci_cd": eng.get("ci_cd", []),
        },
        "code_quality": {
            "overall_score": quality.get("overall_score", 0),
            "total_files": (quality.get("file_sizes") or {}).get("total_files", 0),
            "very_large_files": (quality.get("file_sizes") or {}).get("very_large_files", 0),
            "todo_count": (quality.get("technical_debt") or {}).get("total_count", 0),
        },
        "security": {
            "overall_score": security.get("overall_score", 0),
            "secrets_count": security.get("secrets_count", 0),
            "dependency_issues": security.get("dependency_issues_count", 0),
            "high_risk_patterns": len((security.get("dangerous_patterns") or {}).get("high_risk", [])),
        },
        "ai": {
            "has_ai_components": ai.get("has_ai_components", False),
            "ai_frameworks": [f.get("name", "") for f in (ai.get("frameworks", []) if ai else [])],
            "ai_readiness_score": ai.get("ai_readiness_score", 0),
        },
        "score": {
            "overall_score": score.get("overall_score", 0),
            "maturity_level": score.get("maturity_level", "initial"),
            "dimensions": [
                {"name": d.get("name"), "score": d.get("score")}
                for d in (score.get("dimensions") or [])
            ],
        },
    }


def _generate_via_llm(context: dict[str, Any]) -> dict[str, Any] | None:
    system_prompt = (
        "你是一位资深技术招聘专家。根据 GitHub 项目分析数据生成招聘评估。"
        "返回 JSON 对象，字段包括 overall_recommendation、technical_summary、skill_scores、"
        "strengths、concerns、role_fit、recommended_roles。"
    )
    user_prompt = f"请根据以下项目分析数据生成招聘评估：\n\n```json\n{json.dumps(context, ensure_ascii=False, indent=2)}\n```"

    result = _call_llm(system_prompt, user_prompt)
    if result is None:
        return None
    return _parse_llm_result(result)


async def _generate_via_llm_async(context: dict[str, Any]) -> dict[str, Any] | None:
    if os.getenv("PYTEST_CURRENT_TEST"):
        return None

    raw = await chat_completion(
        messages=[
            {"role": "system", "content": "你是一位资深技术招聘专家，请返回 JSON 格式招聘评估。"},
            {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
        ],
        response_format={"type": "json_object"},
    )
    if raw is None:
        return None
    return _parse_llm_result(raw)


def _parse_llm_result(raw: str) -> dict[str, Any] | None:
    try:
        data = json.loads(raw)
        required = ["overall_recommendation", "technical_summary", "skill_scores", "strengths", "concerns"]
        if not all(k in data for k in required):
            logger.warning("LLM response missing required fields: %s", set(required) - set(data.keys()))
            return None
        return {
            "overall_recommendation": data.get("overall_recommendation", ""),
            "technical_summary": data.get("technical_summary", ""),
            "skill_scores": data.get("skill_scores", []),
            "strengths": data.get("strengths", []),
            "concerns": data.get("concerns", []),
            "role_fit": data.get("role_fit", []),
            "recommended_roles": data.get("recommended_roles", []),
        }
    except (json.JSONDecodeError, KeyError) as e:
        logger.warning("Failed to parse LLM response: %s", e)
        return None


def _call_llm(system_prompt: str, user_prompt: str) -> str | None:
    if os.getenv("PYTEST_CURRENT_TEST"):
        return None

    async def _run():
        return await chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
        )

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(_run())

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, _run()).result()


def _generate_via_rules(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
    score_result: dict | None,
) -> dict[str, Any]:
    tech_stack = (analysis or {}).get("tech_stack", {})
    eng = (analysis or {}).get("engineering", {})
    quality = quality_result or {}
    security = security_result or {}
    ai = ai_result or {}
    score = score_result or {}
    dims = score.get("dimensions", []) if score else []

    languages = list(tech_stack.get("languages", {}).keys())
    frameworks = tech_stack.get("frameworks", [])
    has_testing = bool(eng.get("test_framework"))
    has_ci_cd = bool(eng.get("ci_cd", []))
    has_docker = eng.get("has_dockerfile", False)
    has_docs = eng.get("has_readme", False)
    todo_count = quality.get("technical_debt", {}).get("total_count", 0)
    secret_count = security.get("secrets_count", 0)
    vuln_count = security.get("dependency_issues_count", 0)
    has_ai = ai.get("has_ai_components", False)
    overall_score = score.get("overall_score", 0)
    maturity = score.get("maturity_level", "initial")

    skill_scores = _generate_skill_scores(
        languages, has_testing, has_ci_cd, todo_count, secret_count, vuln_count, has_ai, dims,
    )
    strengths = _generate_strengths(frameworks, has_testing, has_ci_cd, has_docker, has_docs, has_ai, dims)
    concerns = _generate_concerns(todo_count, secret_count, vuln_count, not has_testing, not has_ci_cd)

    return {
        "overall_recommendation": _generate_recommendation(overall_score),
        "technical_summary": _generate_technical_summary(languages, frameworks, maturity, overall_score),
        "role_fit": _generate_role_fit(languages, has_ai),
        "strengths": strengths,
        "concerns": concerns,
        "skill_scores": skill_scores,
        "recommended_roles": _recommend_roles(languages, has_ai, has_testing, maturity),
    }


def _generate_skill_scores(
    languages: list[str],
    has_testing: bool,
    has_ci_cd: bool,
    todo_count: int,
    secret_count: int,
    vuln_count: int,
    has_ai: bool,
    dims: list[dict],
) -> list[dict[str, Any]]:
    skills: list[dict[str, Any]] = []
    if languages:
        dim_score = _get_dim_score(dims, "tech_stack")
        skills.append({
            "skill": languages[0] if len(languages) <= 3 else f"{languages[0]} +{len(languages) - 1}",
            "score": round(dim_score) if dim_score else 60,
            "description": f"主要使用 {', '.join(languages[:3])}",
        })

    eng_score = _get_dim_score(dims, "engineering_standards")
    skills.append({
        "skill": "工程实践",
        "score": round(eng_score) if eng_score else 40,
        "description": f"{'有' if has_testing else '无'}测试框架, {'有' if has_ci_cd else '无'}CI/CD",
    })

    cq_score = _get_dim_score(dims, "code_quality")
    skills.append({
        "skill": "代码质量",
        "score": round(cq_score) if cq_score else 50,
        "description": f"{todo_count} 处技术债务",
    })

    sec_score = _get_dim_score(dims, "security")
    skills.append({
        "skill": "安全意识",
        "score": round(sec_score) if sec_score else 50,
        "description": f"{'有' if secret_count > 0 else '无'}安全问题, {vuln_count} 处依赖漏洞",
    })

    if has_ai:
        ai_score = _get_dim_score(dims, "ai_readiness")
        skills.append({
            "skill": "AI/ML 能力",
            "score": round(ai_score) if ai_score else 40,
            "description": "项目涉及 AI 相关技术",
        })
    return skills


def _generate_strengths(
    frameworks: list[str],
    has_testing: bool,
    has_ci_cd: bool,
    has_docker: bool,
    has_docs: bool,
    has_ai: bool,
    dims: list[dict],
) -> list[str]:
    strengths: list[str] = []
    if frameworks:
        strengths.append(f"技术栈现代化，使用了 {', '.join(frameworks[:2])}")
    if has_testing:
        strengths.append("有完善的测试体系")
    if has_ci_cd:
        strengths.append("实现了自动化 CI/CD 流程")
    if has_docker:
        strengths.append("支持容器化部署")
    if has_docs:
        strengths.append("项目文档完整")
    if has_ai:
        strengths.append("具备 AI/ML 工程化能力")

    label_map = {
        "community_activity": "社区活跃度高",
        "engineering_standards": "工程规范完善",
        "code_quality": "代码质量优秀",
        "security": "安全意识强",
        "ai_readiness": "AI 技术准备度较好",
    }
    for dim in dims:
        if dim.get("score", 0) >= 70 and dim.get("name") in label_map:
            strengths.append(label_map[dim["name"]])
    return strengths[:5] if strengths else ["项目基础结构初步建立"]


def _generate_concerns(
    todo_count: int,
    secret_count: int,
    vuln_count: int,
    no_testing: bool,
    no_ci_cd: bool,
) -> list[str]:
    concerns: list[str] = []
    if todo_count > 10:
        concerns.append(f"存在 {todo_count} 处技术债务，建议制定重构计划")
    if secret_count > 0:
        concerns.append(f"发现 {secret_count} 处可能的硬编码密钥，存在安全风险")
    if vuln_count > 0:
        concerns.append(f"依赖中存在 {vuln_count} 个已知漏洞，建议及时更新")
    if no_testing:
        concerns.append("缺少测试框架，代码质量保障不足")
    if no_ci_cd:
        concerns.append("缺少 CI/CD 流程，发布效率有待提升")
    return concerns[:4] if concerns else ["未发现明显问题"]


def _recommend_roles(
    languages: list[str],
    has_ai: bool,
    has_testing: bool,
    maturity: str,
) -> list[str]:
    roles: list[str] = []
    if any(lang in languages for lang in ("Python", "Go", "Java")):
        roles.append("后端工程师")
    if any(lang in languages for lang in ("TypeScript", "JavaScript")):
        roles.append("前端工程师")
    if has_ai:
        roles.append("AI 工程师")
    if has_testing:
        roles.append("测试开发工程师")
    if maturity in ("advanced", "excellent"):
        roles.append("技术负责人 / 架构师")
    elif maturity == "maturing":
        roles.append("高级工程师")
    roles.append("全栈工程师")
    return roles


def _generate_technical_summary(
    languages: list[str],
    frameworks: list[str],
    maturity: str,
    overall_score: float,
) -> str:
    lang_str = ", ".join(languages[:4]) if languages else "未知"
    fw_str = ", ".join(frameworks[:3]) if frameworks else "未知"
    maturity_labels = {
        "initial": "项目处于早期阶段",
        "developing": "项目处于发展阶段",
        "maturing": "项目趋于成熟",
        "advanced": "项目工程水平先进",
        "excellent": "项目达到卓越水平",
    }
    maturity_desc = maturity_labels.get(maturity, "")
    return f"技术栈涵盖 {lang_str}，使用 {fw_str} 等框架。综合评分 {overall_score}/100，{maturity_desc}。"


def _generate_role_fit(languages: list[str], has_ai: bool) -> list[str]:
    fits: list[str] = []
    if has_ai:
        fits.append("AI 项目经验丰富，适合需要 AI 工程化能力的团队")
    if any(lang in languages for lang in ("TypeScript", "JavaScript")):
        fits.append("Web 全栈开发能力突出，适合现代 Web 开发团队")
    if "Python" in languages:
        fits.append("Python 技术栈扎实，适合数据密集型或 AI 项目")
    if "Go" in languages:
        fits.append("Go 语言经验丰富，适合高性能后端团队")
    if "Java" in languages:
        fits.append("Java 生态成熟，适合企业级开发团队")
    return fits[:3] if fits else ["具备良好的技术基础，适应性强"]


def _generate_recommendation(overall_score: float) -> str:
    if overall_score >= 70:
        return f"强烈推荐。综合评分 {overall_score}/100，项目成熟度较高。"
    if overall_score >= 50:
        return f"推荐。综合评分 {overall_score}/100，项目有一定基础，有提升空间。"
    if overall_score >= 30:
        return f"可以考虑。综合评分 {overall_score}/100，项目基础较薄弱，但处于发展中。"
    return f"审慎评估。综合评分 {overall_score}/100，项目处于早期阶段。"


def _get_dim_score(dims: list[dict], name: str) -> float:
    for dim in dims:
        if dim.get("name") == name:
            return dim.get("score", 0)
    return 0
