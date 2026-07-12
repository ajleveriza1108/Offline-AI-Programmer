from __future__ import annotations

import argparse
import json
import os
import sys
import unittest
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Offline AI Programmer Phase 8 validation."
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run optional Node.js and frontend checks when prerequisites exist.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Use compact unittest output.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    test_root = Path(__file__).resolve().parent
    module_root = test_root.parent

    if args.full:
        os.environ["PHASE8_FULL"] = "1"
    else:
        os.environ.pop("PHASE8_FULL", None)

    manifest_path = test_root / "phase8_test_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    expected = manifest.get("expected", {})

    sys.path.insert(0, str(test_root))
    suite = unittest.defaultTestLoader.discover(
        start_dir=str(test_root),
        pattern="test_phase8_suite.py",
        top_level_dir=str(test_root),
    )
    runner = unittest.TextTestRunner(
        verbosity=1 if args.quiet else 2,
        stream=sys.stdout,
    )
    result = runner.run(suite)

    print("")
    print(f"Tests run           : {result.testsRun}")
    print(f"Failures            : {len(result.failures)}")
    print(f"Errors              : {len(result.errors)}")
    print(f"Skipped             : {len(result.skipped)}")
    print(f"Expected skills     : {expected.get('skills')}")
    print(f"Routing cases       : {expected.get('routing_cases')}")
    print(f"Preservation cases  : {expected.get('prompt_preservation_cases')}")
    print(f"Full mode           : {'yes' if args.full else 'no'}")

    if result.wasSuccessful():
        print("PHASE 8 VALIDATION PASSED")
        return 0

    print("PHASE 8 VALIDATION FAILED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
