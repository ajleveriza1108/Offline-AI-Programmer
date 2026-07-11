from __future__ import annotations

import uuid


class RuntimeSession:
    """
    Runtime session object.
    """

    def __init__(

        self

    ):

        self.id = str(

            uuid.uuid4()

        )

        self.data = {}

    # -----------------------------------------------------

    def set(

        self,

        key,

        value

    ):

        self.data[key] = value

    # -----------------------------------------------------

    def get(

        self,

        key,

        default=None

    ):

        return self.data.get(

            key,

            default

        )

    # -----------------------------------------------------

    def clear(

        self

    ):

        self.data.clear()

    # -----------------------------------------------------

    def __repr__(

        self

    ):

        return (

            f"<RuntimeSession {self.id}>"

        )