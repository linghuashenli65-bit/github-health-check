"""Generates interview questions based on project analysis data.

Uses LLM for intelligent question generation, with rule-based fallback.
"""

import asyncio
import concurrent.futures
import json
import logging
import os
from typing import Any

from app.core.ai_client import chat_completion

logger = logging.getLogger(__name__)


TECH_STACK_QUESTIONS = [
    {
        "question": "项目中使用了 {langs} 等技术栈，请谈谈选择这些技术的原因和它们的优缺点。",
        "difficulty": "medium",
        "relevance": "tech_stack",
    },
    {
        "question": "项目使用了 {framework} 框架，请描述该框架的核心设计模式和最佳实践。",
        "difficulty": "medium",
        "relevance": "tech_stack",
    },
    {
        "question": "请解释项目中的依赖管理策略，以及如何处理版本冲突。",
        "difficulty": "medium",
        "relevance": "tech_stack",
    },
    {
        "question": "项目的构建工具链是如何配置的？请描述从代码到部署的完整流程。",
        "difficulty": "easy",
        "relevance": "tech_stack",
    },
]

ENGINEERING_QUESTIONS = [
    {
        "question": "项目采用了 {test_framework} 作为测试框架，请谈谈你的测试策略和测试覆盖率目标。",
        "difficulty": "medium",
        "relevance": "engineering",
    },
    {
        "question": "请描述项目的 CI/CD 流程，以及在持续集成中遇到的最大挑战是什么。",
        "difficulty": "hard",
        "relevance": "engineering",
    },
    {
        "question": "项目是如何保证代码质量的？请谈谈代码审查流程和质量门禁的设置。",
        "difficulty": "medium",
        "relevance": "engineering",
    },
    {
        "question": "项目使用 Docker 进行容器化部署，请描述容器化过程中遇到的主要挑战。",
        "difficulty": "medium",
        "relevance": "engineering",
    },
]

CODE_QUALITY_QUESTIONS = [
    {
        "question": "项目中存在 {todo_count} 处 TODO/FIXME 标记，请谈谈你如何处理技术债务。",
        "difficulty": "medium",
        "relevance": "code_quality",
    },
    {
        "question": "项目中有 {large_file_count} 个超大文件，请谈谈你会如何重构这些文件。",
        "difficulty": "hard",
        "relevance": "code_quality",
    },
    {
        "question": "项目的目录结构最大深度为 {max_depth} 层，请谈谈你对项目组织和模块划分的看法。",
        "difficulty": "medium",
        "relevance": "code_quality",
    },
    {
        "question": "项目中有 {crowded_dir_count} 个目录文件较多，请说明你会如何改进目录组织。",
        "difficulty": "medium",
        "relevance": "code_quality",
    },
]

SECURITY_QUESTIONS = [
    {
        "question": "项目依赖中存在 {vuln_count} 个已知漏洞，请谈谈你的依赖安全更新策略。",
        "difficulty": "hard",
        "relevance": "security",
    },
    {
        "question": "请描述项目中的安全最佳实践，包括认证、授权和输入验证。",
        "difficulty": "medium",
        "relevance": "security",
    },
    {
        "question": "项目中检测到 {secret_count} 处可能的硬编码密钥，如何处理凭证管理？",
        "difficulty": "hard",
        "relevance": "security",
    },
    {
        "question": "请谈谈你对 API 安全的理解，项目中是如何防止常见 Web 攻击的？",
        "difficulty": "medium",
        "relevance": "security",
    },
]

ARCHITECTURE_QUESTIONS = [
    {
        "question": "请描述项目的整体架构设计，包括分层、模块划分和数据流。",
        "difficulty": "hard",
        "relevance": "architecture",
    },
    {
        "question": "项目中有 {lang_count} 种编程语言，请谈谈多语言架构的优缺点。",
        "difficulty": "hard",
        "relevance": "architecture",
    },
    {
        "question": "请描述项目的扩展性和性能优化策略。",
        "difficulty": "hard",
        "relevance": "architecture",
    },
    {
        "question": "如果让你重新设计这个项目的架构，你会做哪些不同的选择？",
        "difficulty": "hard",
        "relevance": "architecture",
    },
]

AI_QUESTIONS = [
    {
        "question": "项目中使用了 {ai_frameworks}，请谈谈 AI/ML 集成的最佳实践。",
        "difficulty": "hard",
        "relevance": "ai",
    },
    {
        "question": "项目具有 {capabilities} 等 AI 能力，请谈谈 AI 应用的生产化部署经验。",
        "difficulty": "hard",
        "relevance": "ai",
    },
    {
        "question": "请谈谈项目中数据管道的设计和数据质量管理策略。",
        "difficulty": "hard",
        "relevance": "ai",
    },
]


def generate_interview_questions(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
) -> list[dict[str, str]]:
    """Generate interview questions based on project analysis data."""
    context = _build_context(repo, analysis, quality_result, security_result, ai_result)
    questions = _generate_via_llm(context)
    if questions is not None:
        return questions

    return _generate_via_templates(repo, analysis, quality_result, security_result, ai_result)


