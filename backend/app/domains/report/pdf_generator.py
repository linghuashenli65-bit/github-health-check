"""PDF report generator using fpdf2.

Takes report_data dict from the Report domain and produces
a clean, print-friendly PDF document.
"""

from datetime import datetime
from io import BytesIO

from fpdf import FPDF


def _score_color(score: float) -> tuple[int, int, int]:
    if score >= 70:
        return (22, 163, 74)
    if score >= 50:
        return (202, 138, 4)
    if score >= 30:
        return (234, 88, 12)
    return (220, 38, 38)


def _draw_bar(pdf: FPDF, x: float, y: float, w: float, score: float) -> None:
    """Draw a simple progress bar at (x, y) with width w."""
    pdf.set_fill_color(229, 231, 235)
    pdf.rect(x, y, w, 6, style="F")
    r, g, b = _score_color(score)
    pdf.set_fill_color(r, g, b)
    pct = max(0, min(score, 100)) / 100.0
    pdf.rect(x, y, w * pct, 6, style="F")


_PRIORITY_COLORS = {
    "critical": (220, 38, 38),
    "high": (234, 88, 12),
    "medium": (202, 138, 4),
    "low": (107, 114, 128),
}


def generate_pdf(report_data: dict) -> bytes:
    """Generate a PDF report from report_data and return bytes."""
    repo = report_data.get("repository") or {}
    analysis = report_data.get("analysis") or {}
    score = report_data.get("score") or {}
    suggestions = report_data.get("suggestions") or []

    pdf = FPDF()
    pdf.add_page()

    # --- Title ---
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 14, "GitHub Health Check Report", new_x="LMARGIN", new_y="NEXT")
    full_name = repo.get("full_name", "")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(107, 114, 128)
    pdf.cell(0, 7, full_name, new_x="LMARGIN", new_y="NEXT")
    generated_at = report_data.get("generated_at", "")
    try:
        dt = datetime.fromisoformat(generated_at)
        generated_at = dt.strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError):
        pass
    pdf.cell(0, 7, "Generated: " + generated_at, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)
    pdf.set_draw_color(229, 231, 235)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(8)

    # --- Repository Overview ---
    if repo:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(0, 10, "Repository Overview", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)

        metrics = [
            ("Stars", str(repo.get("stars", 0))),
            ("Forks", str(repo.get("forks", 0))),
            ("Watchers", str(repo.get("watchers", 0))),
            ("Open Issues", str(repo.get("open_issues", 0))),
        ]
        col_w = 45
        x_start = pdf.get_x()
        for i, (label, val) in enumerate(metrics):
            x = x_start + i * col_w
            pdf.set_fill_color(249, 250, 251)
            pdf.rect(x, pdf.get_y(), col_w - 2, 16, style="F")
            pdf.set_xy(x, pdf.get_y() + 1)
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(col_w - 2, 7, val, align="C")
            pdf.set_xy(x, pdf.get_y() + 7)
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(107, 114, 128)
            pdf.cell(col_w - 2, 5, label, align="C")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(20)

        desc = repo.get("description")
        if desc:
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(55, 65, 81)
            pdf.multi_cell(0, 5, desc)
            pdf.set_text_color(0, 0, 0)
            pdf.ln(4)

        details = [
            ("Default Branch", repo.get("default_branch", "N/A")),
            ("Language", repo.get("language", "N/A")),
            ("License", repo.get("license_name", "N/A")),
        ]
        age = repo.get("repo_age_years")
        if age is not None:
            details.append(("Repository Age", "{} years".format(age)))
        pdf.set_font("Helvetica", "", 9)
        for label, val in details:
            pdf.cell(0, 6, "{}: {}".format(label, val), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(8)

    # --- Score Summary ---
    overall = score.get("overall_score", 0)
    dimensions = score.get("dimensions") or []
    if score:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(0, 10, "Score Summary", new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 8, "Overall Score: {}/100".format(overall), new_x="LMARGIN", new_y="NEXT")
        _draw_bar(pdf, 10, pdf.get_y(), 100, overall)
        pdf.ln(10)

        maturity = score.get("maturity_level", "")
        labels = {
            "excellent": "Excellent", "advanced": "Advanced",
            "maturing": "Maturing", "developing": "Developing", "initial": "Initial",
        }
        mat_label = labels.get(maturity, maturity)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 7, "Maturity Level: {}".format(mat_label), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

        dim_labels = {
            "community_activity": "Community Activity", "tech_stack": "Tech Stack",
            "engineering_standards": "Engineering Standards", "code_quality": "Code Quality",
            "security": "Security", "ai_readiness": "AI Readiness",
        }
        for d in dimensions:
            dname = dim_labels.get(d.get("name", ""), d.get("name", ""))
            dscore = d.get("score", 0)
            pdf.set_font("Helvetica", "", 9)
            pdf.cell(0, 6, "{}: {}".format(dname, dscore), new_x="LMARGIN", new_y="NEXT")
            _draw_bar(pdf, 10, pdf.get_y(), 80, dscore)
            pdf.ln(8)
        pdf.ln(4)

    # --- Optimization Suggestions ---
    if suggestions:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(0, 10, "Optimization Suggestions", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)

        priority_order = {"critical": "CRITICAL", "high": "HIGH", "medium": "MEDIUM", "low": "LOW"}
        category_labels = {
            "security": "Security", "community": "Community", "engineering": "Engineering",
            "code_quality": "Code Quality", "ai": "AI",
        }

        for s in suggestions:
            pri = s.get("priority", "low")
            pri_label = priority_order.get(pri, pri.upper())
            cat = s.get("category", "")
            cat_label = category_labels.get(cat, cat)

            # Priority badge
            r, g, b = _PRIORITY_COLORS.get(pri, (107, 114, 128))
            pdf.set_fill_color(r, g, b)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 7)
            badge_w = pdf.get_string_width(pri_label) + 4
            pdf.cell(badge_w, 5, pri_label, fill=True)
            pdf.set_text_color(0, 0, 0)

            # Category badge
            pdf.set_font("Helvetica", "", 7)
            pdf.set_fill_color(243, 244, 246)
            cat_w = pdf.get_string_width(cat_label) + 4
            pdf.cell(cat_w, 5, " " + cat_label + " ", fill=True)
            pdf.ln(6)

            # Title
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(0, 5, s.get("title", ""), new_x="LMARGIN", new_y="NEXT")

            # Description
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(107, 114, 128)
            pdf.multi_cell(0, 4.5, s.get("description", ""))
            pdf.set_text_color(0, 0, 0)

            # Impact
            pdf.set_font("Helvetica", "I", 7)
            pdf.set_text_color(r, g, b)
            pdf.cell(0, 5, "Expected impact: " + s.get("impact", ""), new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
            pdf.ln(4)

        pdf.ln(4)

    # --- Tech Stack ---
    tech_stack = analysis.get("tech_stack") or {}
    if tech_stack:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(0, 10, "Tech Stack", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)

        languages = tech_stack.get("languages", {})
        if languages:
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(0, 6, "Languages", new_x="LMARGIN", new_y="NEXT")
            total_pct = max(sum(languages.values()), 1)
            sorted_langs = sorted(languages.items(), key=lambda x: -x[1])
            for name, pct in sorted_langs:
                bar_pct = pct / total_pct * 100
                pdf.set_font("Helvetica", "", 8)
                pdf.cell(0, 5, "{}: {}%".format(name, pct), new_x="LMARGIN", new_y="NEXT")
                _draw_bar(pdf, 15, pdf.get_y(), 60, bar_pct)
                pdf.ln(7)

        frameworks = tech_stack.get("frameworks", [])
        if frameworks:
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(0, 6, "Frameworks: " + ", ".join(frameworks), new_x="LMARGIN", new_y="NEXT")

        build_tools = tech_stack.get("build_tools", [])
        if build_tools:
            pdf.set_font("Helvetica", "", 8)
            pdf.cell(0, 5, "Build Tools: " + ", ".join(build_tools), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

    # --- Engineering Standards ---
    engineering = analysis.get("engineering") or {}
    if engineering:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(0, 10, "Engineering Standards", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)

        doc_items = [
            ("README", engineering.get("has_readme", False)),
            ("CONTRIBUTING", engineering.get("has_contributing", False)),
            ("CHANGELOG", engineering.get("has_changelog", False)),
            ("LICENSE", engineering.get("has_license", False)),
            ("CODE OF CONDUCT", engineering.get("has_code_of_conduct", False)),
        ]
        pdf.set_font("Helvetica", "", 8)
        for label, val in doc_items:
            mark = "Y" if val else "N"
            pdf.cell(0, 5, "[{}] {}".format(mark, label), new_x="LMARGIN", new_y="NEXT")

        test_fw = engineering.get("test_framework")
        if test_fw:
            pdf.cell(0, 5, "Test Framework: " + test_fw, new_x="LMARGIN", new_y="NEXT")

        ci_cd = engineering.get("ci_cd", [])
        if ci_cd:
            pdf.cell(0, 5, "CI/CD: " + ", ".join(ci_cd), new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.cell(0, 5, "CI/CD: Not detected", new_x="LMARGIN", new_y="NEXT")

        docker = engineering.get("has_dockerfile", False)
        pdf.cell(0, 5, "Docker: {}".format("Yes" if docker else "No"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

    # --- Security ---
    security = analysis.get("security") or {}
    if security:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(0, 10, "Security", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)

        sec_score = security.get("overall_score", 0)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 6, "Security Score: {}/100".format(sec_score), new_x="LMARGIN", new_y="NEXT")
        _draw_bar(pdf, 10, pdf.get_y(), 60, sec_score)
        pdf.ln(8)

        pdf.set_font("Helvetica", "", 8)
        secrets_count = security.get("secrets_count", 0)
        danger_total = (security.get("dangerous_patterns") or {}).get("total", 0)
        dep_count = security.get("dependency_issues_count", 0)
        pdf.cell(0, 5, "Hardcoded Secrets: {}".format(secrets_count), new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 5, "Dangerous Patterns: {}".format(danger_total), new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 5, "Dependency Issues: {}".format(dep_count), new_x="LMARGIN", new_y="NEXT")

        danger = security.get("dangerous_patterns") or {}
        high_risk = danger.get("high_risk") or []
        if high_risk:
            pdf.ln(2)
            pdf.set_text_color(220, 38, 38)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(0, 5, "High Risk Items:", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 7)
            for h in high_risk[:5]:
                pdf.cell(0, 4, "  {} ({})".format(h.get("description", ""), h.get("file", "")), new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
        pdf.ln(6)

    # --- Footer ---
    pdf.ln(10)
    pdf.set_draw_color(229, 231, 235)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(156, 163, 175)
    pdf.cell(0, 5, "This report was automatically generated by GitHub Health Check", align="C")
    pdf.cell(0, 5, generated_at, align="C")
    pdf.set_text_color(0, 0, 0)

    return bytes(pdf.output())
