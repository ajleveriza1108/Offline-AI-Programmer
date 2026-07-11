class JsonValidator:

    REQUIRED = [

        "name",

        "version",

        "enabled"
    ]

    # -----------------------------------------------

    def validate(self, data: dict):

        missing = []

        for key in self.REQUIRED:

            if key not in data:

                missing.append(key)

        if missing:

            raise ValueError(

                "Missing keys : "

                + ", ".join(missing)

            )

        return True