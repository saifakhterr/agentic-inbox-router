# Agentic Inbox Router

An AI agent that reads incoming emails, searches a company knowledge base for
relevant context, and **decides the right action** — draft a reply, escalate to a
human, create a follow-up task, or ask the sender for more information.

Built with the Anthropic Claude API. Includes a full offline demo with no API key needed.

---

## The problem it solves

Every business inbox is a mix of things that need different responses: customer
questions you can answer immediately, complaints that need a manager, supplier
quotes that need a buyer, and vague messages that need a follow-up question.

Most of this gets handled manually, inconsistently, and slowly.

This agent reads each email, pulls the relevant context from a knowledge base, and
makes a routing decision — the same way a trained human would, but instantly:

```
   incoming email        Claude reads it          decision              output
  ┌──────────────┐     ┌──────────────────┐    ┌───────────┐    ┌──────────────────────┐
  │ any email    │────►│ search knowledge │───►│ 4 actions │───►│ draft reply          │
  │              │     │ base for context │    │           │    │ escalation note      │
  └──────────────┘     └──────────────────┘    └───────────┘    │ task description     │
                                                                 │ clarification request│
                                                                 └──────────────────────┘
```

---

## The 4 actions

| Action | When it's chosen |
|--------|-----------------|
| `draft_reply` | Customer question the knowledge base can answer — Claude writes the reply |
| `escalate` | Complaint, refund demand, angry customer, or spam — flagged for a human |
| `create_task` | Supplier quote, catering enquiry, meeting request — needs team follow-up |
| `request_info` | Email too vague to act on — Claude asks the sender for specifics |

---

## Try it in 30 seconds — no API key needed

```bash
pip install -r requirements.txt
python demo.py
```

`demo.py` runs all 6 sample emails through pre-saved results so it works offline
with no key. You'll see all 4 action types in action:

```
──────────────────────────────────────────────────────────────
  ✉  DRAFT REPLY
  From:    maria.hoffmann@gmail.com
  Subject: Opening hours this Sunday?
  Why:     Customer asking about opening hours, which are in the knowledge base.

──────────────────────────────────────────────────────────────
  ⚠  ESCALATE
  From:    thomas.klein@web.de
  Subject: Wrong order delivered — very unhappy
  Why:     Customer demanding a full refund — requires manager follow-up.

──────────────────────────────────────────────────────────────
  ✔  CREATE TASK
  From:    anna.weber@startup-berlin.de
  Subject: Partnership meeting — catering for our office events
  Why:     Catering enquiry for 30 people — needs a personalised proposal.

──────────────────────────────────────────────────────────────
  ?  REQUEST INFO
  From:    s.yilmaz@hotmail.com
  Subject: Question
  Why:     Email too vague — cannot determine what the sender needs.
```

---

## Run it for real (Claude reads and routes live emails)

1. Get a key from the [Anthropic Console](https://console.anthropic.com) → API Keys
2. `cp .env.example .env` and paste your key
3. Run the agent:

```bash
python agent.py                  # routes all 6 sample emails
python agent.py email_003        # routes one email by id
```

To route your own emails, add them to `sample_emails.json` following the same
format and run `python agent.py`.

---

## How it's built

| File | What it does |
|------|--------------|
| `agent.py` | Searches the knowledge base, calls Claude, parses the JSON decision |
| `demo.py` | Runs all 6 emails using pre-saved fixture results — no API key needed |
| `knowledge_base.json` | Company info: opening hours, refund policy, delivery areas, menu |
| `sample_emails.json` | 6 test emails covering every routing case |
| `fixtures/` | Pre-saved Claude responses used by the demo |

**Stack:** Python · Anthropic Claude API (`claude-haiku-4-5`) · python-dotenv

---

## Knowledge base search

Before calling Claude, the agent scans the email for keywords and pulls only the
relevant sections of the knowledge base into the prompt. An opening hours question
gets `opening_hours` and `company` — not the full menu. This keeps prompts tight
and costs low.

If no keywords match, the full knowledge base is included so Claude always has
enough context to make a decision.

---

## Adapting it for a real company

- **`knowledge_base.json`** — replace with the company's actual FAQs, policies, and contact info
- **`agent.py` system prompt** — adjust the action definitions to match the company's workflow
- **`sample_emails.json`** — swap in real email samples to tune and test routing accuracy
- **`_SECTION_KEYWORDS`** — extend the keyword map if the knowledge base grows new sections

---

## What it costs

Uses **Haiku 4.5**, Anthropic's cheapest current model. Each email is roughly
500 input + 300 output tokens — at $1 / $5 per million tokens that's under
**$0.002 per email**. Routing 1,000 emails costs about $2.

The offline `demo.py` costs nothing at all.
