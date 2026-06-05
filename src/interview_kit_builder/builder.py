from __future__ import annotations

from dataclasses import dataclass
import re
from textwrap import dedent


SIGNALS: dict[str, tuple[str, ...]] = {
    "production_ai": (
        "llm",
        "rag",
        "agent",
        "openai",
        "anthropic",
        "claude",
        "genai",
        "generative ai",
        "prompt",
        "evaluation",
        "eval",
    ),
    "full_stack": (
        "react",
        "next.js",
        "typescript",
        "node",
        "api",
        "frontend",
        "backend",
        "full stack",
        "graphql",
    ),
    "data_systems": (
        "python",
        "sql",
        "postgres",
        "pipeline",
        "etl",
        "analytics",
        "dashboard",
        "metrics",
    ),
    "cloud_ops": (
        "aws",
        "azure",
        "gcp",
        "vercel",
        "docker",
        "ci/cd",
        "github actions",
        "lambda",
    ),
    "regulated": (
        "hipaa",
        "healthcare",
        "federal",
        "compliance",
        "audit",
        "security",
        "privacy",
    ),
}


QUESTION_BANK: dict[str, tuple[str, ...]] = {
    "production_ai": (
        "Describe an AI feature you moved from prototype to production. What failed first?",
        "How do you evaluate an LLM workflow before shipping it?",
        "How do you design citation and provenance checks for RAG output?",
    ),
    "full_stack": (
        "Walk through a full stack system you owned end to end.",
        "How do you decide what belongs in the frontend versus the backend?",
        "Describe a performance or reliability issue you debugged in a web app.",
    ),
    "data_systems": (
        "Tell me about a data pipeline you built and how you validated its output.",
        "How do you handle stale, partial, or conflicting data sources?",
        "What metric would you track first after launching this product?",
    ),
    "cloud_ops": (
        "How do you structure CI/CD for a small team shipping quickly?",
        "Describe a deployment issue you caught before customers saw it.",
        "How do you design retry and fallback behavior around third-party APIs?",
    ),
    "regulated": (
        "How does your engineering process change in regulated environments?",
        "Describe a time auditability or compliance shaped the implementation.",
        "How do you balance product speed with security and privacy requirements?",
    ),
}


@dataclass(frozen=True)
class InterviewKit:
    role_signals: list[str]
    matched_strengths: list[str]
    gaps_to_prepare: list[str]
    technical_questions: list[str]
    behavioral_questions: list[str]
    star_prompts: list[str]
    plan_30_60_90: list[str]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def detect_signals(job_text: str) -> list[str]:
    haystack = normalize(job_text)
    found = [
        signal
        for signal, terms in SIGNALS.items()
        if any(term in haystack for term in terms)
    ]
    return found or ["full_stack"]


def extract_resume_lines(resume_notes: str, max_lines: int = 8) -> list[str]:
    lines = []
    for raw in resume_notes.splitlines():
        line = raw.strip(" -*\t")
        if len(line) >= 18:
            lines.append(line)
    return lines[:max_lines]


def match_strengths(signals: list[str], resume_notes: str) -> list[str]:
    resume_lower = normalize(resume_notes)
    strengths = []
    for signal in signals:
        terms = SIGNALS[signal]
        if any(term in resume_lower for term in terms):
            strengths.append(f"{label(signal)}: resume notes contain direct evidence.")
        else:
            strengths.append(f"{label(signal)}: prepare one concise example from recent work.")
    return strengths


def find_gaps(signals: list[str], job_text: str, resume_notes: str) -> list[str]:
    job_lower = normalize(job_text)
    resume_lower = normalize(resume_notes)
    gaps = []
    for signal in signals:
        missing = [term for term in SIGNALS[signal] if term in job_lower and term not in resume_lower]
        if missing:
            gaps.append(f"{label(signal)}: prepare language around {', '.join(missing[:4])}.")
    if not gaps:
        gaps.append("No obvious keyword gap. Focus on sharper examples and measurable outcomes.")
    return gaps


def build_questions(signals: list[str]) -> tuple[list[str], list[str]]:
    technical = []
    for signal in signals:
        technical.extend(QUESTION_BANK[signal][:2])
    behavioral = [
        "Tell me about a time you had to ship without perfect information.",
        "Describe a disagreement with a stakeholder and how you resolved it.",
        "What is a project you would rebuild differently now?",
    ]
    return dedupe(technical)[:8], behavioral


def build_star_prompts(resume_lines: list[str]) -> list[str]:
    if not resume_lines:
        return [
            "Pick one production incident and frame it as Situation, Task, Action, Result.",
            "Pick one shipped product and quantify the user or business outcome.",
            "Pick one ambiguous requirement and explain how you narrowed it.",
        ]
    return [
        f"Convert this into a STAR story with metrics: {line}"
        for line in resume_lines[:5]
    ]


def build_plan(signals: list[str]) -> list[str]:
    focus = ", ".join(label(signal).lower() for signal in signals[:3])
    return [
        f"30 days: map the product, team rituals, data sources, and release path for {focus}.",
        "60 days: own one scoped improvement, add validation around a weak workflow, and document the tradeoffs.",
        "90 days: ship a measurable feature or reliability improvement and hand the team a reusable pattern.",
    ]


def build_interview_kit(job_text: str, resume_notes: str) -> InterviewKit:
    signals = detect_signals(job_text)
    resume_lines = extract_resume_lines(resume_notes)
    technical, behavioral = build_questions(signals)
    return InterviewKit(
        role_signals=[label(signal) for signal in signals],
        matched_strengths=match_strengths(signals, resume_notes),
        gaps_to_prepare=find_gaps(signals, job_text, resume_notes),
        technical_questions=technical,
        behavioral_questions=behavioral,
        star_prompts=build_star_prompts(resume_lines),
        plan_30_60_90=build_plan(signals),
    )


def render_markdown(kit: InterviewKit) -> str:
    sections = [
        ("Role Signals", kit.role_signals),
        ("Matched Strengths", kit.matched_strengths),
        ("Gaps To Prepare", kit.gaps_to_prepare),
        ("Technical Questions", kit.technical_questions),
        ("Behavioral Questions", kit.behavioral_questions),
        ("STAR Story Prompts", kit.star_prompts),
        ("30/60/90 Plan", kit.plan_30_60_90),
    ]
    body = ["# Interview Prep Kit", ""]
    for title, items in sections:
        body.append(f"## {title}")
        body.extend(f"- {item}" for item in items)
        body.append("")
    return "\n".join(body).strip() + "\n"


def label(signal: str) -> str:
    if signal == "production_ai":
        return "Production AI"
    return signal.replace("_", " ").title()


def dedupe(items: list[str]) -> list[str]:
    seen = set()
    out = []
    for item in items:
        if item not in seen:
            out.append(item)
            seen.add(item)
    return out
