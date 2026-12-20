# Integration guide

## Components

| Component | Responsibility |
| --- | --- |
| Core | Decode strict JSON and validate task cards |
| Rules | Provide a shared operating policy |
| Permissions | Evaluate relative path components, with exclusions first |
| Adapters | Render Markdown or Cursor MDC |
| Audit | Emit a decision record with UTC time and SHA-256 |
| Secrets | Check status using a named OS store |

## Task cards

Start with examples/review.json. Use examples/edit.json only in an authorized workspace. Replace the illustrative root with the approved absolute workspace path. Unix paths and Windows drive paths are supported. Network shares are excluded. Allow and exclude entries are paths relative to root, including descendants. They are not globs. Allows are case-sensitive. Exclusions also match case variants. Use Unicode NFC. The journal must be inside the permitted scope. The CLI does not create that journal.

Use one delivery method per session. Render to stdout, review the result and merge only into a file you own. Never redirect over existing project rules. Remove temporary task text before publishing.

| Adapter | Suggested delivery |
| --- | --- |
| generic | Paste into a trusted session or feed to a host wrapper |
| codex, opencode | Project AGENTS.md or the session prompt |
| claude | Project CLAUDE.md or the session prompt |
| gemini | Project GEMINI.md or the session prompt |
| cursor | Review as a manually selected .mdc rule under .cursor/rules |

The names select output formats. Actual discovery, precedence and supported locations depend on the host. This project does not claim that a particular editor loaded the output.

## Optional native checks

Install the native extra in a trusted, isolated environment with `python -m pip install ".[native]"`. Provision entries outside the agent through the approved OS interface. The service is `agentkit.<project>` and the account is the label. Backends are Windows Credential Manager, macOS Keychain and Linux Secret Service. The portable Windows backend does not import custom DPAPI files. There is no plaintext fallback.

~~~sh
python -m agentkit_portable plan examples/policy.json demo operator service
python -m agentkit_portable plan examples/policy.json demo reviewer service
~~~

The first permits a status query. The second denies it. Only an explicit check asks the backend for availability. An unlocked entry may be read into process memory. A successful result does not verify a token against a provider. No credential is sent to an agent.

The policy is a sample, not a production grant. A trusted host must supply a protected policy and bind the actual caller to a role. Do not pass through arbitrary CLI arguments. Use a dedicated interpreter and absolute executable paths outside untrusted workspaces.
