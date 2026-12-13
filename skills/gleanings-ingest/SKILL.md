---
name: gleanings-ingest
description: Research one new item (paper, article, X/Twitter post, repo, product) and save it into the user's personal knowledge base (KB). Use whenever the user shares a link, PDF, arXiv ID, repo, or product name and asks to read, look at, research, compare, or save it — e.g. "read this paper", "look into this", "what is this", "how good is this product", "save this", "看看这篇", "调研一下这个", "这个产品怎么样", "存一下", "记一下这个 repo". Also use when the user asks to save research already done in the current conversation. Not for the user's own ideas (use gleanings-idea) or for answering from the KB only (use gleanings-query).
---

# gleanings-ingest

Read one item properly, write it into the KB, and connect it to topics, ideas and our own projects.

## 0. Setup and working in few steps

Every tool round trip re-reads the whole context, so steps cost more than tokens read. Plan, then batch: independent calls go **in parallel in one turn**; each file is written once. The rules below are unchanged by batching — only the order of tool calls is.

**Paths — first turn.** `GLEANINGS_VAULT` / `GLEANINGS_PY` (absolute paths), when your context gives them (a background bundle, the environment), win; otherwise Read `~/.config/gleanings/config.json` with the Read tool (`vault`, `kb_py`). No config and no env → Gleanings is not set up yet: run gleanings-setup first, then continue. The script itself resolves the vault the same way, so run it as `python3 <kb_py> <command>` with the absolute path — no `VAR=value` prefix.

