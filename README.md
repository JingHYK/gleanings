# Gleanings

Research and ideas, kept for your agents.

A set of agent skills plus a local Markdown (Obsidian-compatible) vault. It records what you research (papers, articles, products, repos), your own ideas and projects, compares researched items in topic tables, and links research to the ideas and projects it helps — so any agent (Claude Code, Codex, Cursor) can use it as your personal context.

- `skills/` — gleanings-setup, gleanings-ingest, gleanings-idea, gleanings-init, gleanings-organize, gleanings-sync, gleanings-query
- `scripts/launchd/` — launchd template: `gleanings.py sweep --run` every 15 min; conversations idle ≥ 30 min get synced
- `scripts/gleanings.py` — deterministic helpers (standard library only)

## Install

Needs macOS, python3 ≥ 3.9 (the one macOS ships is fine), git, and the `claude` CLI (or `codex`, see below) for the background sync. The skills themselves work in Claude Code, Codex and Cursor.

Pick one:

- **Claude Code plugin**: in Claude Code run
  ```
  /plugin marketplace add JingHYK/gleanings
  /plugin install gleanings@gleanings
  ```
  In your next session, say "set up Gleanings" (the agent offers it too).
- **One line in Terminal** (installs the released version):
  ```
  curl -fsSL https://raw.githubusercontent.com/JingHYK/gleanings/main/get.sh | bash
  ```
  Or hand that line to your agent: it installs without questions and then asks you the setup questions in the conversation.
- **From a clone**: `./install.sh` (options: `--vault ~/Notes/KB`, `--agents claude,codex,cursor|none`, `--no-launchd`, `--no-questions`).

A downloaded or plugin copy is installed to `~/.local/share/gleanings/app`, so updates and temp folders never break the background job; a git clone runs in place. Installing is idempotent and never uses sudo. It:
- creates the vault with `gleanings.py init` if it does not exist (an existing vault is not touched);
- merges `vault` and `kb_py` into `~/.config/gleanings/config.json` (other keys are kept);
- links each skill into the agents' user skill folders: Claude Code `~/.claude/skills/`, Codex and Cursor `~/.agents/skills/` (the plugin brings its own skills to Claude Code);
- writes `~/Library/LaunchAgents/net.gleanings.sweep.plist` (absolute python / script / vault; `PATH` includes the folder of `claude`, which launchd cannot otherwise find) and loads it with `launchctl bootstrap`. Log: `~/Library/Logs/gleanings-sweep.log`;
- prints what it did, the settings, and a reminder to raise Claude Code's `cleanupPeriodDays` (it does not change your settings).

### First setup

