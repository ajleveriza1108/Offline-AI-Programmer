#!/usr/bin/env python3

from __future__ import annotations

import json
import sys
import traceback
from typing import Any, Dict

from skill_pipeline import SkillPipeline


class ServerBridge:
    """JSON bridge used by the local Node server.

    Only the explicit ``prompt`` field is treated as the current user request.
    Conversation history, generated prompts, and unrelated payload fields are
    never appended to it by this bridge.
    """

    def __init__(self) -> None:
        self.pipeline = SkillPipeline()
        self.debug("Server Bridge initialized")
        self.debug("Available modules:", self.pipeline.available_modules())

    def debug(self, *args: Any) -> None:
        print(*args, file=sys.stderr, flush=True)

    def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        prompt = payload.get("prompt", "")
        context = payload.get("context", "")
        module = payload.get("module", "writing_assistant")

        self.debug()
        self.debug("========== EXECUTE ==========")
        self.debug("Module:", module)
        self.debug("Input type:", type(prompt).__name__)

        final_prompt = self.pipeline.process(
            prompt=prompt,
            module=module,
            context=context,
        )
        diagnostics = self.pipeline.diagnostics()
        input_report = diagnostics.get("input", {})

        self.debug("Input length:", input_report.get("normalized_characters", 0))
        self.debug("Input SHA256:", input_report.get("sha256", ""))
        if input_report.get("warnings"):
            self.debug("Input warnings:", ", ".join(input_report["warnings"]))
        self.debug("Output length:", len(final_prompt))
        self.debug("=============================")

        return {
            "success": True,
            "module": module,
            "prompt": final_prompt,
            "diagnostics": diagnostics,
        }


def error(message: str) -> Dict[str, Any]:
    return {"success": False, "error": message, "prompt": ""}


def main() -> None:
    try:
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

        raw = sys.stdin.read()
        if not raw.strip():
            print(json.dumps(error("No input received."), ensure_ascii=True))
            return

        payload = json.loads(raw)
        if not isinstance(payload, dict):
            print(json.dumps(error("Input payload must be a JSON object."), ensure_ascii=True))
            return

        result = ServerBridge().execute(payload)
        # stdout MUST contain JSON only.
        print(json.dumps(result, ensure_ascii=True))
    except Exception:
        print(
            json.dumps(
                {
                    "success": False,
                    "error": traceback.format_exc(),
                    "prompt": "",
                },
                ensure_ascii=True,
            )
        )


if __name__ == "__main__":
    main()
