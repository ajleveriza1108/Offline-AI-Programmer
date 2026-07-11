from __future__ import annotations

import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
CANDIDATES = [
    PACKAGE.parent / "Uncensored-Local-Writer",
    PACKAGE.parent,
    Path.cwd(),
    Path("D:/Uncensored-Local-Writer"),
    Path("/mnt/data/ulw_v4/Uncensored-Local-Writer"),
]
PROJECT = next(
    (candidate.resolve() for candidate in CANDIDATES
     if (candidate / "loader").is_dir() and (candidate / "Skills").is_dir()),
    None,
)
if PROJECT is None:
    raise SystemExit(
        "Could not locate Uncensored-Local-Writer. Run this test from the repository root "
        "or edit CANDIDATES near the top of TEST_V4.py."
    )

sys.path.insert(0, str(PROJECT / "loader"))

from runtime import Runtime  # noqa: E402

CASES = [
    (
        "apology_email",
        "Write a professional apology email to a customer, make it warm and empathetic, keep it concise, and proofread the final email.",
        ["Email Writer", "Proofreader", "Tone Changer"],
    ),
    (
        "rewrite_tone_grammar",
        "Rewrite this message in a warm professional tone and correct the grammar: Send me the report now because I need it.",
        ["Rewrite Assistant", "Tone Changer", "Grammar Editor"],
    ),
    (
        "seo_blog_proofread",
        "Write an SEO-friendly blog post about running AI completely offline, then proofread the final article.",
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
        "Write a short science-fiction story about an artificial intelligence stored on a USB drive.",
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


def active_skills(final_prompt: str) -> list[str]:
    return [
        line[3:].strip()
        for line in final_prompt.splitlines()
        if line.startswith("## ")
    ]


runtime = Runtime(PROJECT, max_characters=12000, token_limit=4096).initialize()
failures: list[str] = []

for name, request, expected in CASES:
    final_prompt = runtime.build(request)
    actual = active_skills(final_prompt)
    checks = {
        "skills": actual == expected,
        "request_preserved": request in final_prompt,
        "clean_spacing": "\n\n\n" not in final_prompt,
        "single_active_header": final_prompt.count("# ACTIVE SKILLS") == 1,
        "within_budget": len(final_prompt) <= 12000,
    }
    passed = all(checks.values())
    print(f"{'PASS' if passed else 'FAIL'} {name}: {actual} ({len(final_prompt)} chars)")
    if not passed:
        failures.append(f"{name}: expected={expected}, actual={actual}, checks={checks}")

# Translation enforcement.
translation = runtime.diagnostics(CASES[5][1])
translation_prompt = translation["prompt"]
translation_checks = {
    "target": translation.get("translation_target") == "Filipino",
    "contract": "Return only the Filipino translation." in translation_prompt,
    "no_source_repeat": "Do not repeat the source text" in translation_prompt,
    "source_language_block": "Do not answer in the source language" in translation_prompt,
}
print("PASS" if all(translation_checks.values()) else "FAIL", "translation_contract", translation_checks)
if not all(translation_checks.values()):
    failures.append(f"translation_contract: {translation_checks}")

# Translation with explanation should not force translation-only output.
explain_request = "Translate this to Filipino and explain your word choices: The app works offline."
explain_prompt = runtime.build(explain_request)
explain_checks = {
    "target": runtime.builder._last_diagnostics.get("translation_target") == "Filipino",
    "no_only_rule": "Return only the Filipino translation." not in explain_prompt,
}
print("PASS" if all(explain_checks.values()) else "FAIL", "translation_explanation", explain_checks)
if not all(explain_checks.values()):
    failures.append(f"translation_explanation: {explain_checks}")

# Exact campaign count.
campaign_prompt = runtime.build(CASES[8][1])
campaign_checks = {
    "count": runtime.builder._last_diagnostics.get("requested_email_count") == 3,
    "contract": "Produce exactly 3 complete emails." in campaign_prompt,
}
print("PASS" if all(campaign_checks.values()) else "FAIL", "email_count_contract", campaign_checks)
if not all(campaign_checks.values()):
    failures.append(f"email_count_contract: {campaign_checks}")

# Analysis-only and proofread-only output contracts.
tone_prompt = runtime.build(CASES[9][1])
proof_prompt = runtime.build(CASES[11][1])
contract_checks = {
    "analysis_only": "Analyze and recommend only; do not rewrite" in tone_prompt,
    "proofread_text_only": "Return the corrected text itself" in proof_prompt,
}
print("PASS" if all(contract_checks.values()) else "FAIL", "mode_contracts", contract_checks)
if not all(contract_checks.values()):
    failures.append(f"mode_contracts: {contract_checks}")

# Accidental recursive prompt input must be unwrapped to the last USER REQUEST.
base_request = CASES[10][1]
wrapped_prompt = runtime.build(base_request)
rebuilt = runtime.build(wrapped_prompt)
isolation_checks = {
    "unwrapped": runtime._last_input_diagnostics.get("generated_prompt_unwrapped") is True,
    "warning": "generated_prompt_wrapper_removed" in runtime._last_input_diagnostics.get("warnings", []),
    "request_once": rebuilt.count(base_request) == 1,
    "active_header_once": rebuilt.count("# ACTIVE SKILLS") == 1,
    "skill": active_skills(rebuilt) == ["Email Writer"],
}
print("PASS" if all(isolation_checks.values()) else "FAIL", "request_isolation", isolation_checks)
if not all(isolation_checks.values()):
    failures.append(f"request_isolation: {isolation_checks}")

# Multimodal message arrays must use text parts only.
multimodal = [
    {"type": "text", "text": "Translate this into Filipino: Hello."},
    {"type": "image_url", "image_url": {"url": "ignored"}},
]
multimodal_prompt = runtime.build(multimodal)
multimodal_checks = {
    "translator": active_skills(multimodal_prompt) == ["Translator"],
    "image_ignored": "ignored" not in multimodal_prompt,
    "target": runtime.builder._last_diagnostics.get("translation_target") == "Filipino",
}
print("PASS" if all(multimodal_checks.values()) else "FAIL", "multimodal_input", multimodal_checks)
if not all(multimodal_checks.values()):
    failures.append(f"multimodal_input: {multimodal_checks}")

# Warn, but do not silently delete, when a sentence-only proofread request has
# multiple content blocks. This catches the accidental extra-paragraph case.
contaminated = (
    CASES[11][1]
    + "\n\n"
    + '"Although, the innovation landscape is always changing, small business can now compete."'
)
contaminated_report = runtime.diagnostics(contaminated)
warning_checks = {
    "warning": "multiple_content_blocks_in_sentence_proofread_request"
    in contaminated_report["input"].get("warnings", []),
    "preserved": contaminated in contaminated_report["prompt"],
}
print("PASS" if all(warning_checks.values()) else "FAIL", "input_warning", warning_checks)
if not all(warning_checks.values()):
    failures.append(f"input_warning: {warning_checks}")

# Every discovered skill must still support explicit-name routing.
explicit_failures: list[str] = []
for skill in runtime.router.registry.enabled():
    request = f"Use the {skill.name} skill for this task."
    routed = [item.name for item in runtime.router.route(request)]
    if skill.name not in routed:
        explicit_failures.append(f"{skill.name}: {routed}")

explicit_passed = len(runtime.router.registry.enabled()) - len(explicit_failures)
print(f"Explicit-routing smoke test: {explicit_passed}/{len(runtime.router.registry.enabled())} passed")
failures.extend(explicit_failures)

if failures:
    print("\nFAILURES")
    for failure in failures:
        print("-", failure)
    raise SystemExit(1)

print("\nALL V4 TESTS PASSED")
