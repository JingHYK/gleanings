---
name: gleanings-setup
description: Set up Gleanings right after it is installed, and change its settings later in conversation — whether conversations are synced into the knowledge base (KB) in the background, which account pays for the background model calls (the user's Claude Code login, their Codex login, or their own Anthropic API key), the spending caps, and what was spent. Use when the user says "set up Gleanings", "Gleanings settings", "use my API key for the background", "switch back to my Claude login", "use my Codex login for the background", "delete my API key from Gleanings", "set the daily cap to 30", "turn off auto sync", "turn the sync back on", "how much did the background spend today", "设置 Gleanings", "后台改用我的 API key", "切回 Claude 登录", "后台用 Codex 登录", "把 key 删掉", "每日上限改成 30", "关掉自动同步", "打开自动同步", "后台今天花了多少", "现在 Gleanings 是什么设置"; also when another Gleanings skill finds no config. Building the KB from past conversations is gleanings-init (this skill offers it and hands over).
---

# gleanings-setup

The settings live in the config file and the macOS Keychain; `gleanings.py setup …` reads and changes them. The user
never needs a terminal: you run the commands and say what changed.

## 0. Paths

- `GLEANINGS_PY` / `GLEANINGS_VAULT` (absolute paths) when your context gives them; otherwise Read
  `~/.config/gleanings/config.json` (`kb_py`, `vault`). Run `python3 <kb_py> setup <…>` — no `VAR=value` prefix.
- **No config** (Gleanings installed as a plugin, or the install never ran): the installer is
  `<this skill's folder>/../../scripts/install.py`. Explain that Gleanings needs macOS, Python 3.9+ and Git, and a
  signed-in agent CLI for background processing. Installation creates a local vault, copies the bundled program
  to a stable location, and registers a user-level macOS background service with sync initially off. Ask for
  approval and where the vault should go (default `~/Gleanings`). Run `python3 <that path> install --no-questions
  --vault <path>`, adding `--codex-plugin` when the plugin root contains `.codex-plugin/plugin.json`, or `--plugin`
  when this skill's folder is inside `~/.claude/plugins/`. It prints the settings; continue with §1.
- **Codex plugin updates**: compare the bundled manifest and the manifest next to the installed program when the
  user opens setup. If the versions differ, offer to update the local copy using the bundled installer with
  `--codex-plugin --no-questions` and the same vault. To remove the background service and installed program, run
  its `uninstall.sh` on the user's request, then tell the user to uninstall the plugin in the Plugins directory.

## 1. First setup

Run `setup show`. Then ask in one short message, each with its default, in the user's language:

1. **Background sync** — "Gleanings saves original Claude Code and Codex conversation files locally as they change, and when a conversation has been idle for 30 minutes, reads it in the background and
   updates your KB (corrections, research, ideas, project progress). Knowledge extraction sends relevant conversation text to the model service you select (OpenAI or Anthropic). Turn it on? (default: no)". Turning it off pauses both activities; existing archived files remain stored outside the KB. If asked about cost:
   a quick check of each conversation costs a fraction of a cent; writing costs more when there is something to
   write — a long research conversation can come to about $1.
2. **Which account pays for the background model** (only if 1 is yes) — "your Claude Code login, your Codex login
   (either: your plan's quota; it pauses at 95% and continues after the reset) or your own Anthropic API key (pay
   per use, with a daily cap of $20, changeable)". Default: the login of the agent you are running in (Codex →
   Codex login, Claude Code → Claude Code login); `setup show` says what is set now.
3. **Build the KB from past conversations** — "Do you want me to look through your past conversations and build the
   KB from them? I'll first show how many I find and what it would cost. (default: not now; you can ask any time)".

The user may answer all at once, one at a time, or say "defaults" (→ no, this agent's login, not now). Do what they
answered; do not ask again what they already said.

- API key → §3. Claude Code login → `setup backend login`; Codex login → `setup backend codex` (skip the command
  when `setup show` already says that account).
- Sync yes / no → `setup sync on` / `setup sync off`. If sync was enabled, select and verify the requested model account before turning sync on. If the account setup fails, leave sync off and explain the failure.
- Build now → hand over to gleanings-init (it shows counts, range and cost and waits for the user's OK). Not now → say
  how to ask later ("build my KB from my history").

End with §5.

## 2. Changing a setting later

| The user says | Run |
|---|---|
| turn the sync off / on | `setup sync off` / `setup sync on` |
| use my API key | §3 |
| back to my Claude login | `setup backend login` (the key stays saved) |
| use my Codex login | `setup backend codex` (the key stays saved) |
| delete my key | `setup key --forget` (also switches to the Claude Code login) |
| daily cap 30 / first-build cap 80 | `setup caps --daily 30` / `setup caps --init 80` |
| what are my settings / how much was spent | `setup show` |

Only change what was asked. A cap matters only with the API key: if the user changes it while on the Claude Code
login, do it and say so in one clause. Raising the cap or switching account also ends a pause at the cap (the
command says so; pass it on).

## 3. Saving the API key

1. Tell the user: create or copy a key at console.anthropic.com → API keys; **do not paste it into this chat**. A Mac
   dialog will appear where they paste it; it goes straight into the Keychain and you never see it.
2. Run `setup key` with a long timeout (up to 6 minutes; the dialog waits 5). It checks the key with Anthropic (no
   charge), saves it and switches the background to it.
   - The user says the key is already in their environment (`ANTHROPIC_API_KEY`) and wants that one → `setup key
     --from-env`.
   - "run in Terminal" (no dialog possible here) → give the user that command to run in Terminal and wait; until a
     key is saved the background stays on the Claude Code login — say so.
   - "did not accept this key" / "no key entered" → nothing changed; tell the user and offer to try again.
3. Then ask whether to keep the daily cap ($20) and run `setup caps --daily N` if they change it. The first build from
   past conversations has its own cap ($50, `setup caps --init N`): mention it when the user builds from them.

**Key safety.** Never read, print or copy the key: no `security` commands, no echoing the environment, never the key
in a command, a file or the KB. If the user pastes a key into the chat anyway: do not use it, do not repeat it, do
not write it anywhere; tell them it is now stored in this conversation's history on this computer, that they should
delete that key at console.anthropic.com and create a new one, and then save the new one through §3.

## 4. What not to do

- Do not change Claude Code's own settings (e.g. how long it keeps conversations); only tell the user about them.
- Do not start the background sync by hand or run a build without the user's OK.

## 5. Reply

Short, in the user's language:
- what changed (or "nothing changed"), then the settings from the last `setup show`, in plain words;
- after a first setup: "to change any of this later, just tell me (e.g. turn off the sync, use my API key, set the
  daily cap)", and one thing to try now: share a link and say "save this".
