from __future__ import annotations

from resource_locator import ResourceLocator
from resource_validator import ResourceValidator
from resource_loader import ResourceLoader
from resource_optimizer import ResourceOptimizer


class ResourceLoaderPipeline:
    """
    ====================================================

    Resource Loader Pipeline

    Complete resource loading pipeline.

    ====================================================
    """

    def __init__(

        self

    ):

        self.locator = ResourceLocator()

        self.validator = ResourceValidator()

        self.loader = ResourceLoader()

        self.optimizer = ResourceOptimizer()

    # -----------------------------------------------------

    def load(

        self,

        module_path

    ):

        files = self.locator.locate(

            module_path

        )

        files = self.validator.filter(

            files

        )

        resources = self.loader.load(

            files

        )

        return self.optimizer.optimize(

            resources

        )

    # -----------------------------------------------------

    def __call__(

        self,

        module_path

    ):

        return self.load(

            module_path

        )

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return "<ResourceLoaderPipeline>"