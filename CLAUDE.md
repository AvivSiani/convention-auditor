# convention-auditor

Audits a git diff against `CONVENTIONS.md` using Claude through the Claude
Agent SDK, on the subscription rather than an API key. Design: `ARCHITECTURE.md`.
Current state and how to run each stage: `HANDOFF.md`.

## Code rules (same as `CONVENTIONS.md`; keep the two in sync)

- Give every function a one-line docstring stating its contract, not its internals.
- Write all code, comments, docstrings, printed strings and commit messages in English.
- Never use a bare `except`; catch specific exceptions or check conditions explicitly.
- Read SDK message/content objects defensively with `getattr(obj, "field", None)`.
- Keep stages separate: a component that talks to git does not talk to Claude, and vice versa.
- Give each pipeline file an `if __name__ == "__main__":` block that exercises it standalone.

## Running

- Run Claude-facing scripts with `env -u ANTHROPIC_API_KEY ...`: if that key is
  set, the CLI uses it over the subscription and bills per token.
- Full pipeline: `env -u ANTHROPIC_API_KEY python main.py [--base REF]`.
  Exit codes: `0` clean, `1` findings, `2` error.
- Re-login: run `claude`, type `/login`. `claude logout` is not a subcommand.

## Keep these safeguards

- `analyze()` treats the diff as untrusted: keep `tools=[]`, `max_turns=1`,
  `setting_sources=[]` and the call timeout.
- Never print or log any part of a secret, including a prefix of a key.
- In the cloud, do not set `ANTHROPIC_API_KEY`; see `HANDOFF.md` for auth there.

## When changing behavior

Update `HANDOFF.md` (and `ARCHITECTURE.md` for design decisions) in the same commit.
