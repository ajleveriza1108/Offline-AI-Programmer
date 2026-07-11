import re
import sys


class SkillCompressor:
    """
    Compresses loaded skill text before it is injected into the prompt.

    Goals

    - Remove duplicated blank lines
    - Remove repeated horizontal rules
    - Remove repeated headings
    - Compress repeated bullet lists
    - Reduce prompt size while preserving meaning
    """


    def __init__(self):

        pass


    # ---------------------------------------------------------

    def _log(self, *args):

        print(
            *args,
            file=sys.stderr,
            flush=True
        )


    # ---------------------------------------------------------

    def compress(
        self,
        text: str
    ) -> str:

        original = len(text)

        text = self._collapse_blank_lines(text)

        text = self._remove_horizontal_rules(text)

        text = self._remove_duplicate_headings(text)

        text = self._remove_duplicate_bullets(text)

        compressed = len(text)

        self._log()

        self._log(
            "========== SKILL COMPRESSOR =========="
        )

        self._log(
            f"Original : {original}"
        )

        self._log(
            f"Compressed: {compressed}"
        )

        self._log(
            f"Saved     : {original - compressed}"
        )

        self._log(
            "======================================"
        )

        self._log()

        return text.strip()


    # ---------------------------------------------------------

    def _collapse_blank_lines(self, text):

        return re.sub(
            r"\n{3,}",
            "\n\n",
            text
        )


    # ---------------------------------------------------------

    def _remove_horizontal_rules(self, text):

        return re.sub(
            r"(?m)^---+\s*$",
            "",
            text
        )


    # ---------------------------------------------------------

    def _remove_duplicate_headings(self, text):

        seen = set()

        output = []

        for line in text.splitlines():

            stripped = line.strip()

            if stripped.startswith("#"):

                key = stripped.lower()

                if key in seen:

                    continue

                seen.add(key)

            output.append(line)

        return "\n".join(output)


    # ---------------------------------------------------------

    def _remove_duplicate_bullets(self, text):

        seen = set()

        output = []

        for line in text.splitlines():

            stripped = line.strip()

            if stripped.startswith("-"):

                key = stripped.lower()

                if key in seen:

                    continue

                seen.add(key)

            output.append(line)

        return "\n".join(output)


    # ---------------------------------------------------------

    def diagnostics(self, text):

        return {

            "characters": len(text),

            "words": len(text.split()),

            "lines": len(text.splitlines())

        }