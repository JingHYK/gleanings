# Gleanings

**Gleanings keeps what you work out with Claude Code and Codex — the papers and products it researched for you, the ideas you talked through, the projects you're building — in one connected knowledge base, so your agent can build on all of it in later conversations.**

## Quick install (macOS)

No repository download needed. Pick the agent you already use:

**Claude Code** — in a Claude Code conversation:

```text
/plugin marketplace add JingHYK/gleanings
/plugin install gleanings@gleanings
```

**Codex** — in Terminal:

```bash
codex plugin marketplace add https://github.com/JingHYK/gleanings.git
codex plugin add gleanings@gleanings
```

Start a new conversation in your agent and say **"set up Gleanings"**. Choose your vault, whether to enable background sync, and whether to build the knowledge base from past conversations.

Alternatively, a single Terminal command installs the released version for both agents:

```bash
curl -fsSL https://raw.githubusercontent.com/JingHYK/gleanings/main/get.sh | bash
```

Requires macOS, Python 3.9+, Git, and a signed-in Claude Code or Codex CLI for background processing. If you already have a repository checkout, `./install.sh` also works (options: `--vault ~/Notes/KB`, `--agents claude,codex|none`, `--no-launchd`, `--no-questions`).

## What Gleanings does

Much of what you do with your agent is figuring things out. You ask it to read a paper and explain it, check what a blog post really claims, find and compare products. You talk an idea through until you know what it should be. You make decisions on the project it's helping you build. Many conversations end with something worth keeping, and then it's buried in its own thread. The next paper on the same topic starts from zero. The product that answers your idea's open question sits in a chat you've forgotten. Your project never hears about the research that would have changed a decision.

Gleanings turns those conversations into one knowledge base on your Mac, with everything linked:

- **Research, ideas and projects in one place.** The papers, articles, products and repos you dug into: what each one is, what you learned, and where that came from. Every idea, with your own words, decisions and open questions. Every project, with its goal, open problems and the tools it uses, tried or considered. It can start from the conversations already on your Mac: it proposes what to build, you approve, and it builds the pages in the background.
- **New research lands next to the old.** A new paper or product goes into its topic's comparison table, next to the earlier ones in the same direction, and is linked to the ideas and projects it bears on.
- **Ideas and projects pick up what you've learned.** Open an idea or a project to see the research that applies to it and what is still open.
- **Nothing to remember to save.** When a conversation goes quiet, Gleanings files new findings, your opinions, decisions on your ideas and progress on your projects.
- **Sourced, with your words kept apart.** Every fact has a source. What you said is kept apart from what the agent said.
- **Ask, and get linked answers.** Ask "what did we find about X?" in Claude Code or Codex and get an answer that links to the pages. It's plain Markdown in a local git repo: open it in Obsidian or edit it by hand.

Under the hood: agent skills (`skills/`), a background job that syncs conversations idle for 30 minutes (`scripts/launchd/`), and a standard-library Python helper for everything deterministic (`scripts/gleanings.py`). Claude Code and Codex conversations go into the same vault, whichever account runs the background job. The vault and the job stay on your Mac; the job sends conversation text to the model of the account you choose (Anthropic or OpenAI), as your agent itself does.

Status: early (0.7.0). macOS only.

### First setup

Three choices, each with a default:
1. **Background sync** on or off (default off): the same periodic scan archives original local conversations and syncs knowledge from conversations idle for 30 min into the vault. Knowledge extraction sends relevant conversation text to your selected model service.
2. **Which account pays for the background job's model calls**: your Claude Code login (default), your Codex login (the default when only Codex is installed), or your own Anthropic API key (see below).
3. **Build the vault from your past conversations** now or later (default later; it shows how many it found and the cost before it starts).

When you run install.sh in Terminal, it asks these itself (Enter takes the default). When an agent runs it, it asks nothing and leaves background sync off; tell the agent "set up Gleanings" and it asks you in the conversation (the gleanings-setup skill). Change any setting later the same way, e.g. "turn off auto sync", "use my API key", "set the daily cap to 30", "how much did the background spend today", or with `python3 scripts/gleanings.py setup show|sync|backend|key|caps`.

### Original conversation archive

