# Local client loading check

This Windows experiment used generated project instructions and locally installed clients. The probes used disposable profiles with no real credentials. No model provider was contacted. The release archives exclude local test profiles and raw request data.

## Results

| Client | Local version / observation | Evidence level |
|---|---|---|
| Codex CLI | `0.180.0`. Rendered the `codex` adapter to a temporary project `AGENTS.md`, used an empty temporary `CODEX_HOME`, and inspected `codex debug prompt-input`. | Parsed the JSON. Each of the six numbered rule lines occurred once; in a clean negative-control directory, all six occurred zero times. No model request or tool execution. |
| Claude Code | `2.1.358`. Rendered a temporary project `CLAUDE.md`; ran a tool-disabled print probe with `--setting-sources project`, a throwaway config and dummy key, routing requests to a fake server bound only to loopback. Nonessential traffic was disabled. | The fake server received two local message requests and returned a synthetic success. The complete rendered rule text occurred once in each parsed request, and the user probe occurred once. The client returned the synthetic response. No request reached a provider. |
| OpenCode | `2.6.7`, verified from the installed `@opencode/cli` package metadata. Startup/help inspection without isolated XDG dirs was blocked by access denial on the existing user log. | No rule loading claim. No global profile or log permissions were changed. |
| Cursor | CLI reports `3.31.15` x64 and exposes `--user-data-dir` and `agent`. | No project rule loading claim. Launching the IDE agent could contact a provider, so it was not started. |

## Interpreting the Claude probe

The first local endpoint returned an error. Neither of the two requests in that attempt showed the tested rule prefixes. A second experiment used an isolated project configuration and a successful synthetic response. The table reports that second run. Several conditions changed, so the difference cannot be attributed to the response code alone.

## Scope and limits

The Codex and Claude results demonstrate that their isolated local prompt builders included the temporary project rule text. They do not show that a model followed the instructions or that commands would be restricted. Claude's successful response was synthetic and came from the loopback test server.

OpenCode and Cursor loading remain unverified. Installed command presence and version output are not evidence of rule discovery. Existing user profiles, MCP servers, hooks, and editor state were not inspected or modified. No broad compatibility claim follows from this check.
