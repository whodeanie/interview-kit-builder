from __future__ import annotations

import argparse
from pathlib import Path

from .builder import build_interview_kit, render_markdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build an interview prep kit from a job description and resume notes."
    )
    parser.add_argument("--job", required=True, help="Path to a job description text file.")
    parser.add_argument("--resume", required=True, help="Path to resume notes text file.")
    parser.add_argument("--out", help="Optional output Markdown path. Prints to stdout when omitted.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    job_text = Path(args.job).read_text(encoding="utf-8")
    resume_notes = Path(args.resume).read_text(encoding="utf-8")
    markdown = render_markdown(build_interview_kit(job_text, resume_notes))

    if args.out:
        Path(args.out).write_text(markdown, encoding="utf-8")
    else:
        print(markdown, end="")
    return 0

