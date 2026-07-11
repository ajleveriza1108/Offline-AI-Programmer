from __future__ import annotations

import json
from pathlib import Path


class TemplateLoader:
    """
    ====================================================

    Template Loader

    Loads prompt templates.

    Supports:

    - JSON
    - TXT
    - Markdown

    ====================================================
    """

    def __init__(

        self,

        template_directory

    ):

        self.template_directory = Path(

            template_directory

        )

        self.templates = {}

    # -----------------------------------------------------

    def load(

        self

    ):

        self.templates.clear()

        if not self.template_directory.exists():

            return self.templates

        self._load_json()

        self._load_text(

            "*.md"

        )

        self._load_text(

            "*.txt"

        )

        return self.templates

    # -----------------------------------------------------

    def _load_json(

        self

    ):

        for file in self.template_directory.rglob(

            "*.json"

        ):

            try:

                data = json.loads(

                    file.read_text(

                        encoding="utf-8"

                    )

                )

            except Exception:

                continue

            name = data.get(

                "name",

                file.stem

            )

            self.templates[

                name.lower()

            ] = data

    # -----------------------------------------------------

    def _load_text(

        self,

        pattern

    ):

        for file in self.template_directory.rglob(

            pattern

        ):

            self.templates[

                file.stem.lower()

            ] = {

                "name": file.stem,

                "content": file.read_text(

                    encoding="utf-8",

                    errors="ignore"

                )

            }

    # -----------------------------------------------------

    def exists(

        self,

        name

    ):

        return name.lower() in self.templates

    # -----------------------------------------------------

    def get(

        self,

        name,

        default=None

    ):

        return self.templates.get(

            name.lower(),

            default

        )

    # -----------------------------------------------------

    def names(

        self

    ):

        return sorted(

            self.templates.keys()

        )

    # -----------------------------------------------------

    def all(

        self

    ):

        return self.templates

    # -----------------------------------------------------

    def reload(

        self

    ):

        return self.load()

    # -----------------------------------------------------

    def __len__(

        self

    ):

        return len(

            self.templates

        )

    # -----------------------------------------------------

    def __contains__(

        self,

        item

    ):

        return self.exists(

            item

        )

    # -----------------------------------------------------

    def __iter__(

        self

    ):

        return iter(

            self.templates.values()

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<TemplateLoader templates={len(self.templates)}>"
        )