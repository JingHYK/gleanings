---
name: gleanings-init
description: Build the user's personal knowledge base (KB) for the first time from their past local agent conversations (Claude Code, Codex) — find what they researched (papers, articles, products, repos), their ideas and their own projects, propose topics, then write the pages. Use when the user says "build my KB from my history", "set up my knowledge base", "kb init", "初始化知识库", "从以前的对话建库", or when gleanings-setup hands over; also to review the build proposal and follow the build: "show the build proposal", "看看建库提议", "how is the build going", "建库进度怎么样", "stop the build". Runs once; the user may ask to re-run it.
---

# gleanings-init

Turn past conversations into the initial KB. The user confirms twice: the scope (§1) and the proposal (§4b), each in
a conversation. Everything else runs in the background (`gleanings.py init-job`, inside the background sync job), so
nobody waits with a conversation open: pass 1 (§2), pass 2 (§3), the proposal (§4 steps 0–6b), the pages (§5) and the
wrap-up. §2–§5 are the rules those background steps follow; in a conversation you do §1, §4b and §6.

## 0. Setup

- `GLEANINGS_VAULT` / `GLEANINGS_PY` (absolute paths) or `~/.config/gleanings/config.json`; no config → gleanings-setup first. No vault yet → `gleanings.py init <path>` (ask the user for the path once; default `~/Gleanings`). Run the script as `python3 <kb_py> <command>` with absolute paths — no `VAR=value` prefix (such a command may need the user's permission and be refused). When the user names a vault other than the configured one, use `python3 <kb_py> --vault <that path> <command>` for every call.
- Read: `../gleanings-ingest/references/vault-rules.md`, `../gleanings-ingest/references/topic.md`, `../gleanings-ingest/references/idea.md`.
- Working folder: `<vault>/.gleanings/init/` (git-ignored; add `.gleanings/init/` to `.gitignore` if missing). Raw extracted text goes to a temp dir outside the vault and is deleted at the end.
- Progress file `<vault>/.gleanings/init/plan.md`: every phase writes its results there, so a stopped run can resume. On start, if it exists, continue from the first unchecked step.
- Conversations stay on this machine. Never send their content anywhere except the model doing this work.
- **Models** (`gleanings.py models` shows them; config can override): pass 1 `init_pass1` (default Claude Sonnet 5.5),
  pass 2 `init_pass2`, the proposal `init_merge` and the pages `init_build` (default Claude Opus 5.5); the claims
  checks `init_extract` / `init_verify` (Sonnet 5.5 / Haiku 5.5). On the Codex login the same steps run on Codex
  (gpt-6.2-sol / gpt-6.2-astra / gpt-6-luna for the same tiers). The background passes each one explicitly.
- The background pauses at the plan's quota line and continues after the reset; with the user's API key it pauses at
  the first-build spending cap until the user raises it (gleanings-setup). `init-job status` says which.
- Where the rules below say "pass 1 / pass 2 runs in subagents" or "batches": the background does that with its own
  calls; you do not start subagents for the build.

## 1. Scope (confirm with the user)

1. `gleanings.py sessions --since 6m` → per-source session counts, date range, size. Duplicates (forks, resumed copies) and automated runs in temp folders are already removed.
2. Tell the user, briefly: counts per source and the oldest date found; that it reads the conversations in the background and then shows a proposal of pages to build; and what it costs, by the account the background uses (`gleanings.py setup show`):
   - their own API key: "one page usually costs $0.1–1.9 at API prices; it stops by itself at your spending cap";
   - the Claude Code or Codex login: "it uses your plan's quota; at 95% it pauses and continues by itself after the reset".
3. If Claude Code's oldest session is much newer than 6 months: say that Claude Code deletes local history after `cleanupPeriodDays` (default 30) and suggest raising it. Do not change the setting yourself.
4. Wait for the user's OK (they may narrow the range or exclude sources / projects / sessions). Then run
   `gleanings.py init-job start --since <range> [--exclude <session ids, comma-separated>]` and tell the user they can
   close this conversation: a notification comes when the proposal is ready, and they can answer here or say "show the
   build proposal" in any conversation.

## 2. Pass 1 — classify sessions (user messages only)

1. `gleanings.py extract --since <range> --users-only --out <tmp>/users` (long messages are cut at 1500 chars).
2. For each session file decide one class from what the user asked:

| Class | The user… |
|---|---|
| `research` | asked to read / look into / compare a paper, article, X post, product, repo, or a field ("look into X", a link + questions) |
| `idea` | discussed an idea of their own (a product, a feature, a life pain point) |
| `own-work` | worked on their own project (coding, planning, debugging) without researching external things |
| `other` | anything else: one-off questions, writing, chores, automated test prompts |

   Rules for unclear cases:
   - Classes combine freely (`research+idea`, `idea+own-work`, …). If the user read or compared any external thing in the session, add `research`.
   - **Own** = the user's own projects **and the projects of the user's team / company that they work on** (repos in their working folders, products they build). Reading or reviewing those is `own-work`, not `research`; list the project in the last column as an own-project candidate.
   - `idea` = the user states a concept of their own (product, feature, life pain point), even in one message.
   - Writing or promotion for an own project → `own-work`; other writing → `other`.
   - A one-line factual question (pricing, "what does this mean", "which model does X use") → `other`, unless the user asked to evaluate or compare.
   - Prompts written by an agent (subagent tasks) and test prompts of the user's own product → `other`.
   - Ids listed as "same conversation also stored as" get no row.
   - date = first and last message date (`2026-11-21~11-23`, or one date).
   `own-work` sessions are not read in pass 2, but their project is an own-project candidate.
3. Many sessions → split into batches of ~150k characters and use subagents if available, each returning rows in the format below. Pass 1 runs on `init_pass1` (Sonnet 5.5): start its subagents with that model explicitly.
4. Write to plan.md, one row per session:
   `| session id | class | date | one line: what it was about | items / ideas named |`
   For `other`, write only the class and date — no summary of private content.

## 3. Pass 2 — read research and idea sessions in full

For each `research` / `idea` session: `gleanings.py extract --session <id> --out <tmp>/full`, read the whole conversation, and write `<vault>/.gleanings/init/findings/<session-id>.md`:

```markdown
# <session id> · <date> · <one line>
## Items
- <Name> | type: paper/article/product/repo | ids/links: … | aliases used: … | via: <X post / who shared / the agent's search that found it, with [n]> 
  - engagement: user asked by name / user asked to research its group / user followed up ([n]) / user tried it / one round only / named only
  - user asked about: <aspects, in the user's words> → dimension candidates. A quote of the user is the whole
    sentence that carries the evidence: never cut out the names asked about, a condition, or who owns what.
  - user corrections — two lines per correction, never one combined line:
    - user said ([n]): <the user's words, with their conditions>
    - agent said ([m]): <what the agent had said / then answered>
  - user opinions: … (message [n]) — the user's own words only; an agent explanation the user did not state goes under "agent said"
  - conclusions reached: … (message [n]) — the agent's answers then, with any source links it gave; the user's corrections override them
## Ideas
- <Name>: pain point (user's words, [n]); decided (user, [n]); open questions
## Own projects mentioned
- <Name>: path / repo if known; what the user said it is, its goal and open problems ([n]); external things it was compared with
  - used / tried / considered: <thing> — role in the project — status (in use / tried, dropped / considered — in the conversation's language) — result or reason ([n])
## Last message: [n]
```

Rules:
- **Never copy secrets** (API keys, tokens, passwords, private links with tokens) into findings or pages, even if the user pasted them.
- **Which items to list**: things the user named, asked about, or that were compared in answer to the user's question. Things the agent brought up that the user never engaged with → one line at the end of Items: "agent mentioned in passing: A, B". Generic concepts (e.g. "tool spec") are not items; note them under the item or idea they belong to.
- Competitors researched for one of the user's ideas → Items, with `for idea: <name>`.
- **Ideas** = the user's own concepts only. An evaluation question ("which structure suits X?") goes under the relevant item or own project, not Ideas.
- **Misheard names** (speech-to-text: "Mem zero" for Mem0, "Lama Index" for LlamaIndex): write the user's wording and the likely name with "to confirm" (fixed words, vault-rules §Language); the merge step resolves them across sessions.
- Ownership unclear (team project or someone else's?) → list under Own projects with "to confirm with the user".
- `Last message` = the highest message number in the file.
- The agent's old answers are not the user's statements. Record them as what the conversation found (with the links it gave), separate from the user's statements, corrections and decisions.
- When the user corrected the agent, the corrected version wins.
- The user's own / team projects (see pass 1) go under **Own projects**, not Items, even when the session reads their code; external things compared with them go under Items.
- Findings are written in the language of the conversation.
- Run pass 2 on `init_pass2` and phase 4 on `init_merge` (both Opus 5.5, the strongest model): they decide what the user said versus what the agent said, and a weaker model mixes the two more often. Start pass-2 subagents with that model explicitly; if you yourself are not running on `init_merge`, do phase 4 in one subagent started with it.
- Use subagents in parallel when available: one per session or per ~150k characters. Give each this section, the pass-1 own/team rules and the vault-rules language rule. Only `research` / `idea` sessions go to pass 2.

## 4. Proposal (confirm with the user)

- **Decide from the user's words, not from the summaries.** plan.md and the findings are summaries; the extracted
  conversations (`full/<session>.md`, messages `### [n]`, the first lines give the working folder `where=`) are the
  record. Open the cited message before you class an item differently from its findings label, leave it out or make
  it a row instead of a page, or put any question to the user; an own-work session has no findings — read its user
  messages for the project's owner, goal and folder. Whatever the conversations already say is not a question for
  the user.
0. Re-apply the current pass-1 rules to the pass-1 rows if any look off (e.g. a subagent prompt classed `research`); record corrected classes, each with its reason, in the proposal (a "Pass-1 classes" part; in the background plan.md is read-only).
1. Merge findings across sessions: the same item under different names (aliases, Chinese/English names, misheard names, "Mem0 / mem zero / 记忆零") becomes one entry. List each merge with its evidence; names still unresolved → one web search each (the user may have used a real but niche name, e.g. a new model); only names still unknown after that go to the questions. `gleanings.py lookup` each against the vault (for re-runs).
2. **What becomes a page, a row, or a line** (`vault-rules.md` §Types, "When a thing gets its own page"). Decide from the user's messages, not the agent's:
   - **Entry page**: the user researched it — asked to read / look into / compare it, or came back to it with follow-up questions (asking to research a group, e.g. "check these competitors' UI, user numbers and funding", and then following up: a follow-up about the group as a whole — "why did they all fail?" — makes every item actually looked into in that group an entry; a follow-up about one item makes only that item an entry, the others are rows without a page). **Items the user names in the request each count as asked about by name** ("look at Notion and Obsidian for me" → both are entries, follow-up or not); the group / follow-up rule applies only when the request did not name the items ("find a few competitors and compare them", the agent picks them); or the user tried it themselves; or it was seriously compared as a competitor / option for one of the user's ideas or projects with follow-up.
   - **Row without a page** in a topic table: other things actually looked into in the same research (facts were found), but answered in one round with no follow-up — e.g. products checked in a comparison the user asked for.
   - **Row in an own-project's `## Used & considered`**: models, tools, repos, APIs used, tried or considered while building that project (e.g. whisper.cpp, SQLite, Deepgram for a voice-notes app), and the third-party components found in its code (libraries, models, services it calls) — never the project's own files, modules or functions (e.g. its own export or search module). They are not entries even if discussed at length. Exception: a product / repo the user asked about as a subject and followed up on (e.g. compared it as an alternative) gets an entry page **and** a Used & considered row (status considered / in use); a component the agent picked that the user never asked about is a Used & considered row only. Used & considered lists what the project itself is built with or on (models, databases, libraries, APIs, services, hardware) — not the user's own development tools (Claude Code, Cursor, Codex, their hooks or plans): a question about those is "no page, no row".
   - **No page, no row**: daily tools (Claude Code, Cursor, Codex) — facts found about them for a project go on that project / idea page; things only named, guessed at ("does it use LangGraph?"), used as a channel (posting to a social network), or a single factual question answered in one round ("SFT or LoRA?", a chip's Bluetooth support) → at most "also looked at" in Notes.
   - A product's features, plans and APIs go on the product's page (or the project page that used them), not their own.
   - For every entry, give the evidence: session id + message numbers of the user's request / follow-ups / trial. No such evidence → not an entry.
3. **Ideas**: the user's own concepts. An idea that later became a repo gets both an idea page (pain point, decisions, open questions) and an own-project page, linked via Derived projects; a project with no idea discussion gets only the own-project page. The user's hypotheses about research ("the weights will spread like a virus") are not ideas → `(user)` notes on the related topic or entry. Variants of one idea (same pain point, the user treats them as one line of work, e.g. a podcast app and a newsletter tool for the same audience) are one idea with a section per variant; split only when the pain point differs.
4. **Own projects**: from findings plus `own-work` sessions' working folders that are git repos. Propose projects the user built or co-builds (`owner: self`) or that belong to the user's team / group and are built by others (`owner: team`). A workflow the user only applied research to ("how could this paper help X's slide pipeline") is not a project: record it as context in that entry's For us; unclear ownership, no known path, or a path that no longer exists → propose with a note and ask. A team product with sub-products (e.g. an office suite: editor, sheets, slides) is one page with a section per sub-product, unless the user compares the sub-products separately. A repo whose remote is in the same organization as a known team project is `owner: team` without asking.
5. **Topics**: group entries and rows without a page following `topic.md` (directions, not items; filename = slug of the English name; definition / includes / excludes; initial dimensions from what the user asked about, `Added from` = date of the session where it was asked). Things in one topic must do the same job (one comparison table makes sense); if they do different jobs, split. A topic needs **at least 2 rows doing the same job** (entry pages or rows without a page). A direction the user explicitly asked to research ("I'm researching this space", "look into the X direction") becomes a topic even if all its rows are without a page. An entry with no peers stays uncategorized. Every entry goes into at least one topic or is explicitly uncategorized.
6. Write `<vault>/.gleanings/init/proposal.md`:
   - **Topics**: name, definition, includes / excludes, dimensions (each with "Added from: the user asked on <session date>"), member entries.
   - **Entries**: name, type, topic(s), source sessions + dates, what the user asked about, corrections to carry over, evidence (session + message numbers).
   - **Rows without a page**: per topic, name + the facts found + source session.
   - **Ideas**: name, status guess, source sessions.
   - **Own projects**: name, path, one-line goal, and the planned `## Used & considered` rows (role, name, status, source).
   - **Name merges** with evidence.
   - **Skipped**: counts of `own-work` / `other` sessions (no details); not-proposed items.
   - **Cost**: number of entries for phase 5 (each: old conversation + key-fact check), plus own-project / topic / idea pages. Rows without a page get no check (they keep the source and date they were found).
   - No priority grades: every proposed entry meets the bar in step 2. Show the cost per topic, so the user can drop a whole topic or single entries.
   - **Questions for the user** (≤ 8): only facts that only the user knows and that change the build — ownership of a project, names still unresolved after search, what a term of the user's means, whether something is the user's project. Do not ask whether to keep or "track" a team project the user works with: by step 4 it gets an `owner: team` page; the user can drop it when confirming the proposal. **Never ask the user to judge a borderline case of steps 2–5**: apply the rule and decide; if the rule does not decide it, the rule has a gap — say so in the proposal under "Cases the rules do not cover" (what happened, which way you decided, why) instead of asking. Each question says in one line what it is about and what changes with each answer.
6b. Write `<vault>/.gleanings/init/build.json`, the pages to build, for the code that builds them one at a time:
   `{"pages": [{"path": "explored/products/voxnote", "kind": "product", "name": "Voxnote", "aliases": ["…"], "sessions": ["<8 chars>", …], "task": "…"}]}`.
   `kind` is paper / article / product / repo / topic / idea / own-project; `path` is the page's folder for that kind
   (explored/papers, explored/articles, explored/products, explored/repos, explored/topics, mine/ideas, mine/projects)
   plus the file name without `.md`; `sessions` are the source sessions (their first 8 characters); `task` is this
   page's part of the proposal, complete enough to build the page from with the conversations: for an entry its type,
   topic(s), what the user asked about, corrections to carry over, the evidence (session + message numbers); for a
   topic its definition, includes / excludes, dimensions with Added from, its rows without a page; for an own project
   its path, goal and Used & considered rows; for an idea its status and sources. An own project also gives `project_path`, its folder on disk, when it exists: the page step may then read its dependency and config files (never secrets).
7. (The background adds the inbox line `init-proposal` and notifies the user.)

## 4b. Proposal review (in a conversation)

When the user asks for the proposal ("show the build proposal", answering the notification, or the inbox reminder
names the `init-proposal` item): run `gleanings.py init-job status` — it must say "waiting for you" — and read
`<vault>/.gleanings/init/proposal.md`.
1. Reply with the proposal in short form, in the user's language: the topics (with how many pages each), the ideas,
   the own projects, the number of pages by kind, and the questions for the user (≤ 8, each saying what changes with
   the answer). Cost in one line, by the account (§1 step 2). Ask them to confirm, or to drop / rename / merge.
2. Apply their edits to proposal.md and build.json (drop the pages they drop; an answer goes into the `task` of the
   pages it affects; a page whose project is not theirs is dropped).
3. Run `gleanings.py init-job build`. If it lists problems in build.json, fix them and run it again.
4. Tell them the pages are built in the background, one at a time, and a notification comes when it is done.

## 5. Build (after confirmation)

Order matters so that links resolve: own-projects → topics → ideas → entries.

The background builds one page at a time on `init_build` (default Opus 5.5): the code gathers the page's material
(its conversations, findings, its build.json entry and the rule files), the model writes the page (steps 1–4 below),
the code runs check-page, verify-page and (ideas, own projects) the completeness check, a fix step re-checks only what
they listed, then lint, and the page is committed. A page that fails twice is skipped and reported.

1. **Own-project pages** (`mine/projects/`, `origin: init`): Goal and Current open problems from what the user said; `path`; `## Used & considered` from the proposal plus the project's code if `path` exists (dependency and config files: models called, databases, main frameworks, external APIs; `(code: path)`). Names stay plain text until the linked entry page exists; after step 4, turn names that got pages into `[[links]]` and add the entry's For us line.
2. **Topic pages** (`origin: init`): Definition / Includes / Excludes / Dimensions from the proposal; rows without a page are written now from the proposal (facts as found then, with source and date); entry rows fill as entries are written.
3. **Idea pages**: follow `../gleanings-idea/SKILL.md` §Record with the findings as the source (dates = the old messages' dates), `origin: init`.
4. **Entries** — built from the old conversations; the web is used only to check key facts. Do **not** run the full gleanings-ingest research (no full-text reading, no team / prior-work / pricing research): that happens later, if the user asks about the item again.
   Steps 0–1, 2a–2c also apply to idea and own-project pages written from conversations (steps 1 and 3): the commonest errors when turning a conversation into pages are giving the agent's words to the user, citing the wrong message, and dropping the conditions the user attached.
   0. **Claims, once per source session** (before the first page that uses it): `gleanings.py claims extract --session <id> --out <tmp>/claims/<session-id>.jsonl` (whole session; `--from` / `--to` for a part). It splits the conversation into windows of 10 messages (3 before each as context), the model lists claims with verbatim quotes, and the code keeps only claims whose speaker matches the message role and whose quote is in that message. Cache the JSONL under the temp dir and reuse it for every page from that session; it prints kept / dropped counts (the dropped log is next to it). A failed window → run it again for that range.
   1. **Content** — write the page from the type's template (`../gleanings-ingest/references/<type>.md`) **from the
      conversation itself** (`gleanings.py extract --session <id>`: the messages about this item, in full), the
      findings / proposal rows, and **last** these instructions (source data first, instructions last). The claims are
      not the source of the page — writing only from claims dropped much of what the user said; they are used by the
      checks in 2b–2c. Attribution rules (each is checked in 2b–2c):
      - **one mark, one speaker**: `(user, MM-DD; session <shortid> [n])` covers only what that user message says; where
        the user and the agent built something together (the user reports a problem, the agent explains the fix, the
        user then uses it), split the sentence: the user's part with the user's message, the agent's part
        `(agent, session <shortid> [m])`. (Chinese content: `会话` for `session`, vault-rules §Language.) The agent's wording, reasons, fixes and causes stay the agent's even when the user
        acted on them;
      - **the user's words, quoted**: what the user said, decided, asked or observed is written with the user's own
        words in quotes (「」 in Chinese content, "…" otherwise) — copied **word for word** from that message (a shorter excerpt is fine; "…" marks a cut) —
        and as little of your own wording around it as possible. Paraphrase the user only for a long passage, and
        then add, drop or harden nothing. Every quote is checked
        by code against the cited message; under `## Decisions` a decision without the user's quote, or a quote that
        is a question, is reported;
      - **status is kept**: a question or a "maybe" is not a decision (a question goes to Open questions, never under
        Decisions); a conditional view or agreement keeps its condition ("if …", "as long as …", "for now"; a "not final yet" in
        the same message covers every point it could apply to, unless the message ties it to one other point);
      - **the user's idea stays the user's**: when the agent restates, agrees with or implements something the user
        proposed, it is the user's proposal (cite the user's message), not "the agent suggested";
      - **every statement about who said or did what carries a message number** — `(user …)` / `（agent …）` marks,
        inline "the user thinks / tried / asked …", "the agent suggested / found / first said … then corrected …", and the one-line summary too. A story
        "agent first said X, then corrected" cites both messages;
      - **no claims about what the user did not say** ("the user stated no pain point") unless the whole session was read for it;
        write it as `the conversation does not mention X (session <shortid> [a–b])` (Chinese content: `对话里没有提到 X（会话 <shortid> [a–b]）`);
      - the user agreed to an agent suggestion → `(user agreed, MM-DD; session <shortid> [n])` citing the user's message;
        the agent's suggestion is cited as the agent's;
      - where the user corrected the agent, the corrected version wins; what the user asked about → answered on the page; those aspects become topic columns (`Added from` = the old session date);
      - sections the conversations never covered → `n/a: not covered in the conversations at init` (not researched now).
   2. **Key-fact check** (web, a few lookups per entry — only these):
      - **identity**: official name and canonical link (official site / repo / arXiv id / DOI) → `ids`, so `gleanings.py lookup` can find it later; misheard names resolved;
      - **status now**: does it still exist — site up, repo last commit, product not shut down, latest paper version;
      - **open source**: what is open and the license. GitHub API `Other` / `NOASSERTION` means GitHub could not classify the file, not "no license": read the LICENSE file itself; never overwrite an earlier license fact with "Other";
      - **anything the user doubted or corrected** in the old conversation that the conversation left unsettled.
      **A web link is a source only for what that page says when you open it in this step.** A statement from the old
      conversation that you did not check on the page keeps the conversation message as its only source (no link next
      to it); one the page now contradicts is written as the page says, with the link.
      A key fact that contradicts the old conversation → write the current one with its source; keep the old statement in Changelog with the date. Different but compatible facts (an archive date vs. "stopped maintenance", a newer version) are additions, not corrections.
   2a. **`(user, MM-DD)` only for the user's own words or decisions** (step 1's rules), checked against the cited
       message. A label or summary that restates them (a Decisions line's lead-in, the frontmatter summary) keeps the
       same commitment, in the page's language: 「下个月也许试试 Windows 版」 is not 「下个月做 Windows 版」. Every mark and every inline "the user … / the agent …" statement carries its message number (`[n]`, with
       `session <shortid>` when the page uses more than one session).
   2b. **`gleanings.py claims check-page <page> --claims <tmp>/claims/<session>.jsonl [--claims …]`** — code, free.
       It lists: user marks citing a message with no verified user claim (for an agreement mark: a `user_agreement`); inline user
       statements none of whose cited messages has one; agent statements citing only user messages; marks and
       statements with no message number. Each listed line is a **question, not a verdict**: read the cited messages
       (and, for a statement without a number, find where it was said) and then cite the right message, make it the
       agent's / the user's, or remove it — or leave it if it is right (e.g. the extraction missed that claim). Do not
       add claims by hand.
   2c. **`gleanings.py claims verify-page <page> --claims … --out <tmp>/verify-<page>.txt`**: one independent check
       per mark (user and agent) on `init_verify`, seeing only that sentence (the covered part in ⟦ ⟧) and the cited
       messages (+ the one before each). Lines under "serious" are **to re-check, not to apply blindly** (in testing the checker
       was wrong about 1 in 15 of its serious flags): read the cited messages yourself, and if the flag is
       right change **only the flagged span** (minimal edit: restore the condition, give it to the right speaker, cite
       the right message, or remove it); if it is wrong, leave the sentence. Do not rewrite the rest of the page.
       Lines under "minor" are hints: do not edit for them alone. Re-check only the edited lines
       (`verify-page … --lines <n,m>`) and run check-page again.
   2d. **Completeness**: `gleanings.py claims uncited --claims … --session <8 chars>` lists the user's
       decisions / corrections / agreements / opinions from that session that no page of the vault cites yet (code
       only). For each: open the message; add it, word for word in quotes with its message number, to the right section
       of the page it belongs to if it matters for that item (goal, scope, a requirement, who tests, a decision, a
       correction, a trial impression); skip one-off debugging steps, parameter tries, things already on a page under
       another message, and habits the user wants agents to keep (not knowledge-base content).
   3. Frontmatter `origin: init`, `verified: <today>`, `via` from findings. Changelog: `created (init, from <source> session <date>; only name / link / status / open source checked)`, in the content language. Run the ingest checklist items that apply (provenance marks, user vs agent separated, no secrets, For us specific).
   4. Topic rows, `## Topic & similar entries` and `## For us` as in gleanings-ingest steps 5–7, from what the conversations established.
   (The background commits each page after its checks; ignore `ORGANIZE DUE` during init.)
5. **Attach sessions** (the background does this): every `research` / `idea` session is marked up to its last message, so gleanings-sync follows later messages.
5b. **Cross-page pass** after the last batch (and after each batch when pages link each other): every name that now has a page is a `[[link]]` (remove "page to come" notes); each topic-table cell matches its entry page and cites the same source; rows without a page exist for every looked-into item that has no page yet; no build-process text left in pages ("row to be added" etc.). Every idea and own-project lists the topics it belongs to in `topics:` (own-projects were built before the topics).
6. (The background does the rest:) lint, the organize baseline (this build counts as the first organize), `sync_since`, the commit "init: complete", the `init-proposal` inbox item closed, the raw extracts deleted, and a notification.

## 6. Progress and the end (in a conversation)

- "How is the build going": `gleanings.py init-job status` → say where it is in plain words (reading the
  conversations / waiting for your OK on the proposal / N of M pages built), what it has cost if it uses the API key,
  and any pause (quota, cap) with what ends it. "Stop the build": `gleanings.py init-job stop` (built pages stay).
- After it is done: counts of pages by kind; topics with their page counts; ideas; pages not built (with the reason
  status gives); that the research and idea conversations are now followed by the background sync; the
  `cleanupPeriodDays` reminder if relevant.
- A paused build at the first-build cap continues when the user raises the cap (gleanings-setup:
  `setup caps --init N`).
