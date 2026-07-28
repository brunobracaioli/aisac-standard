"""`aisac-validate` command-line entry point.

Usage:
    aisac-validate            # validate every loops/*/loop.md under the CWD
    aisac-validate FILE...    # validate specific definition files

Exit codes: 0 = all valid; 1 = at least one error (printed as "file: error").
"""
from __future__ import annotations

import sys
from pathlib import Path

from .validator import LOOPS_DIR, REPO_ROOT, validate_loop


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if argv:
        targets = [Path(arg).resolve() for arg in argv]
        missing = [t for t in targets if not t.is_file()]
        if missing:
            for t in missing:
                print(f"{t}: file not found", file=sys.stderr)
            return 1
    else:
        if not LOOPS_DIR.is_dir():
            print(f"{LOOPS_DIR}: loops/ directory not found", file=sys.stderr)
            return 1
        targets = sorted(LOOPS_DIR.glob("*/loop.md"))
        if not targets:
            print(f"{LOOPS_DIR}: no loops/*/loop.md definitions found", file=sys.stderr)
            return 1

    failures = 0
    for target in targets:
        structural = target.parent.name.startswith("_")
        errors = validate_loop(target, structural=structural)
        rel = target.relative_to(REPO_ROOT) if target.is_relative_to(REPO_ROOT) else target
        mode = "structural" if structural else "strict"
        if errors:
            failures += 1
            for error in errors:
                print(f"{rel}: {error}", file=sys.stderr)
        else:
            print(f"{rel}: OK ({mode})")

    if failures:
        print(f"\n{failures} of {len(targets)} definition(s) invalid", file=sys.stderr)
        return 1
    print(f"\nall {len(targets)} definition(s) valid")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
