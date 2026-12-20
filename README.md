# AgentKit Portable

**One task card for IDE and CLI assistants.** Validate the scope of a change, render instructions, and check a proposed write before an agent starts. Python 3.11 or newer. The core works offline with the standard library.

[Русское руководство](docs/ru.md) · [Integration guide](docs/integration.md) · [Security model](SECURITY.md)

## Try it in a checkout

~~~sh
python -m agentkit_portable validate examples/review.json
python -m agentkit_portable render examples/review.json --adapter codex
python -m agentkit_portable permit examples/edit.json docs/guide.md
python -m agentkit_portable permit examples/edit.json docs/private/data
~~~

The last command returns `{"permitted": false}` and exit code 4. Exclusions override the write list. The edit example requires an owner, checks, a journal location and a recovery plan.

To install into a dedicated virtual environment, run `python -m pip install .` from the project directory. The installed command is `agentkit-portable`. No package registry release is required.

## Commands

| Command | Result |
| --- | --- |
| `rules` | Print base instructions |
| `validate CARD` | Check fields, types and scope |
| `render CARD --adapter NAME` | Print a task-specific Markdown document |
| `permit CARD PATH` | Evaluate one relative write path |
| `audit CARD` | Emit a timestamp and card digest, omitting task text |
| `plan POLICY PROJECT ROLE LABEL` | Evaluate a status permission without opening a store |
| `check POLICY PROJECT ROLE LABEL` | Check a permitted native entry without printing its value |

Use `-` for JSON on stdin. The maximum input size is 64 KiB. Exit codes are 0 for success, 2 for invalid input, 3 for missing, 4 for denied and 5 for unavailable.

## Scope

All adapters share a Markdown body. Cursor also gets an MDC header. The host chooses how to load the result. No editor configuration is installed. No client is launched. The only possible system-store lookup is an explicit, permitted `check`.

A valid card is not an authorization. The host must enforce isolation, resolve links and verify the actual target before acting. A read-only card never permits writes. Treat rendered text as sensitive if the input is sensitive.

## Development

~~~sh
python -B -m unittest discover -s tests -v
~~~

See [contributing](CONTRIBUTING.md) and [release notes](CHANGELOG.md). This is a local release candidate. No redistribution license has been selected.
