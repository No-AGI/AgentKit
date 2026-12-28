<p align="center"><img src="docs/agentkit-avatar.png" width="168" alt="AgentKit"></p>

# AgentKit

[![Tests](https://github.com/No-AGI/AgentKit/actions/workflows/tests.yml/badge.svg)](https://github.com/No-AGI/AgentKit/actions/workflows/tests.yml)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)

**Give your coding agents the same task and check where they may write.** AgentKit turns a JSON task card into instructions for your editor or terminal. Its offline CLI runs on Python 3.11+ with no runtime dependencies.

[Русское руководство](docs/ru.md) · [Profiles and recovery](docs/setup.md) · [Integration guide](docs/integration.md) · [Security model](SECURITY.md)

## Can the agent edit this file?

Imagine asking an agent to fix the setup guide. The [example card](examples/edit.json) allows edits under `docs` and excludes `docs/private`. Check the proposed path before handing a write to your host.

![AgentKit checks three proposed writes against the same documentation task](docs/demo.gif)

| Proposed write | Decision | Reason |
| --- | --- | --- |
| `docs/guide.md` | Allow | Inside the permitted folder |
| `docs/private/notes.md` | Deny | An exclusion takes priority |
| `src/main.py` | Deny | Outside the task |

**The host enforces access.** AgentKit checks path text. It cannot stop an editor from writing files on its own. See the [security model](SECURITY.md) before integrating it.

![How the task card, instructions and host checks fit together](docs/workflow.svg)

[Five reproducible demos](docs/demos.md) · [Client experiments](docs/client-lab.md) · [Verification report](docs/verification.md) · [Download a release](https://github.com/No-AGI/AgentKit/releases/latest)

## Quick start

Start from a source checkout or an extracted source archive. The examples live in the source tree. Run `python -B examples/demo.py` from its root for a self-contained tour in a temporary workspace.

To use the installed CLI, run these commands from the same directory in a dedicated virtual environment.

~~~sh
python -m pip install .
agentkit doctor
agentkit validate examples/review.json
agentkit render examples/review.json --adapter codex
~~~

Without installation, replace `agentkit` with `python -m agentkit_portable`. The distribution name and earlier CLI alias are `agentkit-portable`. AgentKit is distributed through GitHub Releases; there is no PyPI package, and no package registry download is required for the source CLI.

## Try a reversible installation

Use a new disposable subdirectory. Preview the target first. The installer rejects paths containing `..` components.

~~~sh
mkdir agentkit-demo
agentkit install agentkit-demo --adapter codex
agentkit install agentkit-demo --interactive
agentkit rollback agentkit-demo --adapter codex
~~~

Choose codex in the interactive prompt and type APPLY to confirm. Rollback also previews by default. Add `--apply` to restore the previous managed file; rolling back the initial installation moves the file into quarantine. Existing files are never adopted automatically. Use the same adapter when updating or rolling back.

## Guided setup

Inspect the demo directory and start the wizard in Russian.

~~~sh
agentkit doctor --project agentkit-demo
agentkit --lang ru init agentkit-demo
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