Three choices, each with a default:
1. **Background sync** on or off (default on): conversations idle for 30 min are synced into the vault.
2. **Which account pays for the background model calls**: your Claude Code login (default; your plan's quota, pauses at 95% and continues after the reset) or your own Anthropic API key (see below).
3. **Build the vault from your past conversations** now or later (default later; it shows how many it found and the cost before it starts).

Run in Terminal, install.sh asks these itself (Enter takes the default). Run by an agent (no terminal), it asks nothing and leaves the background sync off; tell the agent "set up Gleanings" and it asks you in the conversation (the gleanings-setup skill). Change any setting later the same way, e.g. "turn off auto sync", "use my API key", "set the daily cap to 30", "how much did the background spend today", or with `python3 scripts/gleanings.py setup show|sync|backend|key|caps`.

### Building the vault from your past conversations

Say "build my KB from my history" (or answer yes in the setup). You confirm two things, everything else runs in the background and you can close the conversation:
1. **The range**: how many conversations it found and from when; you say go.
2. **The proposal**: when the conversations have been read you get a notification; say "show the build proposal" (in that conversation or any other). It lists the pages it would build — researched things, ideas, projects, topics — and at most a few questions only you can answer. Drop what you don't want, then confirm.

It then builds one page at a time, checks each against the conversations (who said what, quotes, message numbers), commits it, and notifies you when done. Ask "how is the build going" any time. With your own API key one page usually costs $0.1–1.9 and it stops by itself at your spending cap; with the Claude Code login it uses your plan's quota and pauses and continues by itself.

### Which model runs the background sync, and who pays

- **Claude Code login** (default): the background calls `claude -p` with your login, so it uses your plan's quota. API keys in the environment are removed from these calls. At 95% of the 5-hour or weekly window (or when usage credits start) the sync pauses, notifies you, and continues after the reset.
- **Your Anthropic API key**: pay per use on your Anthropic account. The key is kept in the macOS Keychain (item `gleanings` / `anthropic-api-key`), never in a file, a log or a command line; it is entered in a hidden Terminal prompt or a Mac dialog, never in the chat. Each background call gets it in its own environment only. Spending is counted from the cost the CLI reports per call (Claude Code's own estimate; your Anthropic Console has the bill). At the daily cap (default $20) the sync pauses until midnight and notifies you; raising the cap or switching account ends the pause. The first build from your past conversations has its own cap (default $50); at the cap it pauses until you raise it. The count can go past the cap by the calls already running when it is reached (up to 4 quick checks, or one write step of usually a few tenths of a dollar), and a call that times out is not counted. Not used with `"agent": "codex"` (the key is never given to Codex).
- Your agent conversations themselves always run on whatever account that agent uses; these settings only cover the background.

Options also come from env: `GLEANINGS_VAULT`, `GLEANINGS_AGENTS`, `GLEANINGS_NO_LAUNCHD=1`, `PYTHON`, `CLAUDE_BIN`.

For development, the clone also loads as a plugin: `claude --plugin-dir /path/to/gleanings`.

## Use

Talk to your agent as usual:
- "看看这篇 / research this <link>" → gleanings-ingest
- "我有个想法 / note this idea" → gleanings-idea
- "我们之前看过的 X 怎么样 / what did we find about X" → gleanings-query
- "设置 Gleanings / set up Gleanings", "关掉自动同步 / turn off auto sync", "后台改用我的 API key / use my API key" → gleanings-setup
- "从以前的对话建库 / build my KB from my history" → gleanings-init (first time)
- Conversations idle for 30 min are synced in the background (launchd); results land in the vault or its `inbox.md`.

Open the vault in Obsidian (or any Markdown editor) to browse it.

## What's in the vault

Plain Markdown files in a git repository; every change is a commit, so any change can be undone.

```
Gleanings/
├── explored/           things you researched
│   ├── topics/         one page per direction you research, with a comparison table of what is in it
│   ├── papers/  articles/  products/  repos/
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
- **Topic**: what the direction covers and leaves out, and a table comparing its papers, products and repos on the things you asked about (each cell with its source and date).
- **Idea**: the pain point, details, competitors, open questions, and the projects that came out of it.
- **Project**: goal, open problems, what it uses or tried (models, libraries, services), and the research that helps it.
- Every page: a one-line summary, links to related pages, and a Changelog. What you said is marked as yours, with the date and the conversation it came from; what an agent said is marked as the agent's.

How pages connect: a researched item belongs to one or more topics and appears as a row in their tables; ideas and projects link the research that helps them (and the research page says how, under "For us"); an idea links the projects made from it. Topics are regrouped by gleanings-organize when they grow or overlap.

### Background sync settings (`~/.config/gleanings/config.json`)

- `"agent": "claude"` (default) or `"codex"` (**experimental**) — which CLI runs the two background steps. **Risk with `codex`: Codex can read any file on your disk and send what it reads to OpenAI's model; its commands run in a sandbox (no writes outside the vault and a temp folder, no network) but are not limited to Gleanings' own script.** Web search is always off with `codex`. Both steps run through `codex exec` on your saved Codex login. launchd must find `codex`: install.sh puts only the folder of `claude` on the job's `PATH`, so check that `codex` is there too (with Homebrew both are in `/opt/homebrew/bin`).
- `"models"` — model per step, e.g. `{"sync_filter": "...", "sync_write": "..."}`. Defaults: Claude Haiku / Sonnet 5.5; with `agent: codex`, `gpt-6-luna` / `gpt-6.2-sol`. `python3 scripts/gleanings.py models` shows what is used.
- `"sync_parallel"` (default 4) — filter calls that run at the same time. Write steps always run one after another, and the sweep commits each one separately.
- `"auto_sync"` (default true), `"auth"` (`"login"` default, `"key"` = your API key in the Keychain, `"env"` = API keys from the environment, no cap), `"daily_cap_usd"` (20), `"init_cap_usd"` (50) — set through the setup (above).

## Uninstall

```
curl -fsSL https://raw.githubusercontent.com/JingHYK/gleanings/main/get.sh | bash -s -- --uninstall   # one-line or plugin install
./uninstall.sh                                                                                       # from a clone
```
(For the plugin, also `/plugin uninstall gleanings@gleanings`.)

Removes the skill links it made, the installed copy in `~/.local/share/gleanings/app`, the launchd job (`launchctl bootout`) and its log, the config keys install added (the config file too if install created it and nothing else is left), the API key saved in the Keychain and the spending record. It never deletes the vault; delete it yourself if you want.

Status: early (0.5.0). The background sync and the first build run on macOS (launchd); the skills work wherever Claude Code, Codex or Cursor run.
