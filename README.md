# orbit

`orbit` is a lightweight local coding agent for code repositories. It runs directly in the terminal: it first looks at the current workspace, then uses a set of constrained tools to read files, edit files, and run commands, and it saves session state in a local `.orbit/` directory.

It behaves more like a command-line assistant that can keep working inside a repo, not a pure chat window. You can use it for code debugging, test fixing, repo analysis, or to have it perform one-off engineering tasks in the current project.

## What it's good for

- Debugging test failures in a local repo
- Reading the current code structure and suggesting changes
- Iterating in small steps based on existing files, rather than guessing away from the repo
- Preserving context within a session, so you can continue from previous work

## Key features

- The package name is `orbit`
- The CLI command is `orbit`
- The module entry point is `python -m orbit`
- Sessions are saved in `.orbit/sessions/`
- Each run's artifacts are saved in `.orbit/runs/<run_id>/`
- Four kinds of model backends are supported:
  - Ollama
  - OpenAI-compatible Responses API
  - Anthropic-compatible Messages API
  - DeepSeek Anthropic-compatible API

## Screenshots

CLI help output:

![orbit help](assets/screenshots/orbit-help.png)

Startup screen:

![orbit start](assets/screenshots/orbit-start.png)

REPL built-in commands and session path:

![orbit repl](assets/screenshots/orbit-repl.png)

## Installation

Requires Python 3.10+.

If you use `uv`, install dependencies directly:

```bash
uv sync
```

If you already work inside your own Python environment, you can also install it in editable mode:

```bash
pip install -e .
```

## Quick start

Start interactive mode in the current repo. The default provider is DeepSeek:

```bash
uv run orbit
```

Specify a different working directory:

```bash
uv run orbit --cwd /path/to/repo
```

Run a one-off task directly:

```bash
uv run orbit "inspect the test failures and propose a fix"
```

If the package is already installed in the current environment, you can also start it like this:

```bash
python -m orbit
```

## Model backends

On startup, Orbit reads the `.env` in the project root. Put your real local keys in `.env`; the repo only keeps `.env.example`. The configuration priority is:

```text
explicit CLI arguments > ORBIT_* variables in .env > legacy environment variables > code defaults
```

The specific order for provider selection is:

```text
--provider > ORBIT_PROVIDER > code default deepseek
```

When neither `--provider` is passed nor `ORBIT_PROVIDER` is set, `deepseek` is used by default. This is the recommended configuration path: DeepSeek's Anthropic-compatible endpoint depends less on a local model environment than local Ollama, and carries one fewer default gateway assumption than OpenAI-compatible/Anthropic-compatible proxies. The other providers are still available: you can set `ORBIT_PROVIDER=openai`, `ORBIT_PROVIDER=anthropic`, or `ORBIT_PROVIDER=ollama` in `.env`, or explicitly pass `--provider openai`, `--provider anthropic`, or `--provider ollama`.

`.env` is loaded before building the provider client, and it overrides same-named environment variables in the current process. The model name and base URL can be temporarily overridden via `--model` and `--base-url`; the API key is only read from environment variables.

First-time local setup:

```bash
cp .env.example .env
```

Then fill in the provider key you want to use. `.env` is already ignored by `.gitignore`; do not commit real keys.

### Recommended configuration: DeepSeek

The minimal configuration only needs a key:

```bash
ORBIT_DEEPSEEK_API_KEY="your-api-key"
```

The default model and endpoint are:

```bash
ORBIT_DEEPSEEK_API_BASE="https://api.deepseek.com/anthropic"
ORBIT_DEEPSEEK_MODEL="deepseek-v4-pro"
```

So in the normal case, filling in only `ORBIT_DEEPSEEK_API_KEY` in `.env` is enough to start directly:

```bash
uv run orbit
```

If you need to temporarily switch model or proxy address, you don't have to edit `.env`; you can override directly:

```bash
uv run orbit --model deepseek-v4-pro --base-url https://api.deepseek.com/anthropic
```

DeepSeek currently uses the Anthropic-compatible Messages API, so the runtime reuses the Anthropic-compatible client; this only affects the HTTP protocol, not the CLI usage.

### Optional configuration: right.codes

right.codes has two optional provider paths in Orbit:

- `--provider openai`: uses the OpenAI-compatible `/responses`, with default base URL `https://www.right.codes/codex/v1` and default model `gpt-5.4`
- `--provider anthropic`: uses the Anthropic-compatible `/messages`, with default base URL `https://www.right.codes/claude/v1` and default model `claude-sonnet-4-6`

If right.codes gives you a single shared key, it's recommended to fill in only this one:

```bash
ORBIT_RIGHT_CODES_API_KEY="your-right-codes-key"
```

Then choose the provider as needed:

```bash
uv run orbit --provider openai
uv run orbit --provider anthropic
```

If you want to explicitly separate the keys for the two providers, you can configure them individually:

```bash
ORBIT_OPENAI_API_KEY="your-right-codes-key-for-codex"
ORBIT_ANTHROPIC_API_KEY="your-right-codes-key-for-claude"
```

Do not write shell-expansion forms like `ORBIT_OPENAI_API_KEY=$ORBIT_RIGHT_CODES_API_KEY` in `.env`; Orbit's `.env` parser only reads literals and does not expand variable references. Either write only `ORBIT_RIGHT_CODES_API_KEY`, or fill the key string into the provider-specific variables separately.