def _build_context(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
) -> dict[str, Any]:
    tech_stack = (analysis or {}).get("tech_stack", {})
    eng = (analysis or {}).get("engineering", {})
    quality = quality_result or {}
    security = security_result or {}
    ai = ai_result or {}
    quality_org = quality.get("code_organization", {}) or {}

    return {
        "languages": list(tech_stack.get("languages", {}).keys()),
        "frameworks": tech_stack.get("frameworks", []),
        "build_tools": tech_stack.get("build_tools", []),
        "test_framework": eng.get("test_framework"),
        "ci_cd": eng.get("ci_cd", []),
        "has_dockerfile": eng.get("has_dockerfile", False),
        "has_docker_compose": eng.get("has_docker_compose", False),
        "has_readme": eng.get("has_readme", False),
        "has_contributing": eng.get("has_contributing", False),
        "has_license": eng.get("has_license", False),
        "code_style": eng.get("code_style", []),
        "quality_score": quality.get("overall_score", 0),
        "todo_count": quality.get("technical_debt", {}).get("total_count", 0),
        "very_large_files": quality.get("file_sizes", {}).get("very_large_files", 0),
        "total_files": quality.get("file_sizes", {}).get("total_files", 0),
        "max_depth": quality_org.get("max_depth", 0),
        "test_directory_count": quality_org.get("test_directory_count", 0),
        "secrets_count": security.get("secrets_count", 0),
        "dependency_issues": security.get("dependency_issues_count", 0),
        "high_risk_patterns": (security.get("dangerous_patterns") or {}).get("high_risk", []),
        "has_ai_components": ai.get("has_ai_components", False),
        "ai_frameworks": [f.get("name", "") for f in (ai.get("frameworks", []) if ai else [])],
        "ai_capabilities": ai.get("capabilities", []),
        "ai_readiness_score": ai.get("ai_readiness_score", 0),
    }


def _generate_via_llm(context: dict[str, Any]) -> list[dict[str, str]] | None:
    system_prompt = (
        "你是一位资深技术面试官，正在分析一个 GitHub 项目来生成面试题。"
        "根据项目分析数据，生成 6-8 个有针对性的面试问题。"
        "返回 JSON 对象，包含 questions 数组；每项包含 question、difficulty、category、relevance。"
    )
    user_prompt = f"请根据以下 GitHub 项目分析数据生成面试问题：\n\n```json\n{json.dumps(context, ensure_ascii=False, indent=2)}\n```"

    result = _call_llm(system_prompt, user_prompt)
    if result is None:
        return None

    try:
        data = json.loads(result)
        questions = data.get("questions", data) if isinstance(data, dict) else data
        if not isinstance(questions, list):
            logger.warning("LLM response questions is not a list: %s", type(questions))
            return None
        validated = []
        for q in questions:
            if isinstance(q, dict) and "question" in q:
                validated.append({
                    "question": q["question"],
                    "difficulty": q.get("difficulty", "medium"),
                    "category": q.get("category", q.get("relevance", "general")),
                    "relevance": q.get("relevance", q.get("category", "general")),
                    "source": "ai_generated",
                })
        return validated or None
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


def _generate_via_templates(
    repo: dict | None,
    analysis: dict | None,
    quality_result: dict | None,
    security_result: dict | None,
    ai_result: dict | None,
) -> list[dict[str, str]]:
    questions: list[dict[str, str]] = []
    tech_stack = (analysis or {}).get("tech_stack", {})
    eng = (analysis or {}).get("engineering", {})
    quality = quality_result or {}
    security = security_result or {}
    ai = ai_result or {}

    languages = list(tech_stack.get("languages", {}).keys())
    frameworks = tech_stack.get("frameworks", [])
    test_framework = eng.get("test_framework")
    todo_count = quality.get("technical_debt", {}).get("total_count", 0)
    file_sizes = quality.get("file_sizes", {}) or {}
    large_file_count = file_sizes.get("very_large_files", 0)
    organization = quality.get("code_organization", {}) or {}
    max_depth = organization.get("max_depth", 0)
    crowded_dir_count = len(organization.get("crowded_directories", []) or [])
    vuln_count = security.get("dependency_issues_count", 0)
    secret_count = security.get("secrets_count", 0)
    ai_frameworks = [f.get("name", "") for f in (ai.get("frameworks", []) if ai else [])]
    capabilities = ai.get("capabilities", []) if ai else []

    _add_questions(questions, TECH_STACK_QUESTIONS, {
        "langs": ", ".join(languages[:3]) or "多种",
        "framework": frameworks[0] if frameworks else "相关",
    })
    _add_questions(questions, ENGINEERING_QUESTIONS, {
        "test_framework": test_framework or "相关",
    })
    _add_questions(questions, CODE_QUALITY_QUESTIONS, {
        "todo_count": todo_count,
        "large_file_count": large_file_count,
        "max_depth": max_depth,
        "crowded_dir_count": crowded_dir_count,
    })
    _add_questions(questions, SECURITY_QUESTIONS, {
        "vuln_count": vuln_count,
        "secret_count": secret_count,
    })
    _add_questions(questions, ARCHITECTURE_QUESTIONS, {
        "lang_count": len(languages),
    })
    if ai_frameworks or capabilities:
        _add_questions(questions, AI_QUESTIONS, {
            "ai_frameworks": ", ".join(ai_frameworks[:3]) or "AI 框架",
            "capabilities": ", ".join(capabilities) or "相关",
        })
    return questions


def _add_questions(
    questions: list[dict[str, str]],
    templates: list[dict[str, str]],
    context: dict[str, Any],
) -> None:
    for template in templates:
        try:
            question_text = template["question"].format(**context)
        except (KeyError, ValueError):
            continue
        entry = {
            "category": template.get("relevance", "general"),
            "question": question_text,
            "difficulty": template.get("difficulty", "medium"),
            "relevance": template.get("relevance", "general"),
            "source": "fallback",
        }
        if entry not in questions:
            questions.append(entry)
