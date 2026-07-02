"""
Offline demo — runs all 6 sample emails through pre-saved agent results.
No API key required.

Usage:
    python demo.py
"""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).parent
EMAILS_PATH = BASE / "sample_emails.json"
FIXTURES_DIR = BASE / "fixtures"

_ACTION_ICONS = {
    "draft_reply":  "✉  DRAFT REPLY",
    "escalate":     "⚠  ESCALATE",
    "create_task":  "✔  CREATE TASK",
    "request_info": "?  REQUEST INFO",
}


def _snippet(text: str, max_len: int = 80) -> str:
    text = text.replace("\n", " ").strip()
    return text if len(text) <= max_len else text[:max_len - 1] + "…"


def run_demo() -> None:
    emails = json.loads(EMAILS_PATH.read_text(encoding="utf-8"))

    print("Agentic Inbox Router — offline demo")
    print("(Using pre-saved results, no API key needed)")

    for email in emails:
        fixture_path = FIXTURES_DIR / f"{email['id']}.json"
        result = json.loads(fixture_path.read_text(encoding="utf-8"))

        action_label = _ACTION_ICONS.get(result["action"], result["action"].upper())

        print(f"\n{'─' * 62}")
        print(f"  {action_label}")
        print(f"  {'─' * 58}")
        print(f"  From:    {email['from']}")
        print(f"  Subject: {email['subject']}")
        print(f"  Email:   \"{_snippet(email['body'])}\"")
        print(f"\n  Why:     {result['reason']}")
        print(f"\n  Output:")
        for line in result["output"].splitlines():
            print(f"    {line}")

    print(f"\n{'─' * 62}")
    print(f"  6 emails processed  |  demo complete")
    print(f"  Run 'python agent.py' to use Claude live (requires API key)")
    print(f"{'─' * 62}")


if __name__ == "__main__":
    run_demo()
