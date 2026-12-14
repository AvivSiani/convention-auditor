# check_auth.py - verifies that the SDK and the authentication are working.
import os
import anyio
from claude_agent_sdk import query


def report_env() -> None:
    """Print which authentication method is expected to win before the run."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY is set; it will take precedence over OAuth!")
        print("    Run with: env -u ANTHROPIC_API_KEY python auditor/check_auth.py")
    else:
        print("✓ ANTHROPIC_API_KEY is not set; authentication will use OAuth.")


async def main() -> None:
    """Report the expected auth method, then send one test prompt to Claude."""
    report_env()
    print("\nSending a question to Claude…\n")

    async for message in query(prompt="Reply with exactly: subscription auth works"):
        for block in getattr(message, "content", []):
            text = getattr(block, "text", None)
            if text:
                print("Claude:", text)


if __name__ == "__main__":
    anyio.run(main)
