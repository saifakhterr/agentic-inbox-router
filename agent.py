"""
Agentic Inbox Router — agent brain.

Reads each email, pulls relevant knowledge base sections, asks Claude to
decide an action, and returns structured JSON.

Usage:
    python agent.py                  # route all sample emails
    python agent.py email_003        # route one email by id
"""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import anthropic
from dotenv import load_dotenv

load_dotenv()

BASE = Path(__file__).parent
KB_PATH = BASE / "knowledge_base.json"
EMAILS_PATH = BASE / "sample_emails.json"
MODEL = "claude-haiku-4-5"

# Keywords that signal which KB section is relevant to an email
_SECTION_KEYWORDS: dict[str, set[str]] = {
    "opening_hours": {
        "open", "hour", "hours", "time", "close", "closed", "when",
        "sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday",
        "weekend", "today", "tonight", "evening", "dinner", "lunch",
    },
    "refund_policy": {
        "refund", "refunds", "wrong", "incorrect", "complaint", "money",
        "back", "return", "late", "cold", "unhappy", "angry", "missing",
        "never", "again", "unacceptable",
    },
    "delivery": {
        "deliver", "delivery", "area", "zone", "minimum", "fee",
        "lieferando", "uber", "eats", "ship", "send",
    },
    "menu": {
        "menu", "food", "dish", "price", "eat", "kebab", "vegetarian",
        "baklava", "starter", "dessert", "drink", "order", "item",
    },
    "catering": {
        "cater", "catering", "event", "group", "party", "corporate",
        "meeting", "office", "guests", "team", "lunch", "monthly",
    },
    "company": {
        "address", "location", "phone", "contact", "find", "where",
        "website", "email",
    },
}

_SYSTEM_PROMPT = """\
You are an inbox routing agent for Bosporus Grill, a Turkish restaurant in Berlin-Neukölln.

You receive an incoming email and relevant excerpts from the restaurant's knowledge base.

Choose exactly one of these four actions:

  draft_reply   — The email is from a customer and the knowledge base has enough
                  information to answer it. Write a friendly, professional reply
                  in the same language as the email.

  escalate      — The email needs urgent human attention: complaints, refund demands,
                  angry customers, legal issues, or spam.

  create_task   — The email requires a team follow-up but no immediate reply:
                  supplier quotes, catering enquiries, partnership or meeting requests.

  request_info  — The email is too vague to act on. Write a short, polite reply
                  asking the sender for the specific details you need.

Return ONLY valid JSON — no explanation, no markdown fences:
{
  "action": "<draft_reply | escalate | create_task | request_info>",
  "reason": "<one sentence explaining why you chose this action>",
  "output": "<the draft reply, escalation note, task description, or clarification request>"
}"""


def _search_kb(text: str, kb: dict) -> dict:
    """Return only the KB sections relevant to the email text."""
    words = set(re.findall(r"[a-z]+", text.lower()))
    matched = set()
    for section, keywords in _SECTION_KEYWORDS.items():
        if words & keywords:
            matched.add(section)
    # If nothing matched, return the whole KB so Claude always has context
    if not matched:
        return kb
    return {k: v for k, v in kb.items() if k in matched}


def route_email(email: dict, kb: dict) -> dict:
    """Route a single email and return the Claude decision as a dict."""
    relevant_kb = _search_kb(email["subject"] + " " + email["body"], kb)

    user_message = (
        f"EMAIL\n"
        f"From: {email['from']}\n"
        f"Subject: {email['subject']}\n\n"
        f"{email['body']}\n\n"
        f"---\n"
        f"KNOWLEDGE BASE\n"
        f"{json.dumps(relevant_kb, indent=2, ensure_ascii=False)}"
    )

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()
    raw = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`")
    return json.loads(raw)


def _print_result(email: dict, result: dict) -> None:
    action = result["action"].upper()
    icons = {
        "DRAFT_REPLY":   "✉",
        "ESCALATE":      "⚠",
        "CREATE_TASK":   "✔",
        "REQUEST_INFO":  "?",
    }
    icon = icons.get(action, "•")
    print(f"\n{'─' * 60}")
    print(f"  {email['id']}  |  {icon} {action}")
    print(f"  From:    {email['from']}")
    print(f"  Subject: {email['subject']}")
    print(f"\n  Reason:  {result['reason']}")
    print(f"\n  Output:\n")
    for line in result["output"].splitlines():
        print(f"    {line}")


def main() -> None:
    kb = json.loads(KB_PATH.read_text(encoding="utf-8"))
    emails = json.loads(EMAILS_PATH.read_text(encoding="utf-8"))

    # Optional: filter to a single email id passed as CLI arg
    if len(sys.argv) > 1:
        target = sys.argv[1]
        emails = [e for e in emails if e["id"] == target]
        if not emails:
            print(f"No email found with id '{target}'")
            sys.exit(1)

    print(f"Routing {len(emails)} email(s) with Claude ({MODEL})...\n")

    for email in emails:
        result = route_email(email, kb)
        _print_result(email, result)

    print(f"\n{'─' * 60}")
    print("Done.")


if __name__ == "__main__":
    main()
