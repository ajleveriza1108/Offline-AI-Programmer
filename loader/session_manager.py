from __future__ import annotations

import uuid


class SessionManager:

    """
    Runtime session manager.
    """

    def __init__(self):

        self.sessions = {}

    # -----------------------------------------------------

    def create(self):

        session = str(

            uuid.uuid4()

        )

        self.sessions[session] = {}

        return session

    # -----------------------------------------------------

    def get(

        self,

        session

    ):

        return self.sessions.get(

            session

        )

    # -----------------------------------------------------

    def delete(

        self,

        session

    ):

        self.sessions.pop(

            session,

            None

        )

    # -----------------------------------------------------

    def __len__(self):

        return len(self.sessions)

    # -----------------------------------------------------

    def __repr__(self):

        return (

            f"<SessionManager sessions={len(self.sessions)}>"
        )