**Fewer tool calls** (each call may need the user's permission; a refused call is a wasted step — do not retry variants of it):
- Prefer Read / WebFetch / WebSearch over shell commands. Several independent calls → in parallel in one turn. Edit files with Edit / Write (never `sed -i`); `Edit` / `Write` need a prior Read of that file in this run.
- Shell commands: one plain command per call, absolute paths; no `cd …;`, `export`, `VAR=value cmd`, `env` / `printenv` probing. The script calls (`lookup`, `ideas`, `lint`, `done`) are the only shell commands every run needs.
- GitHub: metadata via WebFetch of `https://api.github.com/repos/<owner>/<name>` (or the repo page); README and file tree via WebFetch of `https://raw.githubusercontent.com/<owner>/<name>/HEAD/README.md` and `https://api.github.com/repos/<owner>/<name>/git/trees/HEAD?recursive=1`; core files via their raw URLs (parallel). Do not rely on `gh`. Clone (`git clone --depth 1 <url> <absolute temp dir>`, never inside the vault) only when deep code reading needs it; it may ask the user's permission.

**Rule files — all in the first turn**, parallel Reads (absolute paths from this skill's folder): `references/vault-rules.md`, `references/topic.md`, `references/idea.md`, `references/checklist.md`, and the type file(s) for the item (`paper.md` / `article.md` / `product.md` / `repo.md`; when the type is not yet clear — an X post, a bare name — include each candidate type file).

**Step plan** (≈ 7–10 turns for a new page; turns 2–4 may each need one more round for long sources):

| Turn | In parallel |
|---|---|
| 1 | Read the config (unless paths are given) · Read the rule files · start reading the item (fetch the link the user gave; if it cannot be read, §2: stop) |
| 2 | `lookup` for the item (each name / URL / ID it has: parallel calls) · `ideas` · list `explored/topics/` · continue reading the item in big pieces · repo / HF metadata (WebFetch of the API URL) |
| 3 | external research (§4: team, status, closest prior work) · `lookup` for each original / prior work found |
| 4 | Read every vault file you will change or compare against: topic pages, the 1–3 closest entry pages, idea / own-project pages you will link, `inbox.md` (and the existing page in update mode) |
| 5 | Plan the whole write in your head first (§5–§7 decisions, the checklist in `references/checklist.md` applied to the draft), then **one turn**: Write the item page complete, and in the same turn every Edit — topic row(s) + column + Dimensions row, idea / own-project lines, `inbox.md`. Changes close together in one file → one Edit over that block. |
| 6 | one Bash call: `python3 <script> lint && python3 <script> done "<one-line summary>"`. Lint problems in pages you touched → fix them (one turn of Edits), run again. |
| 7 | reply (§9) |

Do not write a draft and then patch it section by section; do not re-read a file you just wrote.

## 1. Lookup first

Run `gleanings.py lookup "<name or URL>"` for the item, for each original source you find in step 2, and for the closest prior work you plan to name (step 4) — so you link existing pages and do not re-propose known items. Several lookups → parallel calls in one turn.
- Hit → **update mode**: read the existing page, add or correct only what is new, keep the rest. Never create a second page for the same thing.
  - Do not reword existing sentences. New facts → new bullets / sentences in the right section; a wrong statement → correct it with the old text + reason in Changelog.
  - `summary` and `## Real contribution` change when the new content changes what the item is or why it matters (a product pivots, a paper's core result changes in a new version, a project stops, an idea's direction changes) or when they are wrong; a detail (price, a feature, a version, a deployment option) goes into the body and leaves them as they are; an unverified claim never goes into them.
  - One Changelog line listing what was added or corrected.
- No hit → new page.

## 2. Decide what the item is

- X post or second-hand article → read it first (text the user pasted counts as read), then trace to the original (paper, announcement, repo, official site). The post goes into `via`; the X post never gets its own page. An item you found by your own search goes into `via` as 'agent search: <where it was found>'.
- An article that is itself the substance (a long essay, an interview) → `article` page, and each original source it is based on that deserves its own page gets one.
- One post pointing to several things → handle each separately.
- Type by primary release form (vault-rules §Types): paper / article / product / repo.
- **The user's premise is off** (e.g. "Google's paper" but only the authors' affiliation is Google; wrong version; wrong product): proceed with the real item, and correct the premise in the first lines of your reply, with the source.
- The ID / link does not resolve, or points to something clearly different from what the user describes → stop and tell the user; do not guess.
- **The link the user gave cannot be read** (blocked, 402 / 403, a login or paywall, a timeout, a page that renders empty; x.com usually returns 402) and the item is known only through that link:
  - Other ways to read the same item are fine: its PDF / HTML version, raw files or a clone for a repo, the page a redirect lands on, a mirror of the same URL — at most two more attempts. A different item is never a substitute.
  - Still unread → stop and reply: it could not be read and why; ask the user to paste the text. Stop means no search at all — not for the post, its ID, its author or the topic it seems to be about — and no account of what it might say or which other item it might be; the vault is not touched.
  - Part of it read (an abstract, the opening of an article, a README) is not this case: go on and say what was read (§3, `Read: abstract only`).
  - The user names the original themselves (title, ID, product) → research that; the unreadable post goes into `via`, and the reply says the post itself could not be read.
  - The user pastes the text → that is reading it: keep the URL in `via` and cite facts from the text as `(text pasted by the user, MM-DD)` (fixed words, vault-rules §Language).

## 2a. Research already done in this conversation

When earlier turns of this conversation (or earlier conversation the user pasted in) already researched this item — the agent read the original and gave facts with links — build on it instead of redoing it. Quality rules stay the same; only the reading that was already done is skipped.

1. **Take the facts with their provenance — only if the source was really fetched.** A fact may be reused without re-checking only when the conversation shows that source was actually fetched: a tool result for that URL / file is in this conversation. Then write it with that link (`([source](url))`, the URL the conversation used) or location (`(§2.1)`, `(Table 2)`, `(README)`); `(checked earlier in this conversation, MM-DD)` (fixed words, vault-rules §Language) only when that fetched source has no URL or location. Do not re-fetch such a source just to re-read what the conversation already took from it.
   A citation alone is not proof: a link or `(§x)` attached to an agent statement with no fetch of it in the conversation (e.g. earlier turns the user pasted as text, or a URL the agent never opened) → treat the statement as unsourced (point 3) and check it against that source. Batch it: fetch each cited source once and check every claim citing it in that one read.
2. **The user's corrections win.** Where the user corrected the agent, the page carries the corrected version, never the earlier agent statement. Check the correction against the source when it is checkable (vault-rules §Incremental updates: confirmed → write it with that source plus `(user, MM-DD)`; not checkable → "per user, unverified"). Opinions and judgments the user stated → as in §Incremental updates (Notes, **(user, MM-DD)**). Aspects the user asked about → topic columns as in §6 (`Added from` = this conversation).
3. **Agent statements without a source are not facts.** Something the agent said in the conversation without a fetched source (point 1) — an impression ("it's probably the fastest", "most frameworks do it this way"), or a citation the conversation never opened → verify it now and cite what you checked, or leave it out (at most an *Inference* line, if it matters). Never copy it as a fact.
4. **Fill what the conversation did not cover** by reading the source, as in §3 — targeted at the missing parts: every template section and every required question for the type (paper type questions, project reading order, product status facts). A section the conversation did not touch is not "n/a"; it gets read now.
5. **Always check the key facts in this run**, each with today's date and its source: identity and canonical link (→ `ids`); current status (repo last commit / archived, latest paper version, product live or shut down); what is open and the license; anything the user doubted that the conversation left unsettled. A check that disagrees with the conversation → write the current fact with its source and say so in the reply.
6. **Say what was read when.** The `Read` / `Code read` row (or the product page's sources) states what the earlier conversation read and what this run read or checked. In the reply, one line: which facts came from the earlier conversation, which were checked or read now.

Then continue with §3–§9 as usual (lookup, topics, comparison, For us, write, reply). The step plan in §0 shrinks: turn 1 fetches only the cited sources that still need checking (point 1), not the whole item again; turn 2 does the key-fact checks and the reading of uncovered parts.

## 3. Read the item itself — per its type file

| Type | Reference | Minimum reading |
|---|---|---|
| paper | `references/paper.md` | Full text incl. appendix and figures. Classify paper type, answer its required questions. |
| article | `references/article.md` | Full article, then every original source it cites for its main claims. |
| product | `references/product.md` | Official site, docs, pricing, privacy/terms, launch posts. |
| repo | `references/repo.md` | README → tree → core modules → config & model calls → releases. |

Never write a summary from the abstract, a tweet or a search snippet alone. If you cannot get the full text, say so on the page (`Read: abstract only`) and in your reply. (§2a: what the conversation already read counts as read.)

Read in big pieces: the full text in as few fetches as the tool allows (one request asking for all sections incl. appendix and tables, then only the gaps); for a repo, get the tree once and fetch the core modules' raw files in one parallel turn (clone only for deep code reading, §0).

## 4. External research

Always check, with sources:
- **What is actually open**: open the repo / Hugging Face page. Code, weights, data — which, under what license, last commit date.
- **Team**: who, affiliations, prior related work.
- **Status** (products): launch date, funding, users, revenue, still running or shut down.
- **Closest prior work** the item does or does not cite.
- **Author disambiguation**: confirm a person's prior work by co-author, affiliation or topic overlap; drop namesakes.

Use the source priority in `references/product.md`. Facts without a source are not written; write `undisclosed` / `unknown`. These checks are independent of each other → one parallel turn.

## 5. Place it in topics

1. Read the Definition / Includes / Excludes of every page in `explored/topics/`.
2. It fits one or more → add a row to each fitting table (step 6).
3. Fits none → create a new topic directly, following `references/topic.md` §New topics (name the direction, not the item; start with this item's row plus rows for the peers you looked into in step 4). A topic needs at least 2 rows doing the same job; if there are no peers, or no direction broader than the item can be named, leave `topics: []`.

## 6. Compare

In each topic page you placed it in:
- Add a row to the right table (Products & repos, or Papers & articles). Cells are short phrases (≤ ~15 words); use `—`, `n/a`, `undisclosed` as defined.
- Peers you actually looked into (facts found) in step 4 that do not get their own page → rows without a page (`references/topic.md` §Table rules). Things only named → not rows.
- Add a column when the item brings an aspect the table lacks, or the user asked about an aspect in this conversation. Record the column in the Dimensions table with `Added from` = what prompted it and the date.
- Fill the new column for existing rows only from their pages; otherwise `—`.
- Write the comparison to the 1–3 closest entries in the item page's `## Topic & similar entries`: what is the same, what differs, concretely.
- Uncategorized and nothing comparable in the KB → `## Topic & similar entries` says it is uncategorized and the KB has nothing similar yet (fixed words, vault-rules §Language), then names the closest outside work you proposed for ingest (as `[[links]]` that are in inbox), each with one line on how it differs.

## 7. For us

1. Run `gleanings.py ideas` to get every idea and own-project with its open questions.
2. For each one the item genuinely helps: write on the item page under `## For us` **which open question or problem it helps and how**, and add one line to that idea/own-project page's `## Related entries`. "Related" alone is not allowed.
3. A pain point nobody solves, or a new idea the item suggests → one `**Possible opportunity**` line in `## For us`, marked *Inference*, and one line in the reply. No idea page and no inbox item: it becomes an idea only when the user takes it up.
4. Nothing fits → write that there is no direct link yet ("none yet", fixed words); do not force links.
5. The item is used, tried or considered in one of our own projects → a row in that project's `## Used & considered` (role, status, source) plus the For us line.
6. The user's question is about one of our own projects that has no page (e.g. "how would this help us build X") → answer it under For us anyway, and add an inbox item `new-own-project` with name, path if known, and one-line goal.

## 8. Write, check, commit

All writes happen in one turn (§0 turn 5), after the content is settled:
1. Write/update the item page from the template in its reference file. Fill frontmatter fully; `verified` = today; `origin: ingest`.
2. Update topic pages, idea/own-project pages, `inbox.md` as above — in the same turn as 1.
3. Run the quality checklist in `references/checklist.md` on the planned content before writing; fix failures in the plan, not by patching afterwards.
4. `gleanings.py lint` — fix anything it reports for the pages you touched. Links to pages that do not exist yet are allowed only if you also listed that page as an ingest proposal in `inbox.md`.
5. `gleanings.py done "<one-line summary of what changed>"` — rebuilds index.md, appends log.md, commits. Then `gleanings.py mark --current --from "<the first ~20 characters of the user message that asked for this, copied exactly>"`: it records that this conversation is in the vault from that message up to now, so the background sync does not sync the research again; anything the user said earlier and not yet synced stays for the sync. Run 4, 5 and the mark as one Bash call joined with `&&`.
6. If `done` prints `ORGANIZE DUE`, run the gleanings-organize skill now (`../gleanings-organize/SKILL.md`), after the reply content is settled, and include its changes in the reply.

## 9. Reply to the user

In the user's language:
1. If the user's premise was off, correct it first (one or two lines, with source) — this includes dated news presented as new ("just announced" when the announcement is months old: give the date and link). Say it in this reply even if an earlier turn already said it.
2. **Answer what the user actually asked**, question by question, with the key evidence. Keep the details on the page; the reply carries conclusions and the few numbers that support them.
3. Then a short "KB changes" block (≤ ~8 lines):
   - pages created / updated (as links); a new topic as "created topic X; tell me if you don't want it";
   - new columns added (topic, column);
   - For us — one line each;
   - inbox items this run added, listed;
   - research reused from this conversation (§2a): one line on what came from it and what was checked now.
4. Last, the inbox reminder (`references/vault-rules.md` §inbox.md format, **Reminder**).

## Follow-ups in the same conversation

Do not rewrite pages turn by turn. Later corrections and details are synced by gleanings-sync. If the user says "update the KB" / "更新一下", apply the follow-ups now using the rules in `references/vault-rules.md` §Incremental updates.
