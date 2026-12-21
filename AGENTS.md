# Make Your Laptop Part of Your PC

Build a wireless workspace across a desktop and an Apple Silicon laptop. Keep two monitors and input devices on the desktop. Use the laptop display as a third workspace and its CPU and memory for selected workloads. Measure the desktop memory saved and the cost in responsiveness. The machines retain separate RAM and operating systems.

## Operating agreement

- Perform the requested work locally and verify it. Explain decisions briefly in plain English. Separate observed results, assumptions and pending checks. Never invent hardware results or claim a test ran on another machine.
- Treat this file as guidance, not permission to start every phase. For a first request to start, run Phase 0A only on Fedora, or 0B only on macOS. If the environment is a container, VM, remote runner or unexpected OS, state the scope and avoid attributing its hardware to the physical host.
- Return a concise, sanitized report for review after each requested milestone. No external chat receives this output automatically. Preserve existing user work. Do not change system state, publish, or advance to migration based on a diagnostic request.
- Ask only for decisions or missing evidence that affects the next step. Never request passwords, recovery keys, tokens or raw logs.
- The desktop intentionally uses Ethernet; the Apple Silicon laptop uses Wi-Fi through the same home router. A direct computer-to-computer cable is not required. Network benchmarking happens after both migrations.
- Generate private reports automatically outside both repositories under `~/Codex-Reports`; never commit local reports.

## Phase 0 — local preflight before any migration

For 0A and 0B use only installed, unprivileged, read-only local tools. No sudo, package installation, downloads, remote calls, peer discovery, active network tests, Wi-Fi scans, service changes, mounts, disk writes, Git operations or report files. Do not run repository scripts automatically. If blocked, mark the check unknown and continue independent checks.

Filter output before it reaches the transcript. Omit hostnames, usernames, home paths, SSIDs, IP and MAC addresses, disk labels, UUIDs, serial numbers, command lines, credentials and personal files. Avoid full environment, hardware, network and boot dumps. Report only relevant fields. Do not read browser profiles, SSH directories, keyrings, shell history or unrelated files.

### 0A — Fedora desktop

1. Confirm OS, architecture, kernel, virtualization context and session type. Use selected fields from /etc/os-release, uname, systemd-detect-virt and XDG_SESSION_TYPE. Distinguish permission errors from absence.
2. Check CPU model, cores, virtualization support, /dev/kvm availability, motherboard vendor/model if readable, GPU and active driver. Use selected lscpu fields, product-only sysfs fields and filtered lspci -k. Count connected display outputs where possible.
3. Check free -h, swapon --show with only TYPE,SIZE,USED and /proc/pressure/memory if present. Use available memory and pressure. A single idle sample cannot establish normal peak demand. Avoid process names and arguments.
4. Use lsblk -o TYPE,SIZE,FSTYPE and df -h / with only size and available space. Record UEFI presence and Secure Boot state if available. Preserve possible Windows dual boot. NTFS alone cannot prove a working Windows installation. Filesystem free space does not establish safe partition space.
5. Check PCI and USB Wi-Fi controllers, drivers, radio state and active transport. Use nmcli -t -f TYPE,STATE device status, nmcli radio wifi and filtered iw dev or sysfs. Suppress identifiers. Check optional AP mode and simultaneous managed/AP interface combinations via filtered iw list when available. Missing iw or AP support does not block ordinary home Wi-Fi. Distinguish a wired connection, disabled radio, missing driver and undetected adapter.
6. Identify which drivers, firmware, both monitors and existing VM networks need a native NixOS live test. Stop after the report.

### 0B — Mac, run separately on macOS

Confirm macOS version, exact model identifier, chip and RAM using sw_vers and selected sysctl fields. Check available Data volume space, Wi-Fi power and presence of a wireless connection without printing addresses. Check architecture translation if relevant. Do not resize APFS, change security policy or run an installer. Keep internal macOS and recovery. Flag model-specific Asahi support and true resize capacity for later verification. Stop after the report.

### Report format