With background sync on, the scan also saves the original files of supported interactive Claude Code and Codex sessions, including conversations that produce no KB entry. It captures available old sessions on the first scan and changes on later scans, before model calls or quota checks. Original files are kept locally under `~/.local/share/gleanings/archive/`, separately from the vault and its Git history. They may contain tool outputs or other private content. Turning background sync off pauses capture; neither source-file deletion nor uninstall automatically deletes existing archive files. Ordinary Claude Chat, Cowork and ChatGPT Chat are not yet supported sources.

Ask your agent to find a past conversation or read the original messages behind a KB citation. The command-line equivalents are:

- `python3 scripts/gleanings.py archive status`
- `python3 scripts/gleanings.py archive search "keyword" --source claude --since 90d`
- `python3 scripts/gleanings.py archive read SESSION --from 1 --to 10`
- `python3 scripts/gleanings.py archive run` (capture now, without running the knowledge sync)

Search and read use the same numbered user/assistant message view as knowledge sync. Search results include the archive ID and snapshot ID so you can read the exact matching version, including when a source file was later rewritten.

### Building the vault from your past conversations

Say "build my KB from my history" (or answer yes in the setup). You confirm two things; everything else runs in the background, and you can close the conversation:
1. **The range**: how many conversations it found and from when; you say go.
2. **The proposal**: when the conversations have been read you get a notification; say "show the build proposal" (in that conversation or any other). It lists the pages it would build — researched things, ideas, projects, topics — and at most a few questions only you can answer. Drop what you don't want, then confirm.

It then builds one page at a time, checks each against the conversations (who said what, quotes, message numbers), commits it, and notifies you when done. Ask "how is the build going" any time. With your own API key one page usually costs $0.10–$1.90, and it stops by itself at your spending cap; with the Claude Code or Codex login it uses your plan's quota, pauses at the limit, then resumes on its own.

### Which model runs the background sync, and who pays

