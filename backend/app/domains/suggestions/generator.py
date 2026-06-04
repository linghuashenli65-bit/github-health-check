"""Rule-based suggestion generator that analyzes all available data
and produces actionable improvement suggestions."""

from typing import Any


def generate_suggestions(
    repo: dict | None,
    analysis: dict | None,
    score: dict | None,
    ai_review: dict | None,
) -> list[dict[str, Any]]:
    """Generate improvement suggestions from all available analysis data.

    Returns a list of suggestion dicts, each with:
      - category: security | community | engineering | code_quality | ai
      - priority: critical | high | medium | low
      - title: short action-oriented title
      - description: detailed explanation
      - impact: expected benefit
    """
    suggestions: list[dict[str, Any]] = []
    analysis_data = analysis or {}
    engineering = analysis_data.get("engineering") or {}
    quality = analysis_data.get("code_quality") or {}
    security = analysis_data.get("security") or {}
    ai = analysis_data.get("ai_analysis") or {}
    repo_data = repo or {}
    score_data = score or {}
    score_dims = {d.get("name"): d.get("score", 0) for d in (score_data.get("dimensions") or [])}

    # --- Security (critical priority) ---

    secrets_count = security.get("secrets_count", 0)
    if secrets_count > 0:
        suggestions.append({
            "category": "security",
            "priority": "critical",
            "title": "移除硬编码密钥",
            "description": "在代码中发现 {} 处硬编码密钥或令牌。密钥直接暴露在代码库中会导致严重安全风险，建议立即移除并改用环境变量或密钥管理服务。".format(secrets_count),
            "impact": "防止敏感信息泄露，提升代码安全等级",
        })

    danger = security.get("dangerous_patterns") or {}
    high_risk = danger.get("high_risk") or []
    if high_risk:
        suggestions.append({
            "category": "security",
            "priority": "critical",
            "title": "修复高危安全模式",
            "description": "检测到 {} 处高风险代码模式（如危险函数调用、注入风险等）。建议逐一审查并修复，必要时引入安全输入验证机制。".format(len(high_risk)),
            "impact": "消除潜在的安全漏洞，防止代码注入等攻击",
        })

    dep_count = security.get("dependency_issues_count", 0)
    if dep_count > 0:
        suggestions.append({
            "category": "security",
            "priority": "high",
            "title": "更新存在漏洞的依赖",
            "description": "发现 {} 个依赖项存在已知安全漏洞。建议更新到修复版本或寻找替代库。".format(dep_count),
            "impact": "消除依赖链中的安全风险",
        })

    # --- Community (high priority) ---

    has_license = engineering.get("has_license", False)
    if not has_license:
        suggestions.append({
            "category": "community",
            "priority": "high",
            "title": "添加开源许可证",
            "description": "仓库没有开源许可证，这会限制其他开发者合法使用和贡献代码。建议选择一个合适的开源许可证（如 MIT、Apache 2.0）并添加到仓库根目录。",
            "impact": "明确使用条款，鼓励社区贡献",
        })

    stars = repo_data.get("stars", 0)
    community_score = score_dims.get("community_activity", 0)
    if stars > 100 and not engineering.get("has_contributing", False):
        suggestions.append({
            "category": "community",
            "priority": "high",
            "title": "添加贡献指南 (CONTRIBUTING.md)",
            "description": "仓库已有 {} 个 Star，社区关注度较高。添加 CONTRIBUTING.md 可以帮助贡献者了解如何提交代码、报告问题和参与项目。".format(stars),
            "impact": "降低贡献门槛，促进社区参与",
        })

    if community_score < 50 and stars > 0:
        suggestions.append({
            "category": "community",
            "priority": "medium",
            "title": "改善社区活跃度",
            "description": "社区活跃度评分较低（{}/100）。建议积极处理 Issue 和 Pull Request，定期发布版本更新，并在社区渠道推广项目。".format(int(community_score)),
            "impact": "提升项目影响力和活跃度",
        })

    # --- Engineering (high/medium priority) ---

    if not engineering.get("test_framework"):
        suggestions.append({
            "category": "engineering",
            "priority": "high",
            "title": "引入测试框架",
            "description": "未检测到测试框架。建议引入适合项目语言的测试框架（如 pytest、Jest、JUnit）并编写单元测试，保障代码质量。",
            "impact": "提高代码可靠性和可维护性",
        })

    ci_cd = engineering.get("ci_cd", [])
    if not ci_cd:
        suggestions.append({
            "category": "engineering",
            "priority": "high",
            "title": "配置 CI/CD 流水线",
            "description": "未检测到 CI/CD 配置。建议配置 GitHub Actions 或其他 CI/CD 工具实现自动化测试和部署。",
            "impact": "自动化质量检查，加快开发迭代",
        })

    if not engineering.get("has_dockerfile", False):
        suggestions.append({
            "category": "engineering",
            "priority": "medium",
            "title": "添加 Docker 支持",
            "description": "没有 Dockerfile。添加容器化支持可以简化环境配置和部署流程。",
            "impact": "标准化开发环境，简化部署",
        })

    if not engineering.get("has_changelog", False):
        suggestions.append({
            "category": "engineering",
            "priority": "medium",
            "title": "维护 CHANGELOG",
            "description": "没有 CHANGELOG 文件。记录版本变更历史可以帮助用户和贡献者了解项目演进。",
            "impact": "提高项目透明度和可追踪性",
        })

    if not engineering.get("has_code_of_conduct", False) and stars > 50:
        suggestions.append({
            "category": "engineering",
            "priority": "medium",
            "title": "添加行为准则 (CODE_OF_CONDUCT)",
            "description": "随着社区增长，建议添加 CODE_OF_CONDUCT 来规范社区行为，营造健康的协作环境。",
            "impact": "维护积极包容的社区氛围",
        })

    if not engineering.get("has_docs_directory", False):
        suggestions.append({
            "category": "engineering",
            "priority": "low",
            "title": "创建文档目录",
            "description": "没有独立的文档目录。为项目创建专门的文档空间有助于更详细地介绍架构设计和使用方法。",
            "impact": "改善项目可理解性和可维护性",
        })

    # --- Code Quality (medium/low priority) ---

    debt = quality.get("technical_debt") or {}
    debt_count = debt.get("total_count", 0)
    if debt_count > 5:
        suggestions.append({
            "category": "code_quality",
            "priority": "high",
            "title": "解决技术债务",
            "description": "检测到 {} 处技术债务标记（TODO/FIXME/HACK）。建议制定计划逐步清理，避免债务累积影响代码质量。".format(debt_count),
            "impact": "提升代码质量和可维护性",
        })

    file_sizes = quality.get("file_sizes") or {}
    very_large = file_sizes.get("very_large_files", 0)
    if very_large > 3:
        suggestions.append({
            "category": "code_quality",
            "priority": "medium",
            "title": "拆分超大文件",
            "description": "有 {} 个超大文件（超过 1000 行）。建议按职责拆分为多个小文件，遵循单一职责原则。".format(very_large),
            "impact": "提高代码可读性和可维护性",
        })

    co = quality.get("code_organization") or {}
    crowded = co.get("crowded_directories", []) if co else []
    if crowded:
        total_crowded = sum(d.get("file_count", 0) for d in crowded)
        suggestions.append({
            "category": "code_quality",
            "priority": "medium",
            "title": "优化目录结构",
            "description": "部分目录包含过多文件（共 {} 个文件），建议按功能或模块进一步拆分组织。".format(total_crowded),
            "impact": "改善代码组织，降低导航复杂度",
        })

    q_score = quality.get("overall_score", 0)
    if q_score < 50 and q_score > 0:
        suggestions.append({
            "category": "code_quality",
            "priority": "high",
            "title": "改善代码质量",
            "description": "代码质量评分较低（{}/100）。建议引入代码规范工具、增加注释、优化复杂逻辑和文件结构。".format(q_score),
            "impact": "系统性地提升整体代码质量",
        })

    # --- AI (medium priority) ---

    has_ai = ai.get("has_ai_components", False)
    ai_score = ai.get("ai_readiness_score", 0)
    if has_ai:
        if ai_score < 40:
            suggestions.append({
                "category": "ai",
                "priority": "medium",
                "title": "提升 AI 工程化水平",
                "description": "项目包含 AI 组件但 AI 工程化评分较低（{}/100）。建议完善模型管理、实验追踪、数据流水线等 AI 工程实践。".format(ai_score),
                "impact": "提升 AI 项目的工程成熟度和可复现性",
            })

        caps = ai.get("capabilities", [])
        if "rag" not in caps and "agent" not in caps:
            suggestions.append({
                "category": "ai",
                "priority": "low",
                "title": "探索高级 AI 模式",
                "description": "项目已使用 AI 框架，但未检测到 RAG 或 Agent 模式。可考虑引入检索增强生成或 AI Agent 来扩展功能。",
                "impact": "增强 AI 应用能力和场景覆盖面",
            })

    # --- Sort by priority ---
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    suggestions.sort(key=lambda s: priority_order.get(s["priority"], 99))

    return suggestions
