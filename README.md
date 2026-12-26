<p align="center"><img src="docs/agentkit.svg" width="420" alt="AgentKit"></p>

# AgentKit

[![Tests](https://github.com/No-AGI/AgentKit/actions/workflows/tests.yml/badge.svg)](https://github.com/No-AGI/AgentKit/actions/workflows/tests.yml)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)

Give an IDE assistant and a terminal agent the same task boundary. AgentKit validates a JSON task card, checks proposed writes, and installs project instructions only when you explicitly ask it to. Python 3.11+. The core works offline with no runtime dependencies.

[Русское руководство](docs/ru.md) · [Profiles and recovery](docs/setup.md) · [Integration guide](docs/integration.md) · [Security model](SECURITY.md)

## Choose a version

[Download the latest release](https://github.com/No-AGI/AgentKit/releases/latest) for the stable CLI and release documentation. The main branch adds the onboarding wizard, English and Russian CLI prompts, and project diagnostics. These additions are not in the v0.2.0 wheel; see the [release notes](CHANGELOG.md) for the 0.3.0 changes.

## Quick start

In a dedicated virtual environment, from the repository root:

~~~sh
python -m pip install .
agentkit doctor
agentkit validate examples/review.json
agentkit render examples/review.json --adapter codex
~~~

Without installation, replace `agentkit` with `python -m agentkit_portable`. The distribution name and earlier CLI alias are `agentkit-portable`. AgentKit is distributed through GitHub Releases; there is no PyPI package, and no package registry download is required for the source CLI.

## Try a reversible installation

Choose a disposable directory outside this checkout. Preview the target first.

~~~sh
mkdir ../agentkit-demo
agentkit install ../agentkit-demo --adapter codex
agentkit install ../agentkit-demo --interactive
agentkit rollback ../agentkit-demo --adapter codex
~~~

Choose codex in the interactive prompt and type APPLY to confirm. Rollback also previews by default. Add `--apply` to restore the previous managed file; rolling back the initial installation moves the file into quarantine. Existing files are never adopted automatically. Use the same adapter when updating or rolling back.

## Guided setup

The main branch (0.3.0) adds a guided setup wizard:

~~~sh
agentkit doctor --project ../agentkit-demo
agentkit --lang ru init ../agentkit-demo
~~~

The wizard lists detected commands and existing rules without printing rule contents. Choose an adapter and review the preview. Only typing APPLY writes a file. Use --lang en for English. Machine-readable status codes keep their original names.

## What is allowed?

~~~sh
agentkit permit examples/edit.json docs/guide.md
agentkit permit examples/edit.json docs/private/data
~~~

Example session:

~~~text
$ agentkit permit examples/edit.json docs/guide.md
{"permitted": true}
$ agentkit permit examples/edit.json docs/private/data
{"permitted": false}
~~~

The second command prints `{"permitted": false}` and exits with code 4. A task card describes intent. The host still needs to enforce permissions and resolve real paths.

| Command | Purpose |
| --- | --- |
| init | Walk through project setup in a terminal |
| doctor | Detect CLI tools on PATH and common desktop installations without launching them |
| profile | Show effective user, machine and project settings |
| install, update, rollback | Preview or apply one project rules file |
| rules, render | Print instructions for a generic client, Codex, Claude Code, Gemini CLI, Cursor or OpenCode |
| validate, permit, audit | Validate a card, check a relative write or emit a minimal decision record |
| plan, check | Check permission or availability for a named secret without printing its value |

Use `-` for a JSON card on stdin. The maximum input size per JSON file is 64 KiB. Exit codes: 0 success, 2 invalid input, missing file or conflict, 3 missing secret entry, 4 denied, 5 backend unavailable.

## Contributing

Run `python -B -m unittest discover -s tests -v` and `python -m ruff check .`. See [contributing](CONTRIBUTING.md), [code of conduct](CODE_OF_CONDUCT.md) and [release notes](CHANGELOG.md). Licensed under [Apache-2.0](LICENSE).
