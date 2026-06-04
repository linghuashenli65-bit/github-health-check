from datetime import datetime

from pydantic import BaseModel


class TechStackInfo(BaseModel):
    languages: dict[str, float] = {}
    frameworks: list[str] = []
    build_tools: list[str] = []
    package_managers: list[str] = []
    dependencies: dict[str, list[str]] = {}


class EngineeringInfo(BaseModel):
    test_framework: str | None = None
    test_coverage_tool: str | None = None
    has_readme: bool = False
    has_contributing: bool = False
    has_changelog: bool = False
    has_code_of_conduct: bool = False
    has_license: bool = False
    ci_cd: list[str] = []
    code_style: list[str] = []
    has_dockerfile: bool = False
    has_docker_compose: bool = False
    has_docs_directory: bool = False


class CodeQualityInfo(BaseModel):
    overall_score: int = 0
    file_sizes: dict | None = None
    code_organization: dict | None = None
    language_quality: dict | None = None
    technical_debt: dict | None = None
    complexity_hints: dict | None = None
    total_source_files: int = 0


class SecurityInfo(BaseModel):
    overall_score: int = 100
    secrets_count: int = 0
    dangerous_patterns: dict | None = None
    dependency_issues_count: int = 0
    dependency_issues: list[dict] = []
    security_config: dict | None = None
    has_security_issues: bool = False


class AIAnalysisInfo(BaseModel):
    has_ai_components: bool = False
    frameworks: list[dict] = []
    source_patterns: dict | None = None
    dependencies: dict | None = None
    model_files: dict | None = None
    ai_config: dict | None = None
    capabilities: list[str] = []
    ai_readiness_score: int = 0


class AnalysisResponse(BaseModel):
    id: str
    task_id: str
    tech_stack: TechStackInfo
    engineering: EngineeringInfo
    code_quality: CodeQualityInfo | None = None
    security: SecurityInfo | None = None
    ai_analysis: AIAnalysisInfo | None = None
    analyzed_at: datetime

    model_config = {"from_attributes": True}
