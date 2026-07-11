from __future__ import annotations

import json
from pathlib import Path


class PersonaLoader:
    """
    ====================================================

    Persona Loader

    Loads persona definition files.

    ====================================================
    """

    def __init__(

        self,

        persona_directory

    ):

        self.persona_directory = Path(

            persona_directory

        )

        self.personas = {}

    # -----------------------------------------------------

    def load(

        self

    ):

        self.personas.clear()

        if not self.persona_directory.exists():

            return self.personas

        for file in self.persona_directory.rglob(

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

            self.personas[

                name.lower()

            ] = data

        return self.personas

    # -----------------------------------------------------

    def exists(

        self,

        name

    ):

        return name.lower() in self.personas

    # -----------------------------------------------------

    def get(

        self,

        name,

        default=None

    ):

        return self.personas.get(

            name.lower(),

            default

        )

    # -----------------------------------------------------

    def names(

        self

    ):

        return sorted(

            self.personas.keys()

        )

    # -----------------------------------------------------

    def all(

        self

    ):

        return self.personas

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

            self.personas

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

            self.personas.values()

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<PersonaLoader personas={len(self.personas)}>"
        )