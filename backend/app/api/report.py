from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.exceptions import ReportNotFoundError
from app.domains.report.pdf_generator import generate_pdf
from app.domains.report.repository import ReportRepository
from app.domains.report.schemas import ReportResponse

router = APIRouter(prefix="/api/report", tags=["report"])


@router.get("/{task_id}", response_model=ReportResponse)
async def get_report(
    task_id: str,
    session: AsyncSession = Depends(get_session),
):
    repo = ReportRepository(session)
    result = await repo.get_by_task_id(task_id)
    if result is None:
        raise ReportNotFoundError()
    return ReportResponse.model_validate(result)


@router.get("/{task_id}/download")
async def download_report(
    task_id: str,
    session: AsyncSession = Depends(get_session),
):
    repo = ReportRepository(session)
    result = await repo.get_by_task_id(task_id)
    if result is None:
        raise ReportNotFoundError()

    html = _build_report_html(result.report_data)
    filename = "github-health-report-{}.html".format(task_id[:8])
    return Response(
        content=html,
        media_type="text/html; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=" + filename},
    )


@router.get("/{task_id}/pdf")
async def download_report_pdf(
    task_id: str,
    session: AsyncSession = Depends(get_session),
):
    repo = ReportRepository(session)
    result = await repo.get_by_task_id(task_id)
    if result is None:
        raise ReportNotFoundError()

    pdf_bytes = generate_pdf(result.report_data)
    filename = "github-health-report-{}.pdf".format(task_id[:8])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=" + filename},
    )


def _tag(tag: str, content: str, attrs: str = "") -> str:
    """Build an HTML element."""
    if attrs:
        return "<{tag} {attrs}>{content}</{tag}>".format(tag=tag, attrs=attrs, content=content)
    return "<{tag}>{content}</{tag}>".format(tag=tag, content=content)


def _div(content: str, attrs: str = "") -> str:
    return _tag("div", content, attrs)


def _span(content: str, attrs: str = "") -> str:
    return _tag("span", content, attrs)