If a request to right.codes returns an "insufficient API key quota" error, it means the protocol and endpoint are already wired up, but the current key has no available quota; switch to a key with quota, or handle the quota in the right.codes dashboard.

Current provider environment variables:

| provider | base URL | API key | model |
| --- | --- | --- | --- |
| `deepseek` | `ORBIT_DEEPSEEK_API_BASE`, falls back to `DEEPSEEK_API_BASE`, default `https://api.deepseek.com/anthropic` | `ORBIT_DEEPSEEK_API_KEY`, falls back to `DEEPSEEK_API_KEY` | `ORBIT_DEEPSEEK_MODEL`, falls back to `DEEPSEEK_MODEL`, default `deepseek-v4-pro` |
| `openai` | `ORBIT_OPENAI_API_BASE`, falls back to `OPENAI_API_BASE`, default `https://www.right.codes/codex/v1` | `ORBIT_OPENAI_API_KEY`, falls back to `OPENAI_API_KEY`, `ORBIT_RIGHT_CODES_API_KEY`, `RIGHT_CODES_API_KEY`, `ORBIT_ANTHROPIC_API_KEY`, `ANTHROPIC_API_KEY` | `ORBIT_OPENAI_MODEL`, falls back to `OPENAI_MODEL`, default `gpt-5.4` |
| `anthropic` | `ORBIT_ANTHROPIC_API_BASE`, falls back to `ANTHROPIC_API_BASE`, default `https://www.right.codes/claude/v1` | `ORBIT_ANTHROPIC_API_KEY`, falls back to `ANTHROPIC_API_KEY`, `ORBIT_RIGHT_CODES_API_KEY`, `RIGHT_CODES_API_KEY`, `ORBIT_OPENAI_API_KEY`, `OPENAI_API_KEY` | `ORBIT_ANTHROPIC_MODEL`, falls back to `ANTHROPIC_MODEL`, default `claude-sonnet-4-6` |
| `ollama` | `--host`, default `http://127.0.0.1:11434` | not required | `--model`, default `qwen3.5:4b` |

If there are additional sensitive environment variables that need to be redacted from the trace/report, you can configure a comma-separated list of variable names via `ORBIT_SECRET_ENV_NAMES`, or repeatedly pass `--secret-env-name NAME` at startup.

### OpenAI-compatible interface

To switch to an OpenAI-compatible `/responses` service, explicitly pass `--provider openai`:

```bash
uv run orbit --provider openai
```

The default OpenAI-compatible interface uses right.codes's Codex endpoint:

```bash
ORBIT_OPENAI_API_BASE="https://www.right.codes/codex/v1"
ORBIT_RIGHT_CODES_API_KEY="your-right-codes-key"
ORBIT_OPENAI_MODEL="gpt-5.4"
```

You can also change it to another OpenAI-compatible service:

```bash
ORBIT_OPENAI_API_BASE="https://your-api.example/v1"
ORBIT_OPENAI_API_KEY="your-api-key"
ORBIT_OPENAI_MODEL="gpt-5.4"
```

### Anthropic-compatible interface

To switch to an Anthropic-compatible service, explicitly pass `--provider anthropic`:

```bash
uv run orbit --provider anthropic
```

The default Anthropic-compatible interface uses right.codes's Claude endpoint:

```bash
ORBIT_ANTHROPIC_API_BASE="https://www.right.codes/claude/v1"
ORBIT_RIGHT_CODES_API_KEY="your-right-codes-key"
ORBIT_ANTHROPIC_MODEL="claude-sonnet-4-6"
```

If your server reuses the same set of credentials across multiple compatible interfaces, `orbit` also supports falling back from `ORBIT_ANTHROPIC_API_KEY` to `ANTHROPIC_API_KEY`, `ORBIT_RIGHT_CODES_API_KEY`, `RIGHT_CODES_API_KEY`, `ORBIT_OPENAI_API_KEY`, or `OPENAI_API_KEY`.

### Ollama

To switch to local Ollama, explicitly pass `--provider ollama`:

```bash
ollama serve
ollama pull qwen3.5:4b
uv run orbit --provider ollama --model qwen3.5:4b
```

## Common interactive commands

- `/help`: view built-in commands
- `/memory`: view the distilled working memory
- `/session`: view the current session file path
- `/reset`: clear the current session state
- `/exit` or `/quit`: exit the REPL

## Safety and persistence

`orbit` does not open up all actions by default. High-risk operations like shell execution and file writes are controlled by the approval mode:

- `--approval ask`
- `--approval auto`
- `--approval never`

After each run finishes, these files are written under `.orbit/runs/<run_id>/`:

- `task_state.json`
- `trace.jsonl`
- `report.json`

By default this content is only stored locally and does not need to be committed with the repo.

## Development

Common local checks:

```bash
uv run pytest tests -q
uv run ruff check orbit tests scripts
```

The internal code is now split along lighter boundaries: `orbit/evaluation/` holds benchmarks and metrics, `orbit/providers/` holds model provider clients, and `orbit/features/` holds optional runtime capabilities. New code should use these package paths directly; the old `orbit.evaluator`, `orbit.metrics`, `orbit.models`, and `orbit.memory` imports are no longer kept as public entry points.
