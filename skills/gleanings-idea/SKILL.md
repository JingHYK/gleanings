---
name: gleanings-idea
description: Record, flesh out, or reverse-look-up one of the user's own ideas in their personal knowledge base (KB). Use when the user says "I have an idea", "note this idea", "save this idea", "let's talk about the X idea", "what in the KB helps idea X", "我有个想法", "记个 idea", "记一下这个想法", "把这个 idea 存一下", "我们来聊聊 X 这个 idea", "看看哪些东西能帮到 X", or confirms a candidate idea from inbox.md. Not for researching an external paper / product / repo (use gleanings-ingest).
---

# gleanings-idea

An idea page holds the user's own idea: the pain point, what has been decided, competitors, open questions, and which KB entries help it. Three actions: **record**, **flesh out**, **reverse lookup**.

## 0. Setup

- Vault / script: env `GLEANINGS_VAULT` / `GLEANINGS_PY` (absolute paths), else `~/.config/gleanings/config.json` (no config → gleanings-setup first). Run `python3 <kb_py> <command>`.
- Read first: `../gleanings-ingest/references/vault-rules.md`, then `../gleanings-ingest/references/idea.md` (template, link format). For competitor facts also `../gleanings-ingest/references/product.md` §source priority.

## 1. Which action

| User says | Action |
|---|---|
| "note this idea" / "I have an idea …" / "记个 idea" / confirms a candidate idea in inbox | **Record** (step 2), then reverse lookup (step 4) |
| discusses an existing idea, "add what we just discussed" | **Flesh out** (step 3) |
| "what helps X" / "what's related to X" / "看看哪些东西能帮到 X" | **Reverse lookup** (step 4) |

Always `gleanings.py lookup "<idea name>"` (and its other names) first. A hit → flesh out that page; never a second page for the same idea. Two ideas are the same when they target the same pain point for the same people, even if named differently; the user re-aiming an existing idea ("this idea is now more like …") is the same idea with a new direction (IDEA-REF §One-liner and Pain point), not a second page. Unsure → ask the user in one line.

## 2. Record

Source material = the user's messages in this conversation (and, if the idea was discussed earlier in the same conversation, that discussion). If an early part survives only in a conversation summary, you may use it; mark those bullets `(user, from the conversation summary)` (Chinese content: `(user, 据对话摘要)`).