def _build_report_html(data: dict) -> str:
    """Build a self-contained HTML report from report_data dict."""
    repo = data.get("repository") or {}
    analysis = data.get("analysis") or {}
    score = data.get("score") or {}
    ai_review = data.get("ai_review") or {}

    tech_stack = analysis.get("tech_stack") or {}
    engineering = analysis.get("engineering") or {}
    quality = analysis.get("code_quality") or {}
    security = analysis.get("security") or {}
    ai = analysis.get("ai_analysis") or {}

    score_dims = score.get("dimensions") or []
    maturity = score.get("maturity_level", "")
    overall = score.get("overall_score", 0)

    rec_eval = ai_review.get("recruitment_evaluation") or {}
    questions_data = ai_review.get("interview_questions") or {}
    questions = questions_data.get("questions", []) if isinstance(questions_data, dict) else questions_data

    generated_at = data.get("generated_at", "")

    maturity_labels = {
        "excellent": "卓越", "advanced": "先进", "maturing": "成熟中",
        "developing": "发展中", "initial": "初始",
    }
    dim_labels = {
        "community_activity": "社区活跃度", "tech_stack": "技术栈",
        "engineering_standards": "工程规范", "code_quality": "代码质量",
        "security": "安全性", "ai_readiness": "AI 就绪度",
    }

    def score_color(s):
        if s >= 70:
            return "#16a34a"
        if s >= 50:
            return "#ca8a04"
        if s >= 30:
            return "#ea580c"
        return "#dc2626"

    def bar(score, height="auto", color=None):
        c = color or score_color(score)
        pct = min(score, 100)
        return (
            '<div style="background:#e5e7eb;border-radius:9999px;overflow:hidden;height:12px">'
            '<div style="width:{}%;background:{};border-radius:9999px;height:100%"></div></div>'
        ).format(pct, c)

    def pill(text, bg="#f3f4f6", color="#374151"):
        return '<span style="background:{};padding:2px 10px;border-radius:9999px;font-size:12px;color:{}">{}</span>'.format(bg, color, text)

    sections = []

    # === Header ===
    sections.append(
        '<div style="text-align:center;padding:32px 0 24px;border-bottom:2px solid #e5e7eb;margin-bottom:24px">'
        '<h1 style="font-size:24px;font-weight:700;margin:0 0 4px;color:#111827">GitHub 健康检查报告</h1>'
        '<p style="font-size:14px;color:#6b7280;margin:0">{}</p>'
        '<p style="font-size:12px;color:#9ca3af;margin:8px 0 0">生成时间: {}</p></div>'
        .format(repo.get("full_name", ""), generated_at)
    )

    # === Repository Overview ===
    if repo:
        cells = ""
        for label, key in [("Stars", "stars"), ("Forks", "forks"), ("Watchers", "watchers"), ("Open Issues", "open_issues")]:
            val = repo.get(key, 0)
            cells += '<div style="background:#f9fafb;border-radius:8px;padding:12px;text-align:center">' \
                     '<p style="font-size:20px;font-weight:700;margin:0;color:#111827">{}</p>' \
                     '<p style="font-size:11px;color:#6b7280;margin:4px 0 0">{}</p></div>'.format(val, label)

        details = ""
        for label, key in [("默认分支", "default_branch"), ("编程语言", "language"), ("许可证", "license_name")]:
            val = repo.get(key) or "N/A"
            details += '<div><span style="font-size:12px;color:#6b7280">{}</span>' \
                       '<p style="font-size:14px;font-weight:500;margin:2px 0;color:#111827">{}</p></div>'.format(label, val)
        age = repo.get("repo_age_years")
        if age is not None:
            details += '<div><span style="font-size:12px;color:#6b7280">仓库年龄</span>' \
                       '<p style="font-size:14px;font-weight:500;margin:2px 0;color:#111827">{} 年</p></div>'.format(age)

        desc = ""
        if repo.get("description"):
            desc = '<p style="font-size:13px;color:#374151;margin:12px 0 0;line-height:1.5">{}</p>'.format(
                repo["description"])

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">仓库概览</h2>'
            '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:16px">{}</div>'
            '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px">{}</div>{}</div>'
            .format(cells, details, desc)
        )

    # === Tech Stack ===
    if tech_stack:
        langs = tech_stack.get("languages", {})
        lang_html = ""
        if langs:
            total_pct = max(sum(langs.values()), 1)
            items = sorted(langs.items(), key=lambda x: -x[1])
            for name, pct in items:
                lang_html += '<div style="margin-bottom:6px">' \
                             '<div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:2px">' \
                             '<span style="color:#374151">{}</span><span style="color:#6b7280">{}%</span></div>{}</div>' \
                    .format(name, pct, bar(pct))

        frameworks = tech_stack.get("frameworks", [])
        fw_html = ""
        if frameworks:
            pills = "".join(pill(f) for f in frameworks)
            fw_html = '<div style="margin-top:8px"><p style="font-size:12px;font-weight:500;color:#6b7280;margin:0 0 6px">框架</p>' \
                      '<div style="display:flex;flex-wrap:wrap;gap:4px">{}</div></div>'.format(pills)

        build_tools = tech_stack.get("build_tools", [])
        bt_html = ""
        if build_tools:
            pills = "".join(pill(t) for t in build_tools)
            bt_html = '<div style="margin-top:8px"><p style="font-size:12px;font-weight:500;color:#6b7280;margin:0 0 6px">构建工具</p>' \
                      '<div style="display:flex;flex-wrap:wrap;gap:4px">{}</div></div>'.format(pills)

        pkgs = tech_stack.get("package_managers", [])
        pm_html = ""
        if pkgs:
            pills = "".join(pill(p) for p in pkgs)
            pm_html = '<div style="margin-top:8px"><p style="font-size:12px;font-weight:500;color:#6b7280;margin:0 0 6px">包管理器</p>' \
                      '<div style="display:flex;flex-wrap:wrap;gap:4px">{}</div></div>'.format(pills)

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">技术栈</h2>'
            '{}{}{}{}</div>'.format(
                '<div style="margin-bottom:12px">{}</div>'.format(lang_html) if lang_html else "",
                fw_html, bt_html, pm_html)
        )

    # === Engineering Standards ===
    if engineering:
        doc_items = [
            ("README", engineering.get("has_readme", False)),
            ("CONTRIBUTING", engineering.get("has_contributing", False)),
            ("CHANGELOG", engineering.get("has_changelog", False)),
            ("LICENSE", engineering.get("has_license", False)),
            ("CODE_OF_CONDUCT", engineering.get("has_code_of_conduct", False)),
        ]
        doc_html = ""
        for label, val in doc_items:
            color = "#16a34a" if val else "#9ca3af"
            doc_html += '<div style="font-size:12px;color:{};margin-bottom:2px">{}{}</div>'.format(
                color, chr(10003) if val else chr(10005), label)

        test_fw = engineering.get("test_framework")
        ci_cd = engineering.get("ci_cd", [])
        has_docker = engineering.get("has_dockerfile", False)

        ci_html = ""
        if ci_cd:
            for c in ci_cd:
                ci_html += '<div style="font-size:12px;color:#16a34a;margin-bottom:2px">{}{}</div>'.format(chr(10003), c)
        else:
            ci_html = '<div style="font-size:12px;color:#9ca3af">{}{}</div>'.format(chr(10005), "CI/CD")
        docker_color = "#16a34a" if has_docker else "#9ca3af"
        ci_html += '<div style="font-size:12px;color:{};margin-top:4px">{}{}</div>'.format(
            docker_color, chr(10003) if has_docker else chr(10005), "Docker")

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">工程规范</h2>'
            '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px">'
            '<div><p style="font-size:12px;font-weight:500;color:#6b7280;margin:0 0 6px">文档</p>{}</div>'
            '<div><p style="font-size:12px;font-weight:500;color:#6b7280;margin:0 0 6px">测试</p>'
            '<p style="font-size:13px;color:#111827;margin:0">{}</p></div>'
            '<div><p style="font-size:12px;font-weight:500;color:#6b7280;margin:0 0 6px">CI/CD &amp; Docker</p>{}</div>'
            '</div></div>'.format(doc_html, test_fw or "未检测到测试框架", ci_html)
        )

    # === Code Quality ===
    if quality:
        q_score = quality.get("overall_score", 0)
        file_sizes = quality.get("file_sizes") or {}
        co = quality.get("code_organization") or {}
        debt = quality.get("technical_debt") or {}

        size_html = ""
        if file_sizes:
            for label, key, color in [
                ("小文件", "small_files", "#111827"), ("中型文件", "medium_files", "#111827"),
                ("大型文件", "large_files", "#111827"), ("超大文件", "very_large_files", "#ca8a04"),
                ("文件总数", "total_files", "#111827"),
            ]:
                val = file_sizes.get(key, 0)
                size_html += '<div style="background:#f9fafb;border-radius:8px;padding:10px;text-align:center">' \
                             '<p style="font-size:18px;font-weight:700;margin:0;color:{}">{}</p>' \
                             '<p style="font-size:10px;color:#6b7280;margin:2px 0 0">{}</p></div>'.format(color, val, label)

        org_html = ""
        if co:
            for label, key in [
                ("目录数", "total_directories"), ("最大深度", "max_depth"),
                ("平均深度", "average_depth"), ("测试目录", "test_directory_count"),
            ]:
                val = co.get(key, 0)
                org_html += '<div><span style="font-size:12px;color:#6b7280">{}</span>' \
                            '<p style="font-size:14px;font-weight:500;margin:2px 0;color:#111827">{}</p></div>'.format(label, val)

        crowded = co.get("crowded_directories", []) if co else []
        crowded_html = ""
        if crowded:
            items = "".join(
                '<div style="font-size:12px;color:#6b7280">{} — <span style="color:#ef4444">{} 文件</span></div>'.format(
                    d.get("path", ""), d.get("file_count", 0)) for d in crowded[:5])
            crowded_html = '<div style="margin-top:8px"><p style="font-size:12px;color:#ca8a04;margin:0 0 4px">以下目录文件较多，建议考虑拆分：</p>{}</div>'.format(items)

        debt_count = debt.get("total_count", 0)
        debt_html = ""
        if debt_count > 0:
            debt_html = '<div style="margin-top:8px"><p style="font-size:12px;color:#ca8a04;margin:0 0 4px">技术债务: {} 处</p></div>'.format(debt_count)

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">代码质量</h2>'
            '<div style="margin-bottom:12px">'
            '<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">'
            '<span style="color:#374151">质量评分</span><span style="font-weight:700;color:{}">{}/100</span></div>{}</div>'
            '{}{}{}{}</div>'.format(
                score_color(q_score), q_score, bar(q_score, color=score_color(q_score)),
                '<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin-bottom:12px">{}</div>'.format(
                    size_html) if size_html else "",
                '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:12px">{}</div>'.format(
                    org_html) if org_html else "",
                crowded_html, debt_html)
        )

    # === Security ===
    if security:
        sec_score = security.get("overall_score", 0)
        sec_count = security.get("secrets_count", 0)
        dep_count = security.get("dependency_issues_count", 0)
        danger = security.get("dangerous_patterns") or {}
        sec_cfg = security.get("security_config") or {}

        s1_color = "#dc2626" if sec_count > 0 else "#16a34a"
        s2_color = "#dc2626" if danger.get("total", 0) > 0 else "#16a34a"
        s3_color = "#ca8a04" if dep_count > 0 else "#16a34a"
        s4_color = "#16a34a" if sec_cfg.get("has_security_config") else "#9ca3af"

        danger_html = ""
        high_risk = danger.get("high_risk") or []
        if high_risk:
            items = ""
            for h in high_risk[:5]:
                items += '<div style="font-size:12px;color:#6b7280;margin-bottom:2px">{}{} ({})</div>'.format(
                    chr(9888), h.get("description", ""), "{}:{}".format(h.get("file", ""), h.get("line", "")))
            danger_html = '<div style="margin-bottom:8px"><p style="font-size:12px;font-weight:500;color:#dc2626;margin:0 0 4px">高风险问题</p>{}</div>'.format(items)

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">安全分析</h2>'
            '<div style="margin-bottom:12px">'
            '<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">'
            '<span style="color:#374151">安全评分</span><span style="font-weight:700;color:{}">{}/100</span></div>{}</div>'
            '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:12px">'
            '<div style="background:#fef2f2;border-radius:8px;padding:10px;text-align:center"><p style="font-size:18px;font-weight:700;margin:0;color:{}">{}</p><p style="font-size:10px;color:#6b7280">硬编码密钥</p></div>'
            '<div style="background:{};border-radius:8px;padding:10px;text-align:center"><p style="font-size:18px;font-weight:700;margin:0;color:{}">{}</p><p style="font-size:10px;color:#6b7280">危险模式</p></div>'
            '<div style="background:{};border-radius:8px;padding:10px;text-align:center"><p style="font-size:18px;font-weight:700;margin:0;color:{}">{}</p><p style="font-size:10px;color:#6b7280">依赖漏洞</p></div>'
            '<div style="background:{};border-radius:8px;padding:10px;text-align:center"><p style="font-size:18px;font-weight:700;margin:0;color:{}">{}</p><p style="font-size:10px;color:#6b7280">安全配置</p></div>'
            '</div>{}</div>'.format(
                score_color(sec_score), sec_score, bar(sec_score, color=score_color(sec_score)),
                s1_color, sec_count,
                "#fef2f2" if danger.get("total", 0) > 0 else "#f0fdf4", s2_color, danger.get("total", 0),
                "#fefce8" if dep_count > 0 else "#f0fdf4", s3_color, dep_count,
                "#f0fdf4" if sec_cfg.get("has_security_config") else "#f9fafb", s4_color,
                chr(10003) if sec_cfg.get("has_security_config") else chr(10005),
                danger_html)
        )

    # === AI Analysis ===
    if ai and ai.get("has_ai_components"):
        ai_score = ai.get("ai_readiness_score", 0)
        caps = ai.get("capabilities", [])
        fws = ai.get("frameworks", [])

        caps_html = ""
        if caps:
            caps_html = '<div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:8px">{}</div>'.format(
                "".join(pill(c, "#f3e8ff", "#6b21a8") for c in caps))

        fw_html = ""
        if fws:
            cells = ""
            for f in fws[:6]:
                cells += '<div style="background:#f9fafb;padding:8px;border-radius:6px">' \
                         '<p style="font-size:12px;font-weight:500;margin:0;color:#111827">{}</p>' \
                         '<p style="font-size:10px;color:#6b7280;margin:2px 0 0">{}</p></div>'.format(
                    f.get("name", ""), f.get("category", ""))
            fw_html = '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px">{}</div>'.format(cells)

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">AI 项目分析</h2>'
            '<div style="margin-bottom:12px">'
            '<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">'
            '<span style="color:#374151">AI 成熟度</span><span style="font-weight:700;color:{}">{}/100</span></div>{}</div>'
            '{}{}</div>'.format(
                score_color(ai_score), ai_score, bar(ai_score, color=score_color(ai_score)),
                caps_html, fw_html)
        )

    # === Score Summary ===
    if score:
        dim_html = ""
        for d in score_dims:
            dname = dim_labels.get(d.get("name", ""), d.get("name", ""))
            dscore = d.get("score", 0)
            dim_html += '<div style="margin-bottom:8px">' \
                        '<div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:2px">' \
                        '<span style="color:#374151">{}</span>' \
                        '<span style="font-weight:600;color:#111827">{}</span></div>{}</div>'.format(
                dname, dscore, bar(dscore))
        mat_label = maturity_labels.get(maturity, maturity)

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">综合评分</h2>'
            '<div style="margin-bottom:12px">'
            '<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">'
            '<span style="color:#374151">综合评分</span><span style="font-weight:700;color:{}">{}/100</span></div>{}</div>'
            '<p style="font-size:13px;color:#6b7280;margin:0 0 12px">成熟度等级: <span style="font-weight:600;color:#111827">{}</span></p>'
            '{}</div>'.format(
                score_color(overall), overall, bar(overall, color=score_color(overall)),
                mat_label, dim_html)
        )

    # === Optimization Suggestions ===
    suggestions = data.get("suggestions") or []
    if suggestions:
        priority_labels = {"critical": "紧急", "high": "高优先级", "medium": "中等", "low": "低优先级"}
        priority_colors = {"critical": "#dc2626", "high": "#ea580c", "medium": "#ca8a04", "low": "#6b7280"}
        priority_bg = {"critical": "#fef2f2", "high": "#fff7ed", "medium": "#fefce8", "low": "#f9fafb"}
        category_labels = {"security": "安全", "community": "社区", "engineering": "工程规范", "code_quality": "代码质量", "ai": "AI"}

        sugg_html = ""
        for s in suggestions:
            pri = s.get("priority", "low")
            p_color = priority_colors.get(pri, "#6b7280")
            p_bg = priority_bg.get(pri, "#f9fafb")
            p_label = priority_labels.get(pri, pri)
            cat = s.get("category", "")
            cat_label = category_labels.get(cat, cat)
            sugg_html += (
                '<div style="border:1px solid {};border-radius:8px;padding:12px;margin-bottom:10px;background:{}">'
                '<div style="display:flex;align-items:center;gap:6px;margin-bottom:4px">'
                '<span style="background:{};color:#fff;font-size:10px;padding:1px 8px;border-radius:9999px;font-weight:600">{}</span>'
                '<span style="font-size:11px;color:#6b7280;background:#f3f4f6;padding:1px 8px;border-radius:9999px">{}</span>'
                '</div>'
                '<p style="font-size:14px;font-weight:600;margin:0 0 2px;color:#111827">{}</p>'
                '<p style="font-size:12px;color:#6b7280;margin:0 0 4px;line-height:1.4">{}</p>'
                '<p style="font-size:11px;color:{};margin:0">预期效果: {}</p>'
                '</div>'
            ).format(p_color, p_bg, p_color, p_label, cat_label, s.get("title", ""), s.get("description", ""), p_color, s.get("impact", ""))

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">优化建议</h2>'
            '{}</div>'.format(sugg_html)
        )

    # === Recruitment Evaluation ===
    if rec_eval:
        rec_text = rec_eval.get("overall_recommendation", "")
        summary = rec_eval.get("technical_summary", "")
        strengths = rec_eval.get("strengths", [])
        concerns = rec_eval.get("concerns", [])
        skill_scores = rec_eval.get("skill_scores", [])
        recommended = rec_eval.get("recommended_roles", [])

        skill_html = ""
        for s in skill_scores:
            skill_html += '<div style="margin-bottom:6px">' \
                          '<div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:2px">' \
                          '<span style="color:#374151">{}</span>' \
                          '<span style="font-weight:600;color:#111827">{}/100</span></div>{}</div>'.format(
                s.get("skill", ""), s.get("score", 0), bar(s.get("score", 0)))

        strengths_html = ""
        if strengths:
            items = "".join(
                '<p style="font-size:12px;color:#374151;margin:0 0 2px">+ {}</p>'.format(s) for s in strengths[:5])
            strengths_html = '<div><p style="font-size:12px;font-weight:500;color:#16a34a;margin:0 0 4px">优势</p>{}</div>'.format(items)

        concerns_html = ""
        if concerns:
            items = "".join(
                '<p style="font-size:12px;color:#374151;margin:0 0 2px">- {}</p>'.format(c) for c in concerns[:5])
            concerns_html = '<div><p style="font-size:12px;font-weight:500;color:#dc2626;margin:0 0 4px">关注点</p>{}</div>'.format(items)

        rec_block = ""
        if rec_text:
            rec_block = '<div style="background:#eff6ff;padding:12px;border-radius:8px;margin-bottom:12px">' \
                        '<p style="font-size:13px;color:#1e40af;margin:0;line-height:1.5">{}</p></div>'.format(rec_text)
        summary_block = ""
        if summary:
            summary_block = '<p style="font-size:13px;color:#374151;margin:0 0 12px;line-height:1.5">{}</p>'.format(summary)

        rec_roles_html = ""
        if recommended:
            pills = "".join(pill(r, "#eef2ff", "#4338ca") for r in recommended)
            rec_roles_html = '<div style="margin-top:12px"><p style="font-size:12px;font-weight:500;color:#6b7280;margin:0 0 6px">推荐岗位</p>' \
                             '<div style="display:flex;flex-wrap:wrap;gap:4px">{}</div></div>'.format(pills)

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">招聘评估</h2>'
            '{}{}{}'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px">{}{}</div>'
            '{}</div>'.format(rec_block, summary_block, skill_html, strengths_html, concerns_html, rec_roles_html)
        )

    # === Interview Questions ===
    if questions:
        q_html = ""
        for i, q in enumerate(questions):
            diff = q.get("difficulty", "")
            if diff == "hard":
                d_bg, d_color, d_label = "#fef2f2", "#dc2626", "困难"
            elif diff == "medium":
                d_bg, d_color, d_label = "#fefce8", "#ca8a04", "中等"
            else:
                d_bg, d_color, d_label = "#f0fdf4", "#16a34a", "简单"
            q_html += '<div style="border:1px solid #e5e7eb;border-radius:8px;padding:12px;margin-bottom:8px">' \
                      '<div style="display:flex;gap:8px">' \
                      '<span style="font-size:13px;font-weight:700;color:#9ca3af;min-width:20px">{n}.</span>' \
                      '<div><p style="font-size:13px;color:#111827;margin:0;line-height:1.5">{q}</p>' \
                      '<div style="display:flex;flex-wrap:wrap;gap:4px;margin-top:6px">' \
                      '{cat}{diff}{rel}</div></div></div></div>'.format(
                n=i + 1, q=q.get("question", ""),
                cat=pill(q.get("category", ""), "#f3f4f6", "#6b7280"),
                diff=pill(d_label, d_bg, d_color),
                rel=pill(q.get("relevance", ""), "#eff6ff", "#2563eb"),
            )

        sections.append(
            '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:20px;margin-bottom:20px">'
            '<h2 style="font-size:16px;font-weight:600;margin:0 0 16px;color:#111827;padding-bottom:8px;border-bottom:1px solid #f3f4f6">面试问题 ({})</h2>'
            '{}</div>'.format(len(questions), q_html)
        )

    # === Footer ===
    sections.append(
        '<div style="text-align:center;padding:16px;font-size:11px;color:#9ca3af;border-top:1px solid #e5e7eb">'
        '此报告由 GitHub Health Check 自动生成 | {}</div>'.format(generated_at)
    )

    # Assemble full HTML
    return (
        '<!DOCTYPE html>\n'
        '<html lang="zh-CN">\n'
        '<head>\n'
        '<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        '<title>GitHub 健康检查报告 - {}</title>\n'.format(repo.get("full_name", ""))
        + '<style>\n'
        '* { margin:0; padding:0; box-sizing:border-box; }\n'
        'body { font-family:-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,sans-serif; background:#f3f4f6; color:#111827; padding:24px; }\n'
        '@media print { body { background:#fff; padding:0; } div { break-inside:avoid; } }\n'
        '</style>\n'
        '</head>\n'
        '<body>\n'
        '<div style="max-width:800px;margin:0 auto">\n'
        + "\n".join(sections)
        + '\n</div>\n</body>\n</html>'
    )
