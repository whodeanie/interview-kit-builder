from interview_kit_builder import build_interview_kit, render_markdown


def test_detects_multiple_role_signals() -> None:
    kit = build_interview_kit(
        "We need a senior engineer for RAG, React, TypeScript, AWS, HIPAA, and SQL pipelines.",
        "Built RAG citations, React dashboards, AWS Lambda jobs, healthcare AI evals, and SQL workflows.",
    )

    assert "Production AI" in kit.role_signals
    assert "Full Stack" in kit.role_signals
    assert "Regulated" in kit.role_signals


def test_render_markdown_contains_core_sections() -> None:
    kit = build_interview_kit(
        "Next.js full stack engineer with Python data pipelines.",
        "Shipped Next.js apps, Python data jobs, and production dashboards.",
    )
    markdown = render_markdown(kit)

    assert "# Interview Prep Kit" in markdown
    assert "## Technical Questions" in markdown
    assert "## 30/60/90 Plan" in markdown


def test_gap_detection_names_missing_job_terms() -> None:
    kit = build_interview_kit(
        "Healthcare team building HIPAA compliant LLM evaluation workflows.",
        "Built LLM eval harnesses and citation checks.",
    )

    assert any("hipaa" in gap.lower() or "healthcare" in gap.lower() for gap in kit.gaps_to_prepare)
