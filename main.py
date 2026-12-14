# main.py — Stage 3: wires the four pipeline stages together.
# The only file that knows about all of them.
import argparse
import sys
from pathlib import Path

import anyio

from auditor.analyze import analyze
from auditor.collect import GitNotFoundError, collect_diff, default_base

CONVENTIONS_PATH = Path(__file__).parent / "CONVENTIONS.md"


def parse_args() -> argparse.Namespace:
    """Parse CLI args, exposing collect_diff's comparison base as --base."""
    parser = argparse.ArgumentParser(description="Audit a git diff against CONVENTIONS.md.")
    parser.add_argument(
        "--base",
        default=None,
        help="comparison base for the diff (default: main, or origin/main if there is no local main). "
        "Pass HEAD for uncommitted changes.",
    )
    return parser.parse_args()


def format_finding(finding: dict) -> str:
    """Return a one-line human-readable rendering of a validated finding."""
    location = finding["file"]
    start, end = finding["start_line"], finding["end_line"]
    if start is not None:
        location += f":{start}" if start == end else f":{start}-{end}"
    return f"[{finding['severity']}] {location}: {finding['description']}"


async def run(base: str) -> int:
    """Run the full pipeline once; return the process exit code."""
    conventions = CONVENTIONS_PATH.read_text()

    try:
        diff = collect_diff(base)
    except GitNotFoundError as e:
        print(f"Error collecting diff: {e}", file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(f"Error collecting diff: {e}", file=sys.stderr)
        print(f"If '{base}' doesn't exist, try: python main.py --base HEAD", file=sys.stderr)
        return 2

    if not diff.strip():
        print("(no changes against the comparison base)")
        return 0

    try:
        findings = await analyze(conventions, diff)
    except RuntimeError as e:
        print(f"Error analyzing diff: {e}", file=sys.stderr)
        return 2

    if not findings:
        print("No findings — the diff is clean.")
        return 0

    for finding in findings:
        print(format_finding(finding))
    return 1


def main() -> None:
    """CLI entry point: parse args, run the pipeline, exit with its result code."""
    args = parse_args()
    base = args.base if args.base is not None else default_base()
    exit_code = anyio.run(run, base)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
