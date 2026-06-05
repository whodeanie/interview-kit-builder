# Interview Kit Builder

Turn a job description and resume notes into a practical interview prep kit.

This is a small, dependency-light Python tool built for job-search workflows. It
extracts role signals, maps them to resume evidence, drafts interview questions,
builds STAR story prompts, and produces a concise 30/60/90 plan.

## What it produces

- role signal summary
- matched strengths from resume notes
- gaps to prepare for
- likely technical and behavioral questions
- STAR story prompts
- first 30/60/90 day plan

## Usage

```bash
PYTHONPATH=src python3 -m interview_kit_builder \
  --job examples/job.txt \
  --resume examples/resume-notes.txt \
  --out kit.md
```

## Development

```bash
python3 -m pytest
```

The core logic is deterministic and uses only the Python standard library.
