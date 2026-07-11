from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Any


class MetadataLoader:
    """
    Loads metadata from .skill.md files.

    Supports:

    ---
    name:
    category:
    priority:
    tags:
    actions:
    dependencies:
    ---

    Compatible with both

    category: Writing

    and

    category:
      - writing
      - business
    """

    PRIORITY_MAP = {

        "highest": 100,
        "critical": 95,
        "high": 90,
        "medium": 70,
        "normal": 50,
        "low": 30,
        "lowest": 10

    }

    def __init__(self):

        pass

    # ---------------------------------------------------------

    def load(

        self,

        file: Path

    ) -> Dict[str, Any]:

        if not file.exists():

            return {}

        text = file.read_text(

            encoding="utf-8",

            errors="ignore"

        )

        return self.parse(text)

    # ---------------------------------------------------------

    def parse(

        self,

        text: str

    ) -> Dict[str, Any]:

        match = re.search(

            r"(?s)^---(.*?)---",

            text

        )

        if not match:

            return {}

        yaml = match.group(1)

        data = {}

        current_key = None

        current_list = []

        for raw in yaml.splitlines():

            line = raw.rstrip()

            if not line.strip():

                continue

            if line.lstrip().startswith("-"):

                if current_key is not None:

                    current_list.append(

                        line.replace(

                            "-",

                            "",

                            1

                        ).strip()

                    )

                continue

            if current_key is not None:

                if current_list:

                    data[current_key] = current_list

                current_list = []

                current_key = None

            if ":" not in line:

                continue

            key, value = line.split(

                ":",

                1

            )

            key = key.strip().lower()

            value = value.strip()

            if value:

                data[key] = value

            else:

                current_key = key
        if current_key is not None:

            if current_list:

                data[current_key] = current_list

        return self.normalize(data)

    # ---------------------------------------------------------

    def normalize(

        self,

        data: Dict[str, Any]

    ) -> Dict[str, Any]:

        normalized = {}

        normalized["name"] = str(

            data.get(

                "name",

                ""

            )

        ).strip()

        normalized["description"] = str(

            data.get(

                "description",

                ""

            )

        ).strip()

        normalized["category"] = self._as_list(

            data.get(

                "category",

                []

            )

        )

        normalized["tags"] = self._as_list(

            data.get(

                "tags",

                []

            )

        )

        normalized["actions"] = self._as_list(

            data.get(

                "actions",

                []

            )

        )

        normalized["dependencies"] = self._as_list(

            data.get(

                "dependencies",

                []

            )

        )

        normalized["enabled"] = self._to_bool(

            data.get(

                "enabled",

                True

            )

        )

        normalized["priority"] = self._priority(

            data.get(

                "priority",

                50

            )

        )

        return normalized

    # ---------------------------------------------------------

    def _priority(

        self,

        value

    ):

        if isinstance(

            value,

            int

        ):

            return value

        text = str(

            value

        ).strip().lower()

        if text.isdigit():

            return int(text)

        return self.PRIORITY_MAP.get(

            text,

            50

        )
        if current_key is not None:

            if current_list:

                data[current_key] = current_list

        return self.normalize(data)

    # ---------------------------------------------------------

    def normalize(

        self,

        data: Dict[str, Any]

    ) -> Dict[str, Any]:

        normalized = {}

        normalized["name"] = str(

            data.get(

                "name",

                ""

            )

        ).strip()

        normalized["description"] = str(

            data.get(

                "description",

                ""

            )

        ).strip()

        normalized["category"] = self._as_list(

            data.get(

                "category",

                []

            )

        )

        normalized["tags"] = self._as_list(

            data.get(

                "tags",

                []

            )

        )

        normalized["actions"] = self._as_list(

            data.get(

                "actions",

                []

            )

        )

        normalized["dependencies"] = self._as_list(

            data.get(

                "dependencies",

                []

            )

        )

        normalized["enabled"] = self._to_bool(

            data.get(

                "enabled",

                True

            )

        )

        normalized["priority"] = self._priority(

            data.get(

                "priority",

                50

            )

        )

        return normalized

    # ---------------------------------------------------------

    def _priority(

        self,

        value

    ):

        if isinstance(

            value,

            int

        ):

            return value

        text = str(

            value

        ).strip().lower()

        if text.isdigit():

            return int(text)

        return self.PRIORITY_MAP.get(

            text,

            50

        )
    # ---------------------------------------------------------

    def categories(

        self,

        file: Path

    ):

        meta = self.load(file)

        return meta.get(

            "category",

            []

        )

    # ---------------------------------------------------------

    def actions(

        self,

        file: Path

    ):

        meta = self.load(file)

        return meta.get(

            "actions",

            []

        )

    # ---------------------------------------------------------

    def tags(

        self,

        file: Path

    ):

        meta = self.load(file)

        return meta.get(

            "tags",

            []

        )

    # ---------------------------------------------------------

    def dependencies(

        self,

        file: Path

    ):

        meta = self.load(file)

        return meta.get(

            "dependencies",

            []

        )

    # ---------------------------------------------------------

    def diagnostics(

        self,

        file: Path

    ):

        meta = self.load(file)

        return {

            "exists": file.exists(),

            "metadata": meta,

            "fields": sorted(

                meta.keys()

            )

        }

    # ---------------------------------------------------------

    def validate(

        self,

        file: Path

    ):

        meta = self.load(file)

        required = [

            "name",

            "priority"

        ]

        missing = [

            field

            for field in required

            if field not in meta

        ]

        return {

            "valid": len(missing) == 0,

            "missing": missing,

            "metadata": meta

        }