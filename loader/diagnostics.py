from datetime import datetime
import sys


class Diagnostics:

    DEBUG = True

    def __init__(self):

        self.start_time = datetime.now()

    # ---------------------------------------------------------

    def _log(

        self,

        level,

        message

    ):

        if not self.DEBUG:

            return

        now = datetime.now().strftime(

            "%H:%M:%S"

        )

        print(

            f"[{now}] {level:<8} {message}",

            file=sys.stderr,

            flush=True

        )

    # ---------------------------------------------------------

    def info(

        self,

        message

    ):

        self._log(

            "INFO",

            message

        )

    # ---------------------------------------------------------

    def success(

        self,

        message

    ):

        self._log(

            "SUCCESS",

            message

        )

    # ---------------------------------------------------------

    def warning(

        self,

        message

    ):

        self._log(

            "WARNING",

            message

        )

    # ---------------------------------------------------------

    def error(

        self,

        message

    ):

        self._log(

            "ERROR",

            message

        )

    # ---------------------------------------------------------

    def separator(self):

        if not self.DEBUG:

            return

        print(

            "-" * 60,

            file=sys.stderr,

            flush=True

        )

    # ---------------------------------------------------------

    def startup(

        self,

        registry

    ):

        self.separator()

        self.info(

            "Writing Assistant Runtime"

        )

        self.separator()

        self.success(

            f"Modules Loaded : {registry.count()}"

        )

        for name in registry.names():

            self.success(

                f"Loaded Module : {name}"

            )

        self.separator()

        self.success(

            "Prompt Builder Ready"

        )

        self.success(

            "Intent Classifier Ready"

        )

        self.success(

            "Skill Router Ready"

        )

        self.success(

            "Directory Loader Ready"

        )

        self.success(

            "Context Optimizer Ready"

        )

        self.separator()

    # ---------------------------------------------------------

    def shutdown(self):

        elapsed = (

            datetime.now()

            - self.start_time

        ).total_seconds()

        self.separator()

        self.info(

            f"Runtime stopped ({elapsed:.2f}s)"

        )

        self.separator()