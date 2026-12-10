# repo (other people's open-source project, repo-first)

## Reading order

1. README (and README in other languages), docs folder.
2. File tree (`git ls-tree` / GitHub API tree) — identify the core modules.
3. Core modules: entry points, agent loop, memory, tools.
4. Config and model calls: which models at which step, how keys/providers are configured.
5. Releases / tags / install scripts / package manifests.
6. Repo metadata: license, stars, last commit date, contributors, open issues on the core feature.

Clone only into a temporary directory if needed; never execute repo code.

Use `curl https://api.github.com/repos/<owner>/<name>` and `/git/trees/<branch>?recursive=1` when `gh` is unavailable.

## Template

```markdown
# <Name>
> <summary>

| | |
|---|---|
| Repo | link · license · stars (date) · last commit · latest release |
| Maintainers | … |
| Code read | which files / modules were actually read, which were not; whether it was run (by default not) |

## Architecture
## Agent loop & tools
## Memory
## Models
## Data ingestion
## Evaluation
## Release & install
## Run locally
## Open source
## Limitations
## Topic & similar entries
## For us
## Changelog
```

- **Architecture**: modules and how they relate; a small table if > 3 modules.
- **Agent loop & tools**: framework / harness; loop structure (single node looping? graph? multi-agent?); tool list.
- **Memory**: extraction unit (memory units / entities / topics); storage (raw text, full-text index, vectors, graph); recall (keyword / semantic, rerank, query rewrite, granularity returned).
- **Models**: model per step; how provided (user API key / hosted / local).
- **Data ingestion**: connectors, sync schedule, behavior when the machine sleeps.
- **Evaluation**: benchmarks used and how they are run; "none" if none.
- **Run locally**: steps and required accounts as documented (README / docs); state that it was not actually run.
- **Open source**: what the repo contains vs. what is referenced but not released (hosted services, weights, data, closed components).
- **Limitations**: concrete gaps — missing features, open issues on core features (with issue links), maintenance risk (single maintainer, stale).
- The `Code read` row is required.
- Sections that do not apply (e.g. no memory in a CLI tool) → one line `n/a: <reason>` (fixed words). Do not delete headings.
- Each statement cites the file: `(src/agent/loop.py)`, `(README)`.
