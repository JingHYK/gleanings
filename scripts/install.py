#!/usr/bin/env python3
"""install.py — the work behind install.sh / uninstall.sh. Standard library only.

install:   create the vault if missing, merge {vault, kb_py} into ~/.config/gleanings/config.json, symlink each skill
           into each agent's user skill folder, render and load the launchd job. Idempotent.
uninstall: undo exactly what install recorded in ~/.config/gleanings/install.json. Never deletes the vault.

User-level skill folders: Claude Code reads ~/.claude/skills, Codex reads ~/.agents/skills.
Everything is relative to $HOME, so the tests run it against a temporary HOME. `launchctl` is $LAUNCHCTL if set
(tests point it at a stub), else /bin/launchctl.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from xml.sax.saxutils import escape

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "gleanings.py"
SKILLS = REPO / "skills"
PLIST_TEMPLATE = REPO / "scripts" / "launchd" / "net.gleanings.sweep.plist"
LABEL = "net.gleanings.sweep"
AGENTS = ("claude", "codex")
HOME = Path.home()
CONFIG_DIR = HOME / ".config" / "gleanings"
CONFIG = CONFIG_DIR / "config.json"
MANIFEST = CONFIG_DIR / "install.json"
PLIST = HOME / "Library" / "LaunchAgents" / f"{LABEL}.plist"
LOG_DIR = HOME / "Library" / "Logs"
LOG = LOG_DIR / "gleanings-sweep.log"
# User-level skill folders (Claude Code, Codex).
SKILL_DIRS = {"claude": HOME / ".claude" / "skills", "codex": HOME / ".agents" / "skills"}
SETUP_KEYS = ("auto_sync", "auth", "agent", "daily_cap_usd", "init_cap_usd")   # written by `gleanings.py setup`
# Where a downloaded or plugin copy of Gleanings is installed, so the config, the skill links and the launchd job
# point to a path that stays (a plugin's own folder changes with every update and old ones are removed; a download
# sits in a temp folder). A git checkout (development) is used in place.
APP = Path(os.environ.get("GLEANINGS_APP") or HOME / ".local" / "share" / "gleanings" / "app")
APP_FILES = ("skills", "scripts", "hooks", ".claude-plugin", ".codex-plugin", "assets", "install.sh",
             "uninstall.sh", "README.md", "LICENSE", "CHANGELOG.md", "PRIVACY.md")
BASE_PATH = ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin", "/usr/sbin", "/sbin"]


def version_of(root: Path) -> str:
    for folder in (".codex-plugin", ".claude-plugin"):
        try:
            manifest = json.loads((root / folder / "plugin.json").read_text(encoding="utf-8"))
            if isinstance(manifest, dict) and manifest.get("name") == "gleanings":
                return str(manifest.get("version") or "")
        except (OSError, ValueError):
            continue
    return ""


PLUGIN_CACHE = HOME / ".claude" / "plugins"


def from_plugin() -> bool:
    """Running from a Claude Code plugin folder (it changes with every update; the old one is removed)."""
    return PLUGIN_CACHE.resolve() in REPO.parents or bool(os.environ.get("CLAUDE_PLUGIN_ROOT"))


def from_codex_plugin() -> bool:
    return (REPO / ".codex-plugin" / "plugin.json").is_file() and not (REPO / ".claude-plugin" / "plugin.json").exists()


def in_place() -> bool:
    """Run from where it is: a git checkout (development) that is not a plugin folder, or the installed copy."""
    return REPO == APP.resolve() or ((REPO / ".git").exists() and not from_plugin())


def copy_app():
    """Copy the product files into APP, replacing an older copy as a whole (a half-copied app is never used).
    Refuses a folder that is not an earlier copy (a symlink, or a folder without Gleanings' plugin.json)."""
    if APP.is_symlink() or (APP.exists() and not version_of(APP)):
        sys.exit(f"error: {APP} exists and is not a Gleanings copy; move it away (nothing was changed)")
    new, old = APP.with_name(APP.name + ".new"), APP.with_name(APP.name + ".old")
    shutil.rmtree(new, ignore_errors=True)
    new.mkdir(parents=True)
    for name in APP_FILES:
        src = REPO / name
        if src.is_dir():
            shutil.copytree(src, new / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        elif src.is_file():
            shutil.copy2(src, new / name)
    shutil.rmtree(old, ignore_errors=True)
    if APP.exists():
        APP.rename(old)
    new.rename(APP)
    shutil.rmtree(old, ignore_errors=True)


def say(msg: str = ""):
    print(msg, flush=True)


def launchctl() -> str:
    return os.environ.get("LAUNCHCTL") or "/bin/launchctl"


def domain() -> str:
    return f"gui/{os.getuid()}"


def read_json(p: Path) -> dict:
    if not p.exists():
        return {}
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"error: {p} is not valid JSON ({e}); fix or move it, then run again. Nothing was changed.")
    if not isinstance(d, dict):
        sys.exit(f"error: {p} is not a JSON object; fix or move it, then run again. Nothing was changed.")
    return d


def write_json(p: Path, d: dict):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(p)


def mkdirs(p: Path, created: list[str]):
    """mkdir -p, remembering every folder this created (uninstall removes them again if they are empty)."""
    missing = []
    q = p
    while not q.exists():
        missing.append(q)
        q = q.parent
    for d in reversed(missing):
        d.mkdir()
        created.append(str(d))


def find_claude() -> str | None:
    """Absolute path of the `claude` CLI. It is often not on a login PATH (~/.local/bin), and launchd has none."""
    cands = [os.environ.get("CLAUDE_BIN"), shutil.which("claude"), str(HOME / ".local" / "bin" / "claude"),
             "/opt/homebrew/bin/claude", "/usr/local/bin/claude"]
    for c in cands:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return os.path.abspath(c)
    return None


def find_codex() -> str | None:
    """Absolute path of the `codex` CLI (launchd has no PATH of its own). $CODEX_BIN, when set, is the only place
    looked at (tests)."""
    cands = [os.environ["CODEX_BIN"]] if "CODEX_BIN" in os.environ else \
        [shutil.which("codex"), "/opt/homebrew/bin/codex", "/usr/local/bin/codex"]
    for c in cands:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return os.path.abspath(c)
    return None


def present_agents() -> list[str]:
    found = []
    if find_claude() or (HOME / ".claude").is_dir():
        found.append("claude")
    if find_codex() or (HOME / ".codex").is_dir():
        found.append("codex")
    return found


def parse_agents(s: str | None) -> list[str]:
    if s is None:
        return present_agents()
    names = [a.strip().lower() for a in s.split(",") if a.strip()]
    if "cursor" in names:   # no longer supported: an old GLEANINGS_AGENTS / command line still works
        say("  note: Cursor is no longer supported; skipped")
        names = [a for a in names if a != "cursor"]
    if names in (["none"], []):
        return []
    bad = [a for a in names if a not in AGENTS]
    if bad:
        sys.exit(f"error: unknown agent(s) {', '.join(bad)} (known: {', '.join(AGENTS)}, none)")
    return [a for a in AGENTS if a in names]


def skill_dirs() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def points_into_repo(link: Path) -> bool:
    if not link.is_symlink():
        return False
    target = Path(os.path.realpath(link))
    return target == REPO or REPO in target.parents


def plist_path_env(python: str, claude: str | None, git: str | None, codex: str | None = None) -> str:
    dirs = [str(Path(python).parent)]
    for cli in (claude, codex):
        if cli:
            dirs.append(str(Path(cli).parent))
    if git:
        dirs.append(str(Path(git).parent))
    out = []
    for d in dirs + BASE_PATH:
        if d not in out:
            out.append(d)
    return ":".join(out)


def render_plist(python: str, vault: Path, path_env: str) -> str:
    text = PLIST_TEMPLATE.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->\n?", "", text, count=1, flags=re.S)   # the template's own note
    text = text.replace("<plist", f"<!-- Written by {REPO / 'install.sh'}; removed by uninstall.sh. -->\n<plist", 1)
    for key, val in {"__PYTHON__": python, "__SCRIPT__": str(SCRIPT), "__VAULT__": str(vault),
                     "__PATH__": path_env, "__LOGDIR__": str(LOG_DIR)}.items():
        text = text.replace(key, escape(val))
    return text


# ---------------------------------------------------------------- install

def ask(question: str, default: str = "") -> str:
    """One question in Terminal; Enter = default. EOF (no terminal after all) = default."""
    try:
        ans = input(f"{question} " + (f"[{default}] " if default else ""))
    except EOFError:
        ans = ""
    return ans.strip() or default


def yes(question: str, default: bool = True) -> bool:
    return ask(question, "Y/n" if default else "y/N").lower() in (("y", "yes", "y/n") if default else ("y", "yes"))


def gleanings(python: str, *args, interactive: bool = False) -> subprocess.CompletedProcess:
    """Run gleanings.py; interactive: keep this terminal (the key is typed there, hidden)."""
    if interactive:
        return subprocess.run([python, str(SCRIPT), *args])
    return subprocess.run([python, str(SCRIPT), *args], capture_output=True, text=True)


def terminal_build(python: str, vault: Path, no_launchd: bool):
    """The third question in Terminal: build the vault from past conversations now? The scope is confirmed here; the
    reading and the proposal run in the background, and the proposal is confirmed later in a conversation."""
    say("")
    if (vault / ".gleanings" / "init" / "job.json").exists():   # a build was already started: not asked again
        say("A first build from your past conversations already exists; ask your agent \"how is the build going\".")
        return
    if not yes("Build the vault from your past conversations now? It reads them in the background and asks you to "
               "confirm a proposal of pages before it writes them.", default=False):
        say("Later: tell your agent \"build my KB from my history\".")
        return
    r = gleanings(python, "--vault", str(vault), "sessions", "--since", "6m")
    summary = [l[1:].strip() for l in r.stdout.splitlines() if l.startswith("#")]
    first = sorted(l.split("\t")[1] for l in r.stdout.splitlines() if l.count("\t") >= 2)
    say("Found, in the last 6 months: " + "; ".join(summary[1:] or ["no conversations"]) +
        (f" (oldest from {first[0]})" if first else ""))
    if not first or not yes("Start?", default=True):
        say("Not started. Later: tell your agent \"build my KB from my history\".")
        return
    r = gleanings(python, "--vault", str(vault), "init-job", "start", "--since", "6m")
    say(r.stdout.strip().splitlines()[0] if r.returncode == 0 and r.stdout.strip() else
        f"Could not start: {(r.stderr or r.stdout).strip()[-300:]}")
    if no_launchd:
        say("The build runs in the background job, which is not installed (--no-launchd): run install.sh without it.")
    else:
        say("When the proposal is ready you get a notification; then tell your agent \"show the build proposal\".")


def terminal_setup(python: str) -> bool:
    """The rest of the first setup, asked in Terminal: which account runs the background model, and its caps."""
    default = "1" if find_claude() or not find_codex() else "2"
    say("")
    say("Which account runs the background model calls?")
    say("  1) your Claude Code login: your plan's quota; pauses at 95% and continues after the reset" +
        (" (default)" if default == "1" else ""))
    say("  2) your Codex login: your ChatGPT plan's quota; pauses at 95% and continues after the reset" +
        (" (default)" if default == "2" else ""))
    say("  3) your own Anthropic API key: pay per use, with a daily cap; kept in your Mac's Keychain")
    choice = ask(">", default)
    if choice == "1" and default == "1" and find_claude():   # the default already: nothing to write
        return True
    if choice in ("1", "2"):
        r = gleanings(python, "setup", "backend", "codex" if choice == "2" else "login")
        if r.returncode != 0:
            say(f"  not changed: {(r.stderr or r.stdout).strip()}")
        return r.returncode == 0
    if choice != "3":
        return False
    if gleanings(python, "setup", "key", interactive=True).returncode != 0:
        say("No key saved. Automatic sync stays off. Later: tell your agent \"use my API key\".")
        return False
    for flag, label, default in (("--daily", "Daily spending cap in USD", "20"),
                                 ("--init", "Spending cap for the first build from past "
                                            "conversations, USD", "50")):
        v = ask(f"{label}:", default)
        if v != default:
            r = gleanings(python, "setup", "caps", flag, v)
            if r.returncode != 0:
                say(f"  not changed ({(r.stderr or r.stdout).strip()}); kept {default}")
    return True


def cmd_install(a):
    python = os.path.abspath(a.python or sys.executable)
    if not in_place():   # a download or a plugin folder: install the copy in APP, from there
        copy_app()
        extra = ["--plugin"] if from_plugin() and "--plugin" not in sys.argv else []
        if from_codex_plugin() and "--codex-plugin" not in sys.argv:
            extra.append("--codex-plugin")
        os.execv(python, [python, str(APP / "scripts" / "install.py"), *sys.argv[1:], *extra])
    git = shutil.which("git")
    if not git:
        sys.exit("error: git not found on PATH (the vault is a git repository)")
    old_manifest = read_json(MANIFEST)
    cfg_existed = CONFIG.exists()
    cfg = read_json(CONFIG)
    # questions only when a person runs this in Terminal; an agent (no terminal) gets none, and on a new install
    # the background sync stays off until the setup conversation (the gleanings-setup skill) turns it on
    asking = sys.stdin.isatty() and not a.no_questions
    vault_given = a.vault or os.environ.get("GLEANINGS_VAULT") or cfg.get("vault")
    if asking and not vault_given:
        say("Setting up Gleanings: three questions; Enter takes the default.")
        a.vault = ask("Where should the vault (your Markdown knowledge base) go?", str(HOME / "Gleanings"))
    auto_sync = None   # unchanged
    if "auto_sync" not in cfg and not cfg.get("kb_py"):   # a new install (an earlier one wrote kb_py)
        auto_sync = yes("Archive original conversations locally and sync their knowledge into the vault in the background (after 30 idle minutes, using your selected AI model service)?", default=False) \
            if asking else False
    vault_arg = a.vault or os.environ.get("GLEANINGS_VAULT") or cfg.get("vault") or str(HOME / "Gleanings")
    vault = Path(os.path.abspath(os.path.expanduser(vault_arg)))
    agents = parse_agents(a.agents if a.agents is not None else os.environ.get("GLEANINGS_AGENTS"))
    if a.plugin:   # Claude Code has the skills from the plugin: a link too would show each skill twice
        agents = [x for x in agents if x != "claude"]
    if a.codex_plugin:
        agents = [x for x in agents if x != "codex"]
    no_launchd = a.no_launchd or os.environ.get("GLEANINGS_NO_LAUNCHD") == "1" or sys.platform != "darwin"

    created_dirs: list[str] = []
    done: list[str] = []
    kept: list[str] = []
    warnings: list[str] = []
    # what install has done so far: saved after every step and on any exit (finally), so uninstall can undo a
    # partial install too (a failed `gleanings.py init`, a foreign plist, an interrupted run)
    rec = {"vault_created": False, "keys_added": dict(old_manifest.get("config_keys_added") or {}),
           "links": list(old_manifest.get("symlinks") or []), "plist_written": bool(old_manifest.get("plist"))}

    def save_manifest():
        if not (old_manifest or created_dirs or rec["keys_added"] or rec["links"] or rec["plist_written"]
                or rec["vault_created"]):
            return   # nothing done: leave no record
        mkdirs(CONFIG_DIR, created_dirs)
        write_json(MANIFEST, {
            "repo": str(REPO),
            "vault": str(vault),
            "vault_created_by_install": bool(old_manifest.get("vault_created_by_install") or rec["vault_created"]),
            "config_created": bool(old_manifest.get("config_created") or (not cfg_existed and CONFIG.exists())),
            "config_keys_added": rec["keys_added"],
            "symlinks": rec["links"],
            "plist": str(PLIST) if rec["plist_written"] else None,
            "dirs_created": list(dict.fromkeys((old_manifest.get("dirs_created") or []) + created_dirs)),
        })

    try:
        install_steps(python, git, cfg, vault, agents, no_launchd, rec, save_manifest, created_dirs, done, kept,
                      warnings, False if auto_sync is not None else None)
    finally:
        save_manifest()

    say("Gleanings installed.")
    say(f"  agents: {', '.join(agents) or 'none'}")
    for d in done:
        say(f"  + {d}")
    for k in kept:
        say(f"  = {k}")
    for w in warnings:
        say(f"  ! {w}")
    say(f"  record of what was installed: {MANIFEST}")
    say("")
    say(f"Undo: {REPO / 'uninstall.sh'}  (removes the links, the launchd job and the config keys it added; "
        "never the vault)")
    say("")
    if auto_sync is not None and not find_claude() and find_codex():   # a new install on a Codex-only machine
        r = subprocess.run([python, str(SCRIPT), "setup", "backend", "codex"], capture_output=True, text=True,
                           env=dict(os.environ, PATH=f"{Path(find_codex()).parent}:{os.environ.get('PATH', '')}"))
        if r.returncode != 0:
            say(f"  ! could not set the background to your Codex login: {(r.stderr or r.stdout).strip()}")
    if asking and auto_sync and terminal_setup(python):
        r = gleanings(python, "setup", "sync", "on")
        if r.returncode != 0:
            say(f"  ! auto sync remains off: {(r.stderr or r.stdout).strip()}")
    r = gleanings(python, "setup", "show")
    if r.returncode == 0:
        say("Settings (change any of them later by telling your agent, e.g. \"turn off auto sync\", "
            "\"use my API key\", \"set the daily cap to 30\"):")
        for line in r.stdout.splitlines():
            say(f"  {line}")
        say("")
    if asking:
        terminal_build(python, vault, no_launchd)
    elif auto_sync is False:   # a new install without a terminal (an agent ran it): the setup comes next
        say("Next: the setup questions (background sync on or off, which account pays for the background model, "
            "building from past conversations) are asked in a conversation: tell your agent \"set up Gleanings\" "
            "(gleanings-setup skill), or run install.sh again in Terminal.")
    say("")
    cleanup_reminder()


def install_steps(python, git, cfg, vault, agents, no_launchd, rec, save_manifest, created_dirs, done, kept, warnings,
                  auto_sync=None):
    # 1. vault
    if (vault / "AGENTS.md").exists() and (vault / ".git").exists():
        kept.append(f"vault {vault} (already there; not touched)")
    else:
        vault_created = rec["vault_created"] = not vault.exists()
        r = subprocess.run([python, str(SCRIPT), "init", str(vault)], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"error: gleanings.py init {vault} failed:\n{r.stdout}{r.stderr}")
        done.append(f"created vault {vault} (gleanings.py init)" if vault_created
                    else f"initialised vault in existing folder {vault} (gleanings.py init)")

    # 2. config: merge, never clobber other keys
    mkdirs(CONFIG_DIR, created_dirs)
    want = {"vault": str(vault), "kb_py": str(SCRIPT)}
    if auto_sync is not None:
        want["auto_sync"] = auto_sync
    keys_added = rec["keys_added"]
    changed = []
    for k, v in want.items():
        if k not in cfg:
            keys_added[k] = v
            changed.append(f"{k} = {v}")
        elif cfg[k] != v:
            changed.append(f"{k}: {cfg[k]} -> {v}")
            if k in keys_added:
                keys_added[k] = v
        cfg[k] = v
    write_json(CONFIG, cfg)
    save_manifest()
    others = sorted(set(cfg) - set(want))
    if changed:
        done.append(f"config {CONFIG}: " + "; ".join(changed) + (f" (kept other keys: {', '.join(others)})" if others else ""))
    else:
        kept.append(f"config {CONFIG} (already up to date)")

    # 3. skill links
    links = rec["links"]
    already = 0
    bases: dict[Path, list[str]] = {}
    for agent in agents:
        bases.setdefault(SKILL_DIRS[agent], []).append(agent)
    for base, names in bases.items():
        agent = "+".join(names)
        mkdirs(base, created_dirs)
        for s in skill_dirs():
            link = base / s.name
            if link.is_symlink() and os.path.realpath(link) == str(s.resolve()):
                if str(link) not in links:
                    links.append(str(link))
                already += 1
                continue
            if link.is_symlink() and points_into_repo(link):
                link.unlink()   # stale link into this repo (e.g. a renamed skill): replace it
            elif link.exists() or link.is_symlink():
                warnings.append(f"{link} exists and is not a link to this repo; left as it is ({agent} keeps that one)")
                continue
            link.symlink_to(s.resolve(), target_is_directory=True)
            if str(link) not in links:
                links.append(str(link))
            save_manifest()
            done.append(f"linked {link} -> {s.resolve()}  [{agent}]")
    if already:
        kept.append(f"{already} skill link(s) already in place")
    if not agents:
        warnings.append("no agent selected or found: no skill links made (use --agents claude,codex)")

    # 4. launchd
    claude, codex = find_claude(), find_codex()
    if not claude and not codex:
        warnings.append("neither the `claude` nor the `codex` CLI was found (looked at $CLAUDE_BIN, PATH, ~/.local/bin, "
                        "/opt/homebrew/bin, /usr/local/bin): the background sync needs one; install it and run "
                        "install.sh again")
    plist_written = rec["plist_written"]
    if no_launchd:
        kept.append("launchd job: skipped (--no-launchd)")
    else:
        mkdirs(PLIST.parent, created_dirs)
        mkdirs(LOG_DIR, created_dirs)
        path_env = plist_path_env(python, claude, git, codex)
        text = render_plist(python, vault, path_env)
        if PLIST.exists() and not plist_written and LABEL not in PLIST.read_text(encoding="utf-8", errors="replace"):
            sys.exit(f"error: {PLIST} exists and is not ours; not overwritten")
        PLIST.write_text(text, encoding="utf-8")
        plist_written = rec["plist_written"] = True
        save_manifest()
        lc = launchctl()
        subprocess.run([lc, "bootout", f"{domain()}/{LABEL}"], capture_output=True)   # not loaded yet: fine
        r = subprocess.run([lc, "bootstrap", domain(), str(PLIST)], capture_output=True, text=True)
        if r.returncode != 0:
            warnings.append(f"launchctl bootstrap failed ({r.returncode}): {(r.stderr or r.stdout).strip()}")
        done.append(f"wrote {PLIST} (python {python}, PATH {path_env}) and loaded it with {lc} bootstrap {domain()}; "
                    f"runs `gleanings.py sweep --run` every 15 min, log {LOG}")



def cleanup_reminder():
    settings = HOME / ".claude" / "settings.json"
    cur = None
    try:
        cur = json.loads(settings.read_text(encoding="utf-8")).get("cleanupPeriodDays")
    except (OSError, json.JSONDecodeError, AttributeError):
        pass
    if isinstance(cur, int) and cur >= 365:
        say(f"Claude Code keeps local conversations {cur} days (cleanupPeriodDays in {settings}): fine.")
        return
    say(f"Reminder: Claude Code deletes local conversations after cleanupPeriodDays days "
        f"(now: {cur if cur is not None else 'not set, default 30'}). gleanings-init and gleanings-sync read them;")
    say(f"  to keep a year of history, set \"cleanupPeriodDays\": 365 in {settings} yourself. install.sh does not change it.")


# ---------------------------------------------------------------- uninstall

def rm_empty_dirs(dirs: list[str], removed: list[str], kept: list[str]):
    for d in sorted(dirs, key=lambda x: -len(Path(x).parts)):   # deepest first
        p = Path(d)
        if not p.is_dir() or p.is_symlink():
            continue
        try:
            p.rmdir()
            removed.append(f"empty folder {p}")
        except OSError:
            kept.append(f"folder {p} (not empty)")


def cmd_uninstall(a):
    m0 = read_json(MANIFEST)
    other = Path(m0.get("repo") or "")
    if m0.get("repo") and other.resolve() != REPO and (other / "scripts" / "install.py").is_file():
        os.execv(sys.executable, [sys.executable, str(other / "scripts" / "install.py"), *sys.argv[1:]])
    _uninstall(a)


def _uninstall(a):
    m = read_json(MANIFEST)
    removed: list[str] = []
    kept: list[str] = []
    if not m:
        say(f"No install record at {MANIFEST}; removing only links into {REPO} and the launchd job if it is ours.")

    # skill links: only those that point into this repo
    cands = set(m.get("symlinks") or [])
    for base in set(SKILL_DIRS.values()):
        if base.is_dir():
            cands.update(str(p) for p in base.iterdir() if p.is_symlink())
    for c in sorted(cands):
        p = Path(c)
        if points_into_repo(p):
            p.unlink()
            removed.append(f"link {p}")
        elif c in (m.get("symlinks") or []) and (p.exists() or p.is_symlink()):
            kept.append(f"{p} (no longer a link into this repo)")

    # launchd job
    plist = Path(m["plist"]) if m.get("plist") else PLIST
    if plist.exists() and LABEL in plist.read_text(encoding="utf-8", errors="replace") and escape(str(SCRIPT)) in plist.read_text(
            encoding="utf-8", errors="replace"):
        if a.no_launchd or sys.platform != "darwin":
            kept.append(f"did not run launchctl bootout (--no-launchd); the job stays loaded until you log out")
        else:
            r = subprocess.run([launchctl(), "bootout", f"{domain()}/{LABEL}"], capture_output=True, text=True)
            removed.append(f"launchd job {LABEL} ({launchctl()} bootout {domain()}/{LABEL}"
                           + (")" if r.returncode == 0 else f": not loaded, exit {r.returncode})"))
        plist.unlink()
        removed.append(f"{plist}")
        if LOG.exists():
            LOG.unlink()
            removed.append(f"log {LOG}")
    elif plist.exists():
        kept.append(f"{plist} (does not run this repo's gleanings.py; not ours)")

    # the API key in the Keychain and the spending record: Gleanings' own, nothing else uses them
    if sys.platform == "darwin":
        r = subprocess.run([sys.executable, str(SCRIPT), "setup", "key", "--forget"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.startswith("API key deleted"):
            removed.append("the Anthropic API key saved in the Keychain")
    spend = CONFIG_DIR / "spend.json"
    if spend.exists():
        spend.unlink()
        removed.append(f"{spend}")

    # config: the settings chosen in the setup, then the keys install added (only while they still hold the value
    # install wrote)
    vault = m.get("vault")
    if CONFIG.exists():
        cfg = read_json(CONFIG)
        for k in SETUP_KEYS:
            if k in cfg:
                del cfg[k]
                removed.append(f"config key {k} (a setting)")
        for k, v in (m.get("config_keys_added") or {}).items():
            if cfg.get(k) == v:
                del cfg[k]
                removed.append(f"config key {k}")
            elif k in cfg:
                kept.append(f"config key {k} (changed since install)")
        if not cfg and m.get("config_created"):
            CONFIG.unlink()
            removed.append(f"{CONFIG}")
        else:
            write_json(CONFIG, cfg)
            if cfg:
                kept.append(f"{CONFIG} with keys {', '.join(sorted(cfg))} (not added by install, or changed)")
    if MANIFEST.exists():
        MANIFEST.unlink()
        removed.append(f"{MANIFEST}")
    rm_empty_dirs(m.get("dirs_created") or [], removed, kept)

    if REPO == APP.resolve() and APP.exists() and not APP.is_symlink():   # installed as a copy: it goes too
        shutil.rmtree(APP, ignore_errors=True)
        (kept if APP.exists() else removed).append(f"the installed copy {APP}" + (" (could not delete)" if APP.exists() else ""))
    say("Gleanings uninstalled.")
    for r in removed:
        say(f"  - removed {r}")
    for k in kept:
        say(f"  = kept {k}")
    say(f"  = kept the vault {vault or '(location not recorded)'}: uninstall never deletes it. "
        "Delete it yourself if you no longer want it.")


def cmd_plugin_check(a):
    """Run by the plugin at each session start (hooks/hooks.json). Never fails, prints only when the agent should
    know something: not set up yet → a hint; set up from the plugin's copy and the plugin was updated → refresh the
    copy quietly (settings untouched)."""
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}
        if not isinstance(cfg, dict) or not cfg.get("kb_py"):
            say("Gleanings is installed as a plugin but not set up yet. When the user asks for any Gleanings feature, "
                "first use the gleanings-setup skill (it installs and asks three short questions).")
            return
        kb = Path(cfg["kb_py"]).resolve()
        if not in_place() and APP.resolve() in kb.parents and version_of(REPO) != version_of(APP):
            lock = Path(cfg.get("vault") or "") / ".gleanings" / "sweep.lock"
            if cfg.get("vault") and lock.exists() and time.time() - lock.stat().st_mtime < 4200:
                return   # the background is running from the copy: the next session refreshes it
            copy_app()
            # new or renamed skills: the links for Codex again (settings untouched)
            subprocess.run([sys.executable, str(APP / "scripts" / "install.py"), "install", "--no-questions",
                            "--plugin", "--no-launchd"], capture_output=True, timeout=120)
    except Exception:   # a session must never fail because of this check
        return


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("install")
    s.add_argument("--vault", help="vault folder (default: $GLEANINGS_VAULT, else config, else ~/Gleanings)")
    s.add_argument("--agents", help="comma list of claude,codex or none (default: $GLEANINGS_AGENTS, "
                                    "else the agents found on this machine)")
    s.add_argument("--no-launchd", action="store_true", help="do not install or load the launchd job")
    s.add_argument("--python", help="python3 for the launchd job (default: this interpreter)")
    s.add_argument("--no-questions", action="store_true", help="ask nothing, even in Terminal (scripts)")
    s.add_argument("--plugin", action="store_true", help="installed as a Claude Code plugin: no skill links for "
                   "Claude Code (the plugin has them), links for Codex when present")
    s.add_argument("--codex-plugin", action="store_true", help="installed as a Codex plugin: no duplicate Codex skill links")
    s.set_defaults(fn=cmd_install)
    sub.add_parser("plugin-check").set_defaults(fn=cmd_plugin_check)
    s = sub.add_parser("uninstall")
    s.add_argument("--no-launchd", action="store_true", help="do not run launchctl bootout (still removes the plist)")
    s.set_defaults(fn=cmd_uninstall)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
