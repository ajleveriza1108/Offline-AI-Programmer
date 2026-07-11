import json
import hashlib
import sys
from pathlib import Path


class MemoryManager:
    """
    Memory Manager

    Handles reusable knowledge between runs.

    Features:
    - Skill content caching
    - Duplicate detection
    - Prompt memory optimization
    - Persistent storage
    - Faster loading for large skill libraries

    Storage:

    loader/
        memory/
            skill_cache.json
            prompt_cache.json
    """


    def __init__(self):

        self.base_path = Path(__file__).parent / "memory"

        self.base_path.mkdir(
            exist_ok=True
        )


        self.skill_cache_file = (

            self.base_path /

            "skill_cache.json"

        )


        self.prompt_cache_file = (

            self.base_path /

            "prompt_cache.json"

        )


        self.skill_cache = self._load(
            self.skill_cache_file
        )


        self.prompt_cache = self._load(
            self.prompt_cache_file
        )


    # ---------------------------------------------------------

    def _log(self, *args):

        print(
            *args,
            file=sys.stderr,
            flush=True
        )


    # ---------------------------------------------------------

    def _load(
        self,
        file
    ):

        if not file.exists():

            return {}


        try:

            with open(
                file,
                "r",
                encoding="utf-8"
            ) as f:

                return json.load(f)


        except Exception:

            return {}


    # ---------------------------------------------------------

    def _save(
        self,
        file,
        data
    ):

        try:

            with open(
                file,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(

                    data,

                    f,

                    indent=4,

                    ensure_ascii=False

                )


        except Exception as e:

            self._log(

                "[MemoryManager] Save error:",

                e

            )


    # ---------------------------------------------------------

    def hash_text(
        self,
        text
    ):

        return hashlib.sha256(

            text.encode(
                "utf-8"
            )

        ).hexdigest()


    # ---------------------------------------------------------

    def get_skill(
        self,
        path
    ):

        key = str(path)

        return self.skill_cache.get(
            key
        )


    # ---------------------------------------------------------

    def save_skill(
        self,
        path,
        content
    ):

        key = str(path)


        self.skill_cache[key] = {

            "hash": self.hash_text(
                content
            ),

            "content": content

        }


        self._save(

            self.skill_cache_file,

            self.skill_cache

        )


    # ---------------------------------------------------------

    def is_changed(
        self,
        path,
        content
    ):

        cached = self.get_skill(
            path
        )


        if not cached:

            return True


        return cached.get(
            "hash"
        ) != self.hash_text(
            content
        )


    # ---------------------------------------------------------

    def get_prompt(
        self,
        prompt
    ):

        key = self.hash_text(
            prompt
        )


        return self.prompt_cache.get(
            key
        )


    # ---------------------------------------------------------

    def save_prompt(
        self,
        prompt,
        result
    ):

        key = self.hash_text(
            prompt
        )


        self.prompt_cache[key] = {

            "prompt": prompt,

            "result": result

        }


        self._save(

            self.prompt_cache_file,

            self.prompt_cache

        )


    # ---------------------------------------------------------

    def diagnostics(self):

        return {

            "skills_cached": len(
                self.skill_cache
            ),

            "prompts_cached": len(
                self.prompt_cache
            ),

            "location": str(
                self.base_path
            )

        }