- **Claude Code login** (default): the background job calls `claude -p` with your login, so it uses your plan's quota. API keys in the environment are removed from these calls. At 95% of the 5-hour or weekly window (or when usage credits start) the sync pauses, notifies you, and continues after the reset.
- **Codex login**: the background job calls `codex exec` with your saved Codex login, so it uses your ChatGPT plan's quota. Every background step runs on Codex (models: `gpt-6-luna` for the quick checks, `gpt-6.2-sol` and `gpt-6.2-astra` for reading and writing). After each step it reads your Codex usage (`codex app-server`, no model call); at 95% of the 5-hour or weekly window background sync pauses, notifies you, and continues after the reset.
- **Your Anthropic API key**: pay per use on your Anthropic account. The key is kept in the macOS Keychain (item `gleanings` / `anthropic-api-key`), never in a file, a log or a command line; it is entered in a hidden Terminal prompt or a Mac dialog, never in the chat. Each background call gets it in its own environment only. Spending is counted from the cost the CLI reports per call (Claude Code's own estimate; your Anthropic Console has the bill). At the daily cap (default $20) the sync pauses until midnight and notifies you; raising the cap or switching account ends the pause. The first build from your past conversations has its own cap (default $50); at the cap it pauses until you raise it. The count can go past the cap by the calls already running when it is reached (up to 4 quick checks, or one write step of usually a few tenths of a dollar), and a call that times out is not counted.
- Your agent conversations themselves always run on whatever account that agent uses; these settings only cover the background job.

Options also come from env: `GLEANINGS_VAULT`, `GLEANINGS_AGENTS`, `GLEANINGS_NO_LAUNCHD=1`, `PYTHON`, `CLAUDE_BIN`.

For development, the clone also loads as a plugin: `claude --plugin-dir /path/to/gleanings`.

## Use

Talk to your agent as usual (English and Chinese both work):
- "research this <link>" / "看看这篇" → gleanings-ingest
- "note this idea" / "我有个想法" → gleanings-idea
- "what did we find about X" / "我们之前看过的 X 怎么样" → gleanings-query
- "set up Gleanings" / "设置 Gleanings", "turn off auto sync" / "关掉自动同步", "use my API key" / "后台改用我的 API key" → gleanings-setup
- "build my KB from my history" / "从以前的对话建库" → gleanings-init (first time)
- Conversations idle for 30 min are synced in the background (launchd); results land in the vault or its `inbox.md`.

Open the vault in Obsidian (or any Markdown editor) to browse it. See the [privacy policy](PRIVACY.md) for storage, processing, retention and deletion details.

## What's in the vault

Plain Markdown files in a git repository; every change is a commit, so any change can be undone.

```
Gleanings/
├── explored/           things you researched
│   ├── topics/         one page per direction you research, with a comparison table of what is in it
│   └── papers/  articles/  products/  repos/
├── mine/               your own
│   ├── ideas/
│   └── projects/       things you build (with the folder or repo they live in)
├── index.md            every page with a one-line summary
├── log.md              what was written when
├── inbox.md            the few things waiting for your OK (e.g. "research X?", "make a page for project Y?")
└── AGENTS.md           the vault's rules, for any agent that opens the folder
```

What a page holds:
- **Paper / article / product / repo**: what it is and how it works, evidence or cost, what is open source, what you yourself found or said about it, and "For us": how it bears on your ideas and projects.
- **Topic**: what the direction covers and leaves out, a table comparing its papers, products and repos on the things you asked about (each cell with its source and date), and your ideas and projects in that direction.
- **Idea**: the pain point, details, competitors, open questions, and the projects that came out of it.
- **Project**: goal, open problems, what it uses or tried (models, libraries, services), and the research that helps it.
- Every page: a one-line summary, links to related pages, and a Changelog. What you said is marked as yours, with the date and the conversation it came from; what an agent said is marked as the agent's.

How pages connect: a researched item belongs to one or more topics and appears as a row in their tables; ideas and projects belong to the topics of their direction and link the research that helps them (and the research page says how, under "For us"); an idea links the projects made from it. When enough new research has come in, or a topic is created or redefined, the background job tidies the topics (merges, splits, new topics) and checks that every researched item, idea and project is in the right topic, then tells you what changed (without the background job, your agent does this in a conversation).

### Background sync settings (`~/.config/gleanings/config.json`)

- `"agent": "claude"` (default) or `"codex"` — which CLI runs the background job (set by the setup: "use my Codex login").
- `"models"` — model per step, e.g. `{"sync_filter": "...", "sync_write": "..."}`. Defaults: Claude Haiku / Sonnet / Opus 5.5 by step; with `agent: codex`, `gpt-6-luna` / `gpt-6.2-sol` / `gpt-6.2-astra` for the same steps. `python3 scripts/gleanings.py models` shows what is used.
- `"sync_parallel"` (default 4) — filter calls that run at the same time. Write steps always run one after another, and the sweep commits each one separately.
- `"auto_sync"` (default true), `"auth"` (`"login"` default = the Claude Code or Codex login, `"key"` = your Anthropic API key in the Keychain, `"env"` = API keys from the environment, no cap), `"daily_cap_usd"` (20), `"init_cap_usd"` (50) — set through the setup (above).

### What install does

A downloaded or plugin copy is installed to `~/.local/share/gleanings/app`, so updates and temp folders never break the background job; a git clone runs in place. Installing is idempotent and never uses sudo. It:
- creates the vault with `gleanings.py init` if it does not exist (an existing vault is not touched);
- merges `vault` and `kb_py` into `~/.config/gleanings/config.json` (other keys are kept);
- links each skill into the agents' user skill folders: Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/` (the plugin brings its own skills to Claude Code and links them for Codex);
- writes `~/Library/LaunchAgents/net.gleanings.sweep.plist` (absolute python / script / vault; `PATH` includes the folders of `claude` and `codex`, which launchd cannot otherwise find) and loads it with `launchctl bootstrap`. Log: `~/Library/Logs/gleanings-sweep.log`;
- prints what it did, the settings, and a reminder to raise Claude Code's `cleanupPeriodDays` (it does not change your settings).

## Uninstall

```
curl -fsSL https://raw.githubusercontent.com/JingHYK/gleanings/main/get.sh | bash -s -- --uninstall   # one-line or plugin install
./uninstall.sh                                                                                       # from a clone
```
(For the plugin, also `/plugin uninstall gleanings@gleanings`.)

Removes the skill links it made, the installed copy in `~/.local/share/gleanings/app`, the launchd job (`launchctl bootout`) and its log, the config keys that install added (the config file too if install created it and nothing else is left), the API key saved in the Keychain and the spending record. The vault and original conversation archive are retained. To delete the archive, use `archive status` to locate the directory before uninstalling and remove it after the background job is stopped.

## Acknowledgements

The paper-reading rules and the quality checklist are adapted from [DeepPaperNote](https://github.com/917Dhj/DeepPaperNote) (MIT).
