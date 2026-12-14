# collect.py — Stage 1: the collection component. Runs git diff and returns the change.
# No connection to Claude here — just git.
import subprocess


class GitNotFoundError(RuntimeError):
    """Raised when the git executable cannot be found on PATH."""


def collect_diff(base: str = "main") -> str:
    """
    Return the git diff of the current state against a comparison base.

    base: what to compare against. Defaults to 'main' (pre-PR review).
          Pass 'HEAD' for changes not yet committed.
    """
    try:
        result = subprocess.run(
            ["git", "diff", base],
            capture_output=True,   # capture stdout/stderr instead of printing
            text=True,             # return strings, not bytes
        )
    except FileNotFoundError as e:
        raise GitNotFoundError("git is not installed or not on PATH") from e

    # git returns a non-zero exit code when something goes wrong (e.g. base missing)
    if result.returncode != 0:
        raise RuntimeError(
            f"git diff failed (code {result.returncode}):\n{result.stderr.strip()}"
        )

    return result.stdout


def ref_exists(ref: str) -> bool:
    """Return True if ref resolves to a commit in the current git repository."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return False  # no git: collect_diff will report the clear error
    return result.returncode == 0


def default_base() -> str:
    """Return 'main' if it exists locally, else 'origin/main' (cloud clones often lack a local main)."""
    return "main" if ref_exists("main") else "origin/main"


if __name__ == "__main__":
    # Direct run for testing — prints the diff against main
    diff = collect_diff()
    if diff.strip():
        print(diff)
    else:
        print("(no changes against the comparison base)")
