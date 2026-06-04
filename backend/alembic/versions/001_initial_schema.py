"""Initial schema with all 6 domain tables

Revision ID: 001
Revises:
Create Date: 2026-06-02
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tasks",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("repo_url", sa.String(512), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "pending", "fetching", "analyzing", "ai_reviewing",
                "scoring", "reporting", "completed", "failed",
                name="task_status", create_constraint=True,
            ),
            nullable=False, server_default="pending",
        ),
        sa.Column("progress", sa.Integer, nullable=False, server_default="0"),
        sa.Column("current_step", sa.String(256), nullable=True),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column("previous_task_id", sa.String(36), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "repositories",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("task_id", sa.String(36), sa.ForeignKey("tasks.id"), nullable=False, unique=True),
        sa.Column("owner", sa.String(255), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(512), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("default_branch", sa.String(255), nullable=False, server_default="main"),
        sa.Column("license_name", sa.String(128), nullable=True),
        sa.Column("stars", sa.Integer, nullable=False, server_default="0"),
        sa.Column("forks", sa.Integer, nullable=False, server_default="0"),
        sa.Column("watchers", sa.Integer, nullable=False, server_default="0"),
        sa.Column("open_issues", sa.Integer, nullable=False, server_default="0"),
        sa.Column("language", sa.String(128), nullable=True),
        sa.Column("repo_created_at", sa.DateTime, nullable=True),
        sa.Column("repo_updated_at", sa.DateTime, nullable=True),
        sa.Column("fetched_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "analysis_results",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("task_id", sa.String(36), sa.ForeignKey("tasks.id"), nullable=False, unique=True),
        sa.Column("tech_stack", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("engineering", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("code_quality", sa.JSON, nullable=True),
        sa.Column("security", sa.JSON, nullable=True),
        sa.Column("ai_analysis", sa.JSON, nullable=True),
        sa.Column("analyzed_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "score_results",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("task_id", sa.String(36), sa.ForeignKey("tasks.id"), nullable=False, unique=True),
        sa.Column("overall_score", sa.Float, nullable=False, server_default="0"),
        sa.Column("maturity_level", sa.String(20), nullable=False, server_default="initial"),
        sa.Column("dimensions", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("scored_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "ai_reviews",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("task_id", sa.String(36), sa.ForeignKey("tasks.id"), nullable=False, unique=True),
        sa.Column("interview_questions", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("recruitment_evaluation", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("reviewed_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("task_id", sa.String(36), sa.ForeignKey("tasks.id"), nullable=False, unique=True),
        sa.Column("report_data", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("generated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("reports")
    op.drop_table("ai_reviews")
    op.drop_table("score_results")
    op.drop_table("analysis_results")
    op.drop_table("repositories")
    op.drop_table("tasks")
    op.execute("DROP TYPE IF EXISTS task_status")
