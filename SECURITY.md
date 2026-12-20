# Security Policy

## Scope

This repository is an early documentation and scaffold project. Its planned components include SSH-based workload execution, remote monitoring, remote application windows, Docker contexts, and Nix remote builders. These features are not implemented in this initial structure.

## Reporting a vulnerability

Please report suspected vulnerabilities privately through GitHub's repository security reporting feature, if enabled, or contact the maintainers through a private channel. Do not include credentials, private keys, recovery material, or personal network identifiers in a public issue.

## Security expectations

- Keep secrets out of source, Git history, generated artifacts, and the Nix store.
- Verify SSH host keys and restrict peer access.
- Never expose the Docker daemon over TCP.
- Keep clipboard and file transfer disabled by default for planned remote desktop features.
- Treat telemetry as potentially sensitive and use synthetic data in tests.
- Review changes and dependencies before enabling any future automation or deployment.

There is no supported release or deployment yet. Reporters should not assume a particular response time.
