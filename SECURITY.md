# Security model

Treat cards, paths and repository text as untrusted. Do not use cards to grant access, load secrets or bypass a sandbox. The path checker is lexical. Symlinks, junctions, mount points, hard links, alternate spellings and race conditions require host enforcement. A write permission never implies permission to publish, delete or contact a service.

Use fixed policies and identities under host control. A label supplied by the caller is not authentication. Processes under one account can often access the same unlocked key store. Use separate identities for hostile workloads. Native dependencies and plugins are part of the trust boundary. Do not run probes from untrusted checkouts.

Never post credentials, raw logs, sensitive task cards or private repository details in an issue. Use private vulnerability reporting (Security → Report a vulnerability) or contact the maintainer privately. Revoke exposed credentials before editing files or history.

## Local installation

Run only in trusted workspaces without concurrent writers. Do not feed untrusted profiles or allow model-generated arguments to drive --apply. The installer checks for links and unrecognized files but cannot eliminate filesystem races. History contains local paths and previous managed content. Protect it as private user data.
