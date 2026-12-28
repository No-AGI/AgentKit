# Offline demo

Run the complete command-line walkthrough from the repository root with Python
3.11 or newer:

```console
python -B examples/demo.py
```

The demo uses only the standard library and invokes the real CLI. It creates a
temporary project and temporary home directory, so installer history is also
isolated and removed at the end. No external service or installed editor is
needed. It checks all six adapters, an allowed path plus excluded and outside
paths, install preview and apply, an idempotent repeat update, tamper detection,
rollback and reinstall, and doctor warnings for parallel rules and an
unresolved import. It also checks that the example JSON inputs retain their
original SHA-256 hashes.
It also verifies that a synthetic file in the disposable project keeps its
original SHA-256 hash through the install, tamper, rollback, and reinstall flow.

## Example output

On one run, the demo completed all assertions and reported:

```text
1. Render the same card with every adapter
   rendered character counts: {"claude": 1286, "codex": 1286, "cursor": 1343, "generic": 1286, "gemini": 1286, "opencode": 1286}
2. Permit allowed, excluded, and outside paths
   decisions: {"docs/guide.md": true, "docs/private/notes.md": false, "src/main.py": false}
3. Preview, apply, and verify a no-op update
   preview/apply/repeat: [{"action": "install", "applied": false, "changed": true, "target": ".cursor/rules/agentkit.mdc"}, {"action": "install", "applied": true, "changed": true, "target": ".cursor/rules/agentkit.mdc"}, {"action": "update", "applied": false, "changed": false, "target": ".cursor/rules/agentkit.mdc"}]
4. Reject tampering, then rollback and safely reinstall
   tampered target rejected; restored managed bytes, rolled back and reinstalled byte-for-byte
5. Diagnose parallel rules and an unresolved import
   unresolved import: ["unresolved-import:GEMINI.md"]
   parallel rules: ["parallel-rules:CLAUDE.md"]
   local tool names found: 4
   verified: checkout example JSON hashes unchanged
   verified: disposable project fixture hash unchanged
Demo complete; temporary project and private history were removed.
```

Rendered counts and discovered command count can differ if rule text or the
local PATH differs. The demo prints actual values on each run; local paths and
the full environment are not included.

## Кратко по-русски

Из корня репозитория запустите `python -B examples/demo.py`. Скрипт проверит
рендеринг для шести адаптеров, разрешённые и запрещённые пути, предварительный
просмотр и установку правил, повторное обновление без изменений, отказ после
подмены файла, откат и безопасную повторную установку. Диагностика покажет
предупреждения о параллельных правилах и неразрешённом импорте. Все временные
файлы и история установки удаляются после завершения; исходные JSON-файлы
проверяются по SHA-256.
