class Registry:

    def __init__(self):

        self.modules = {}

    # ---------------------------------------------------------

    def register(

        self,

        module_id,

        data

    ):

        self.modules[module_id] = data

    # ---------------------------------------------------------

    def unregister(

        self,

        module_id

    ):

        if module_id in self.modules:

            del self.modules[module_id]

    # ---------------------------------------------------------

    def get(

        self,

        module_id

    ):

        return self.modules.get(

            module_id

        )

    # ---------------------------------------------------------

    def all(self):

        return self.modules

    # ---------------------------------------------------------

    def count(self):

        return len(

            self.modules

        )

    # ---------------------------------------------------------

    def names(self):

        result = []

        for module in self.modules.values():

            if isinstance(module, dict):

                manifest = module.get(

                    "manifest",

                    {}

                )

                result.append(

                    manifest.get(

                        "name",

                        "Unknown"

                    )

                )

        return result

    # ---------------------------------------------------------

    def enabled(self):

        result = {}

        for key, module in self.modules.items():

            if isinstance(module, dict):

                manifest = module.get(

                    "manifest",

                    {}

                )

                if manifest.get(

                    "enabled",

                    True

                ):

                    result[key] = module

        return result

    # ---------------------------------------------------------

    def clear(self):

        self.modules.clear()