#!/usr/bin/env python3
"""
Offline AI Programmer universal launcher.

This launcher validates the local project structure and boots the reusable
skill engine. Platform-specific runtime launchers remain available through
windows.bat, linux.sh, and mac.sh.
"""

from pathlib import Path
import platform
import sys

from loader.bootstrap import Bootstrap
from loader.diagnostics import Diagnostics
from loader.registry import Registry


class Launcher:
    """Validate and initialize the Offline AI Programmer runtime."""

    VERSION = "0.1.0"

    def __init__(self) -> None:
        self.root = Path(__file__).resolve().parent
        self.os_name = platform.system()
        self.registry = Registry()
        self.log = Diagnostics()

    def banner(self) -> None:
        print()
        print("=" * 60)
        print("OFFLINE AI PROGRAMMER")
        print("Version :", self.VERSION)
        print("Platform:", self.os_name)
        print("=" * 60)

    def check_python(self) -> None:
        self.log.info("Checking Python")

        if sys.version_info < (3, 10):
            raise RuntimeError("Python 3.10 or newer is required.")

        self.log.success(f"Python {platform.python_version()}")

    def check_folders(self) -> None:
        self.log.info("Checking project folders")

        required = ("Skills", "loader", "app", "scripts")
        missing = [name for name in required if not (self.root / name).exists()]

        if missing:
            missing_list = ", ".join(missing)
            raise FileNotFoundError(
                f"Required project folders are missing: {missing_list}"
            )

        for folder in required:
            self.log.success(folder)

    def bootstrap(self) -> None:
        self.log.info("Starting bootstrap")

        boot = Bootstrap(self.root)
        registry = boot.boot()
        self.registry.modules = registry

        self.log.success("Bootstrap complete")

    def summary(self) -> None:
        print()
        print("=" * 60)
        print("Startup Summary")
        print("=" * 60)
        print("Modules :", len(self.registry.modules))
        print("=" * 60)

    def run(self) -> None:
        self.banner()
        self.check_python()
        self.check_folders()
        self.bootstrap()
        self.summary()
        self.log.success("Runtime ready")

        print()
        print("=" * 60)
        print("Offline AI Programmer Ready")
        print("=" * 60)


def main() -> None:
    """Application entry point."""
    Launcher().run()


if __name__ == "__main__":
    main()
