"""Tests for the interview questions generator."""

import pytest

from app.domains.ai_review.interviewer import generate_interview_questions


class TestGenerateInterviewQuestions:
    def test_all_none_data(self):
        questions = generate_interview_questions(None, None, None, None, None)
        # All template categories produce questions even with minimal data
        assert len(questions) >= 15

    def test_tech_stack_questions(self):
        analysis = {
            "tech_stack": {
                "languages": {"Python": 80, "JavaScript": 20},
                "frameworks": ["FastAPI"],
            },
            "engineering": {},
        }
        questions = generate_interview_questions(None, analysis, None, None, None)
        tech_qs = [q for q in questions if q.get("relevance") == "tech_stack"]
        assert len(tech_qs) > 0
        assert "Python" in tech_qs[0]["question"]

    def test_engineering_questions(self):
        analysis = {
            "tech_stack": {"languages": {}, "frameworks": []},
            "engineering": {"test_framework": "pytest", "ci_cd": ["GitHub Actions"], "has_dockerfile": True},
        }
        questions = generate_interview_questions(None, analysis, None, None, None)
        eng_qs = [q for q in questions if q.get("relevance") == "engineering"]
        assert len(eng_qs) > 0
        assert "pytest" in eng_qs[0]["question"]

    def test_code_quality_questions(self):
        analysis = {"tech_stack": {"languages": {}, "frameworks": []}, "engineering": {}}
        quality = {
            "technical_debt": {"total_count": 15},
            "file_sizes": {"very_large_files": 3},
            "code_organization": {"max_depth": 5, "crowded_directories": [{"path": "src/", "file_count": 30}]},
        }
        questions = generate_interview_questions(None, analysis, quality, None, None)
        cq_qs = [q for q in questions if q.get("relevance") == "code_quality"]
        assert len(cq_qs) > 0
        assert "15" in cq_qs[0]["question"]

    def test_security_questions(self):
        analysis = {"tech_stack": {"languages": {}, "frameworks": []}, "engineering": {}}
        security = {"dependency_issues_count": 5, "secrets_count": 2}
        questions = generate_interview_questions(None, analysis, None, security, None)
        sec_qs = [q for q in questions if q.get("relevance") == "security"]
        assert len(sec_qs) > 0
        assert "5" in sec_qs[0]["question"]

    def test_ai_questions_when_ai_present(self):
        analysis = {"tech_stack": {"languages": {}, "frameworks": []}, "engineering": {}}
        ai = {
            "frameworks": [{"name": "LangChain", "category": "agent_framework"}],
            "capabilities": ["RAG", "LLM Integration"],
        }
        questions = generate_interview_questions(None, analysis, None, None, ai)
        ai_qs = [q for q in questions if q.get("relevance") == "ai"]
        assert len(ai_qs) > 0
        assert "LangChain" in ai_qs[0]["question"]

    def test_no_ai_questions_when_no_ai(self):
        analysis = {"tech_stack": {"languages": {}, "frameworks": []}, "engineering": {}}
        ai = {"frameworks": [], "capabilities": []}
        questions = generate_interview_questions(None, analysis, None, None, ai)
        ai_qs = [q for q in questions if q.get("relevance") == "ai"]
        assert len(ai_qs) == 0

    def test_architecture_questions(self):
        analysis = {
            "tech_stack": {"languages": {"Python": 50, "TypeScript": 30, "Go": 20}, "frameworks": []},
            "engineering": {},
        }
        questions = generate_interview_questions(None, analysis, None, None, None)
        arch_qs = [q for q in questions if q.get("relevance") == "architecture"]
        assert len(arch_qs) > 0

    def test_deduplication(self):
        analysis = {"tech_stack": {"languages": {"Python": 100}, "frameworks": []}, "engineering": {}}
        questions1 = generate_interview_questions(None, analysis, None, None, None)
        questions2 = generate_interview_questions(None, analysis, None, None, None)
        # Same input should produce consistent output
        assert len(questions1) == len(questions2)

    def test_question_entry_format(self):
        analysis = {"tech_stack": {"languages": {"Python": 100}, "frameworks": ["FastAPI"]}, "engineering": {}}
        questions = generate_interview_questions(None, analysis, None, None, None)
        for q in questions:
            assert "category" in q
            assert "question" in q
            assert "difficulty" in q
            assert "relevance" in q
            assert "source" in q
