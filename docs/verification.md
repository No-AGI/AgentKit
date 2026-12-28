# AgentKit 0.3.1 · local verification

This report covers a Windows checkout running CPython 3.13.15. The [client lab](client-lab.md) separates client observations from CLI checks.

## Decisions on the bundled examples

| Input | Actual response | Interpretation |
| --- | --- | --- |
| Validate [edit.json](../examples/edit.json) | `valid=true, write=true` | This card requests write access |
| Permit `docs/guide.md` | `true` | Within scope |
| Permit `docs/private/notes.md` | `false` | Excluded even though its parent is allowed |
| Permit `src/main.py` | `false` | Outside the allow list |
| Plan a status query as operator using [policy.json](../examples/policy.json) | `allowed` | The sample policy permits a query |
| Plan the same query as reviewer | `denied` | The role lacks that permission |

The last two checks used `plan`. They did not read an operating system credential store, authenticate a caller or contact a provider. The [integration guide](integration.md) includes both commands.

## Regression suite

All 34 tests passed locally with zero skips. Run `python -B -m unittest discover -s tests -v` from the source root. The Windows account lacked symbolic link privileges. The installer test therefore used a real directory junction and verified that the destination remained empty. This required a local test environment that allows junction creation.

The [previous CI run](https://github.com/No-AGI/AgentKit/actions/runs/52254927851) covered commit `6b80a91` on Ubuntu, macOS and Windows with Python 3.11 and 3.13. See [GitHub Actions](https://github.com/No-AGI/AgentKit/actions/workflows/tests.yml) for subsequent runs.

## Disposable project

The [walkthrough](demos.md) used the real CLI and an isolated home directory. A preview created no Cursor rule. Applying the change created one, then an update with identical settings left it untouched. After a manual edit, rollback returned exit code 2 and preserved the edited bytes. Restoring the managed content allowed rollback and a byte-identical reinstall. The diagnostic probes used separate directories for a missing import and parallel rules.

## Earlier pilot

An earlier Windows pilot used the published 0.2.0 wheel on a separate 3D application project. The installer refused to overwrite an existing AGENTS.md. A Cursor rule was installed, rolled back and installed again with identical bytes. Eight original root files retained their hashes. The pilot did not test loading the rule in a running IDE.

For a repeatable, isolated exercise with the current source, follow the [five demos](demos.md). Use a trusted workspace and review the [limits of filesystem checks](../SECURITY.md) before applying changes to your own project.
