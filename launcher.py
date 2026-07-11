#!/usr/bin/env python3

"""
===========================================================
Uncensored Local Writer
Universal Launcher
===========================================================
"""

from pathlib import Path
import platform
import sys

from loader.bootstrap import Bootstrap
from loader.diagnostics import Diagnostics
from loader.registry import Registry


class Launcher:

    VERSION = "1.0.0"

    def __init__(self):

        self.root = Path(__file__).resolve().parent

        self.os_name = platform.system()

        self.registry = Registry()

        self.log = Diagnostics()

    # ---------------------------------------------------------

    def banner(self):

        print()

        print("=" * 60)
        print("UNCENSORED LOCAL WRITER")
        print("Version :", self.VERSION)
        print("Platform:", self.os_name)
        print("=" * 60)

    # ---------------------------------------------------------

    def check_python(self):

        self.log.info("Checking Python")

        if sys.version_info < (3, 10):

            raise RuntimeError(
                "Python 3.10+ required."
            )

        self.log.success(
            f"Python {platform.python_version()}"
        )

    # ---------------------------------------------------------

    def check_folders(self):

        self.log.info("Checking folders")

        required = [

            "Skills",

            "loader",

            "app",

            "scripts"

        ]

        for folder in required:

            path = self.root / folder

            if path.exists():

                self.log.success(folder)

            else:

                raise FileNotFoundError(path)

    # ---------------------------------------------------------

    def bootstrap(self):

        self.log.info("Starting Bootstrap")

        boot = Bootstrap(self.root)

        registry = boot.boot()

        self.registry.modules = registry

        self.log.success("Bootstrap Complete")

    # ---------------------------------------------------------

    def summary(self):

        print()

        print("=" * 60)

        print("Startup Summary")

        print("=" * 60)

        print(
            "Modules :",
            len(self.registry.modules)
        )

        print("=" * 60)

    # ---------------------------------------------------------

    def run(self):

        self.banner()

        self.check_python()

        self.check_folders()

        self.bootstrap()

        self.summary()

        self.log.success("Runtime Ready")

        print()

        print("=" * 60)

        print("Uncensored Local Writer Ready")

        print("=" * 60)


def main():

    Launcher().run()


if __name__ == "__main__":

    main()