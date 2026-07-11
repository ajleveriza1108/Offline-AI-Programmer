from __future__ import annotations

import json
from pathlib import Path


class PromptDebugger:
    """
    ====================================================

    Prompt Debugger

    Saves generated prompts for inspection.

    ====================================================
    """

    def __init__(

        self,

        output_directory

    ):

        self.output_directory = Path(

            output_directory

        )

        self.output_directory.mkdir(

            parents=True,

            exist_ok=True

        )

    # -----------------------------------------------------

    def save(

        self,

        prompt,

        diagnostics=None,

        filename="debug_prompt"

    ):

        txt = self.output_directory / f"{filename}.txt"

        txt.write_text(

            prompt,

            encoding="utf-8"

        )

        if diagnostics is not None:

            js = self.output_directory / f"{filename}.json"

            js.write_text(

                json.dumps(

                    diagnostics,

                    indent=4,

                    ensure_ascii=False

                ),

                encoding="utf-8"

            )

        return txt

    # -----------------------------------------------------

    def clear(

        self

    ):

        for file in self.output_directory.glob("*"):

            file.unlink(

                missing_ok=True

            )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<PromptDebugger path={self.output_directory}>"

        )