# Profiles and recovery

Profiles are explicit JSON files. No user or project settings are loaded by discovery. A profile accepts an adapter and relative exclusions. Unrecognized fields, write grants and invalid paths fail validation.

~~~sh
agentkit profile --user-profile examples/user.json --machine-profile examples/machine.json --project-profile examples/project.json
agentkit permit examples/edit.json docs/drafts/intro.md --project-profile examples/project.json
~~~

The adapter takes the last specified value in user, machine, project, CLI order. Exclusions accumulate across all three layers and the task card. Apply the same flags to each command. A profile never supplies credentials or write permissions. A task card does not authorize an installation.

| Adapter | Managed file |
| --- | --- |
| generic, codex, opencode | AGENTS.md |
| claude | CLAUDE.md |
| gemini | GEMINI.md |
| cursor | .cursor/rules/agentkit.mdc |

The installer writes the shared policy and profile exclusions. Task text stays outside the permanent rule file. The adapter chooses a target, not a particular agent process. Run doctor to see tools found on PATH and selected common installation paths. It does not start clients, check authentication, or certify rule loading.

Install, update and rollback are previews unless you choose --interactive and confirm APPLY, or pass --apply. Manual changes and unknown files block replacement. To integrate with existing instructions use rules or render and review the result manually. Repeating an identical update is a no-op.

Each managed target has a separate local history under ~/.agentkit/history. The folder name is a digest of its absolute path. A prepare record precedes each write, followed by a done record. Updates save previous bytes by SHA-256. Rollback reverses the most recent completed operation; repeating it toggles that operation. Initial installation rolls back by moving the file beside its original path with a .disabled suffix. Retain the history directory and exclude quarantined files from commits. Empty parent directories may remain.

Stop if an active.lock or unfinished prepare record remains after an interruption. Check for active writers and compare the file with the recorded hashes. Back up the entire state before manual recovery. Never remove a lock during an active operation. Use trusted workspaces with no concurrent editors. Filesystem checks alone cannot stop a hostile process racing an update.

## Onboarding

AgentKit 0.3.0 adds a guided setup wizard. Run agentkit init with an optional existing project path. Without a path you will be prompted for one. The wizard needs a terminal. It lists commands and recognized rule files before asking for an adapter. Use --lang ru before the command for Russian help and prompts.

The doctor --project option checks known root files and .cursor/rules/agentkit.mdc only. An exact @AGENTS.md entry is classified as an import. A missing import target, a blocked path, or potential parallel rules produce warnings. The state existing-or-edited means that ownership could not be established. This is a structural check. It cannot determine whether two rules disagree semantically or which instructions an IDE loaded.