- Give the host role, environment and readiness for the next test.
- Use a compact table with Check, Evidence, Status and Next action. Use verified, concern, unknown or deferred. Separate blockers from optional improvements.
- Explain whether an all-wireless test is possible on current evidence. List the most useful next action and any decision required. State whether any changes were made. Do not paste raw command output.
- Keep the report short enough to share. Local detection alone cannot certify NixOS support.

### 0C — paired wireless test, only when requested

Use the same trusted home Wi-Fi. Check the route to the designated peer locally to exclude Ethernet or a VPN. Keep addresses private. Test only the user-designated peer, never scan the subnet. Compare idle and busy latency and loss. If ICMP fails, consider client isolation or firewall policy. Do not disable protections. Later test real typing, window dragging, transfers, suspend, reconnect and laptop absence. A dedicated hotspot is optional.

## Migration and implementation milestones

- Verify current support against upstream docs for the exact devices and pinned revisions. Confirm backup restoration, recovery media and the intended disk layout before any installation. Require explicit approval for destructive actions. Preserve other boot entries. NixOS generation rollback cannot restore partitions.
- Validate the desktop in a VM, then test native Wi-Fi, GPU, both monitors, audio, sleep and KVM from appropriate media. Migrate one machine at a time. Keep a working recovery system.
- For the laptop follow the nix-community Apple Silicon guide and Asahi model matrix. Use the customized installer. Retain internal macOS and recovery. Verify dual boot, Wi-Fi, input, graphics, audio, charging and wake. Never assume USB-C display or Touch ID support.
- Target x86_64-linux and aarch64-linux. Pin compatible flake inputs. Separate evaluation, native builds, VM tests and real hardware results.

## Seven deliverables

1. Offload a bounded job via SSH with verified host keys. Measure available memory and pressure on both hosts. Keep local use independent of the laptop.
2. Monitor both machines using Node Exporter, Prometheus and Grafana. Keep dashboards local and restrict peer access. Mark stale data offline.
3. Share input through Deskflow with encrypted pairing. Start with clipboard off. Test KDE Plasma Wayland permissions, lock and reconnect.
4. Forward individual remote windows through Xpra over SSH. Test a virtual X11 session first, separate app profiles and reattachment. Keep file transfer and clipboard off by default.
5. Use a named Docker context over SSH. Prefer rootless operation, ARM-compatible images and laptop-side volumes. Never expose the Docker daemon over TCP.
6. Use Nix SSH builders for matching architectures. Verify an uncached ARM build remotely and an x86 build locally. Limit builder privileges and concurrency.
7. Build smart-run in Python for new launches only. Use allowlisted app IDs, argument arrays, dry-run and explicit local/remote modes. Consider sustained memory pressure, headroom, latency, fresh metrics and compatibility. Avoid duplicate launches on ambiguous timeouts. Test sleep, overload, stale data, failure and safe fallback. Never promise live process migration.

## Repository and release boundaries

- Public project make-your-laptop-part-of-your-pc contains reusable opt-in modules, synthetic examples, tests, documentation and sanitized benchmarks. Keep private deployment data in a separate nixos-machines repository. Only the private repo imports the public modules. Keep secrets out of both histories and the Nix store.
- No commits, pushes, visibility changes or releases without authorization. Before publication review all history, lock files, metadata, screenshots and CI output. Scan for secrets. Use hosted CI with minimal permissions and no home network access.
- For development, inspect existing files first, keep changes scoped, run appropriate formatting and tests, and summarize changes and untested areas. Use synthetic telemetry in tests. Avoid unrelated infrastructure or private-cloud services.
- Compare local, remote and automatic execution using repeated identical workloads. Report medians, launch latency, monitoring overhead and recovery behavior. Publish only measured claims.

## Upstream references for later verification

- https://github.com/nix-community/nixos-apple-silicon/blob/main/docs/uefi-standalone.md
- https://asahilinux.org/docs/platform/feature-support/m1/
- https://github.com/deskflow/deskflow
- https://github.com/Xpra-org/xpra/blob/master/docs/Usage/Seamless.md
- https://docs.docker.com/engine/security/protect-access/
- https://nix.dev/manual/nix/stable/advanced-topics/distributed-builds