1. File `mine/ideas/<english-short-name>.md`, `origin: idea`. `title` = the name the user uses (in any language); other names the user uses go into `aliases`, so `gleanings.py lookup` finds it.
2. **One-liner and Pain point** by IDEA-REF §One-liner and Pain point: the one-liner says clearly what the idea is (the user's sentence when it already does, else your own, with the messages it rests on); the Pain point only as the user stated it, quoted, or "not mentioned yet". Quotes keep the original wording, including "you"; the "never you" rule applies to your own sentences only.
3. **Details**: what the user has decided, one bullet each, grouped by small bold labels if many (e.g. **Form**, **Flow**, **Cold start**). Mark each bullet's basis with the date of the message (`MM-DD`):
   - decided by the user → `(user, 11-22)`;
   - suggested by the agent and the user agreed → `(user agreed, 11-22)` (Chinese content: `(user 同意, 11-22)`; fixed words, vault-rules §Language);
     agreed (only when a later user message clearly confirms it — saying so, or telling the agent to go ahead and do it; a question about it, "ok" / "continue", or moving on is not agreement; the agent restating what the user said → cite the user's own message);
   - agreed in principle but details left open ("makes sense, but the details need more thought") → the agreed part in Details `(user agreed, MM-DD)`, the open details as an Open question;
   - suggested by the agent, not confirmed — including the agent's fix to a problem the user raised → not in Details; put it under Open questions as an option;
   - the user changed their mind → the last stated position wins.
4. **Competitors**: only things the user or the research in this conversation actually looked at.
   - Rows: direct competitors (same pain point, same people) and any the user discussed by name. Others the research covered → one line under the table: "also looked at: A, B, C (researched in this conversation, <date>)".
   - Cells: one or two facts each, short. Each fact keeps its source link; if the source is a research report produced in this conversation, you may open that local file to recover the links, else write `(researched in this conversation, <date>)`. Numbers a company states about itself → write "self-reported". (Chinese content: "也看过", "对话中调研", "自称".) A fact with no traceable source → drop it or write `unverified`.
   - Do not research new competitors unless the user asks.
   - A competitor the user said they will try, or wants compared in depth → `ingest-proposal` in inbox.
5. **Open questions**: what the user asked and has not settled, and options still on the table — each as a question.
6. **status** (set from evidence, the user can override):
   - `raw` — only stated, not discussed;
   - `discussed` — discussed with the agent (decisions or open questions exist);
   - `researched` — competitors or related work actually researched;
   - `building` — a derived project exists (repo, prototype, landing page). Planning documents alone are not `building`.
   - Several apply → the highest one.
7. **topics**: the existing topics whose direction the idea belongs to (vault-rules §Frontmatter, `topics` of an idea or own-project). gleanings-idea does not create topics; many ideas (life pain points) have none. If competitors are later ingested as pages, gleanings-ingest creates their topic then, and the background classification review adds the idea to it.
8. `## Derived projects`: own-projects / repos / prototypes started from it, else "none yet". Planning documents (product plan, research report) may be listed here as "doc: <path>".
9. Changelog: `created (gleanings-idea, from <conversation / date>)`, in the content language.

## 3. Flesh out

Small classified edits, as in `vault-rules.md` §Incremental updates:
- new decision → Details bullet with its mark; a settled open question → move it into Details, note in Changelog;
- new open question → Open questions;
- new competitor → Competitors row with source;
- status change → frontmatter + Changelog line with the reason;
- the idea's direction changed → rewrite the one-liner to it (old one into Changelog); a pain point stated for the first time → fill it; what the user said is never reworded — a changed position is added with its date.
Never rewrite the page wholesale.

## 4. Reverse lookup

Find KB entries that help this idea:
1. Read index.md (summaries), the topic pages in the idea's `topics`, and the idea page's Pain point / Open questions.
2. `gleanings.py backlinks <idea>` — entries that already link to it.
3. For each candidate entry, read its page. Keep it only if you can name **which open question or problem it helps and how** (format in `idea.md` §Writing links).
4. Write both sides: the idea's `## Related entries` and the entry's `## For us`. `gleanings.py lint` flags one-sided links.
5. Nothing helps → Related entries: "none yet (checked <date>)". Do not force links.
6. A clearly relevant thing outside the KB (seen in this conversation) → `ingest-proposal` in inbox (one line per thing, shared with step 2.4's proposals).

## 5. Candidate ideas

An idea the user raised or took up in the conversation is recorded (step 2) without being asked; the user never has to say "note this idea". An idea only the agent floated, which the user did not take up → no page. An older `candidate-idea` item in `inbox.md` that the user confirms → run Record with it as the source, and move the item to Done.

## 6. Check and commit

1. Checklist: one-liner says clearly what the idea is (IDEA-REF §One-liner and Pain point); Pain point only what the user said, or "not mentioned yet"; every Details bullet has `(user, MM-DD)` / `(user agreed, MM-DD)`; no agent-only suggestion presented as decided; competitor facts sourced; Related entries name a specific question; template headings all present (`n/a: <reason>` or "none yet" when empty); fixed words in the content language.
2. `gleanings.py lint` — fix what it reports.
3. `gleanings.py done "<summary>" && gleanings.py mark --current --from "<the first ~20 characters of the user message that asked to record / discuss the idea, copied exactly>"` (it records this conversation as in the vault from that message up to now — your questions and the user's answers included — so the background sync does not sync it again; earlier unsynced messages stay for the sync). If `done` prints `ORGANIZE DUE`, run `../gleanings-organize/SKILL.md`.

## 7. Reply

In the user's language, short:
- page created / updated (link), status;
- what was recorded as decided vs. left open (counts, plus the 2–3 most important open questions);
- Related entries found (one line each), or that nothing in the KB helps it yet;
- inbox items added;
- last, the inbox reminder (vault-rules §inbox.md format, **Reminder**).
