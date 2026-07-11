from __future__ import annotations


class ResourceCache:

    """
    Cache loaded resources.
    """

    def __init__(self):

        self.cache = {}

    # -----------------------------------------------------

    def put(

        self,

        key,

        value

    ):

        self.cache[key] = value

    # -----------------------------------------------------

    def get(

        self,

        key

    ):

        return self.cache.get(key)

    # -----------------------------------------------------

    def exists(

        self,

        key

    ):

        return key in self.cache

    # -----------------------------------------------------

    def clear(self):

        self.cache.clear()

    # -----------------------------------------------------

    def __len__(self):

        return len(self.cache)

    # -----------------------------------------------------

    def __repr__(self):

        return f"<ResourceCache size={len(self.cache)}>"