from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "Uncensored-Local-Writer"
if not (PROJECT / "loader").is_dir():
    PROJECT = Path.cwd()

sys.path.insert(0, str(PROJECT / "loader"))

from runtime import Runtime  # noqa: E402

CASES = [
    (
        "apology_email",
        "Write a professional apology email to a customer, make it warm and empathetic, keep it concise, and proofread it.",
        ["Email Writer", "Proofreader", "Tone Changer"],
    ),
    (
        "rewrite_tone_grammar",
        "Rewrite this message in a warm professional tone and correct the grammar: Send me the report now because I need it.",
        ["Rewrite Assistant", "Tone Changer", "Grammar Editor"],
    ),
    (
        "seo_blog_proofread",
        "Write an SEO-friendly blog post about running AI offline, then proofread the final article.",
        ["Blog Writer", "SEO Writer", "Proofreader"],
    ),
    (
        "api_documentation",
        "Create API documentation for a POST /generate endpoint that accepts a prompt and returns generated text.",
        ["API Documentation Writer"],
    ),
    (
        "sop_workflow",
        "Create a standard operating procedure for reviewing and publishing articles, including roles, approval steps, and quality checks.",
        ["SOP Builder", "Workflow Builder"],
    ),
    (
        "translation",
        "Translate this into Filipino: The application works completely offline.",
        ["Translator"],
    ),
    (
        "resume",
        "Create an ATS-friendly professional summary for a senior Python developer.",
        ["Resume Writer"],
    ),
    (
        "story",
        "Write a short science-fiction story about an AI stored on a USB drive.",
        ["Story Writer"],
    ),
    (
        "email_campaign",
        "Create a three-email welcome campaign for new users of an offline AI writing application.",
        ["Email Campaign Writer"],
    ),
    (
        "tone_analysis",
        "Analyze the tone of this message and recommend improvements without rewriting it: Your work is unacceptable and needs to be fixed immediately.",
        ["Tone Analyzer"],
    ),
    (
        "simple_email",
        "Write a short email asking a coworker to send the latest project files today.",
        ["Email Writer"],
    ),
    (
        "proofread_only",
        "Proofread this sentence without changing its meaning: The application work offline and do not requires internet.",
        ["Proofreader"],
    ),
]


def active_skills(prompt: str) -> tuple[list[str], str]:
    final_prompt = runtime.build(prompt)
    active = [
        line[3:].strip()
        for line in final_prompt.splitlines()
        if line.startswith("## ")
    ]
    return active, final_prompt


runtime = Runtime(PROJECT, max_characters=12000, token_limit=4096).initialize()
failures: list[str] = []

for name, prompt, expected in CASES:
    actual, final_prompt = active_skills(prompt)
    clean = "\n\n\n" not in final_prompt
    request_preserved = prompt in final_prompt
    passed = actual == expected and clean and request_preserved
    print(f"{'PASS' if passed else 'FAIL'} {name}: {actual} ({len(final_prompt)} chars)")
    if not passed:
        failures.append(
            f"{name}: expected={expected}, actual={actual}, "
            f"clean={clean}, request_preserved={request_preserved}"
        )

explicit_failures: list[str] = []
for skill in runtime.router.registry.enabled():
    request = f"Use the {skill.name} skill for this task."
    routed = [item.name for item in runtime.router.route(request)]
    if skill.name not in routed:
        explicit_failures.append(f"{skill.name}: {routed}")

print(
    f"Explicit-routing smoke test: "
    f"{len(runtime.router.registry.enabled()) - len(explicit_failures)}/"
    f"{len(runtime.router.registry.enabled())} passed"
)
failures.extend(explicit_failures)

if failures:
    print("\nFAILURES")
    for failure in failures:
        print("-", failure)
    raise SystemExit(1)

print("\nALL V3 TESTS PASSED")
