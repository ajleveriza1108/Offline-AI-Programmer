from __future__ import annotations

from pathlib import Path


class ResourceValidator:
    """
    ====================================================

    Resource Validator

    Validates resources before loading.

    ====================================================
    """

    VALID_EXTENSIONS = {

        ".md",

        ".txt",

        ".json"

    }

    def validate(

        self,

        resource

    ):

        path = Path(

            resource

        )

        if not path.exists():

            return False

        if path.suffix.lower() not in self.VALID_EXTENSIONS:

            return False

        return True

    # -----------------------------------------------------

    def filter(

        self,

        resources

    ):

        return [

            resource

            for resource

            in resources

            if self.validate(

                resource

            )

        ]

    # -----------------------------------------------------

    def __call__(

        self,

        resources

    ):

        return self.filter(

            resources

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceValidator>"