# Security Policy

## Scope

This repository documents a two-machine NixOS workspace and includes an opt-in SSH benchmark. Run it only against an authorized Linux peer with a previously verified host key. Review the Python code in your checkout before allowing it to execute on a second host. Keep benchmark results and SSH diagnostics private until reviewed. The deployed setup uses SSH, shared input, window metadata and monitoring. Machine-specific configurations are private. There is no supported installation package here.

## Reporting a vulnerability

Please report suspected vulnerabilities privately through GitHub's repository security reporting feature, if enabled, or contact the maintainers through a private channel. Do not include credentials, private keys, recovery material, or personal network identifiers in a public issue.

## Security expectations

- Keep secrets out of source, Git history, generated artifacts, and the Nix store.
- Verify SSH host keys and restrict peer access.
- Keep control channels and monitoring endpoints restricted to authorized peers.
- Review clipboard and file sharing permissions on both machines.
- Treat telemetry as potentially sensitive and use synthetic data in tests.
- Review changes and dependencies before enabling any future automation or deployment.

Reporters should not assume a particular response time.
