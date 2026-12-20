# Make Your Laptop Part of Your PC

Build a wireless workspace that combines a desktop and an Apple Silicon laptop while keeping their operating systems and memory separate. The desktop keeps its two monitors and input devices. The laptop display becomes a third workspace, and selected jobs can use the laptop's CPU and memory.

This private repository is the reusable, opt-in project. Machine-specific NixOS configuration belongs in the separate private `nixos-machines` repository. This initial structure establishes documentation and project boundaries; the features below are planned and are not implemented yet.

## Motivation and architecture

Moving a suitable workload to the laptop may reduce memory pressure on the desktop, but remote execution adds launch delay and can make interactive work feel less responsive. The project will compare local, remote, and automatic execution using repeated identical workloads. It will report measured memory use, launch latency, responsiveness, monitoring overhead, and recovery behavior without implying that the two machines share RAM or support live process migration.

The intended home setup connects the desktop by Ethernet and the laptop by Wi-Fi through the same router. A remote session, secure SSH connections, and local monitoring provide the links between the machines. The desktop remains independently usable when the laptop is asleep or unavailable. This network arrangement is a design assumption until tested on the user's network; network benchmarking is postponed until after migration.

The project targets NixOS on `x86_64-linux` for the desktop and `aarch64-linux` on Apple Silicon for the laptop. Exact hardware support, pinned revisions, networking, and recovery procedures must be verified before migration. The private configuration repository imports reusable modules from this repository; deployment details do not belong here.

```mermaid
flowchart LR
  subgraph Desktop[Desktop · x86_64-linux]
    D1[Two monitors and input devices]
    D2[Local applications]
    D3[smart-run policy]
    D4[Prometheus and Grafana]
  end

  subgraph Router[Same home router · planned topology]
    LAN[Ethernet]
    WLAN[Wi-Fi]
  end

  subgraph Laptop[Apple Silicon laptop · aarch64-linux]
    L1[Built-in display]
    L2[Selected remote workloads]
    L3[Node Exporter]
  end

  D1 --- D2
  D2 --> D3
  D4 --> D3
  D4 --> L3
  Desktop -- Ethernet --> LAN
  Laptop -- Wi-Fi --> WLAN
  LAN --- Router
  WLAN --- Router
  D3 -. bounded workload over SSH .-> L2
  D2 -. remote windows over SSH .-> L1
  D2 -. shared input .-> L1
```

All cross-machine features are planned. The diagram describes the intended design, not a verified or deployed network.

## Planned features

1. **Bounded workload offload over SSH.** Verify host keys, measure available memory and pressure on both hosts, and keep desktop work usable without the laptop.
2. **Monitoring.** Use Node Exporter, Prometheus, and Grafana with local dashboards, restricted peer access, and clear offline status for stale data.
3. **Shared input.** Evaluate Deskflow with encrypted pairing, clipboard disabled initially, and tests for GNOME Wayland permissions, locking, and reconnection.
4. **Remote application windows.** Forward individual windows with Xpra over SSH, first using a virtual X11 session. Keep file transfer and clipboard disabled by default.
5. **Remote container control.** Use a named Docker context over SSH, prefer rootless operation and ARM-compatible images, and keep volumes on the laptop. Never expose the Docker daemon over TCP.
6. **Nix remote builders.** Match build architectures, verify a remote uncached ARM build and a local x86 build, and limit builder privileges and concurrency.
7. **`smart-run`.** Build a Python launcher for new launches only, with allowlisted app IDs, argument arrays, dry-run, explicit local/remote modes, fresh metrics, pressure and latency checks, safe fallback, and duplicate-launch avoidance after ambiguous timeouts.

These features do not migrate live processes. Synthetic telemetry will be used for automated tests; hardware and performance claims will only be made from measured results.

## Repository layout

- `modules/` — reusable opt-in NixOS modules.
- `smart-run/` — planned launcher implementation.
- `dashboards/` — planned monitoring dashboard definitions.
- `examples/` — synthetic examples and usage documentation.
- `benchmarks/` — sanitized, measured comparisons after hardware testing.
- `tests/` — tests using synthetic telemetry.
- `docs/` — design, setup, and validation notes.
- `.github/` — repository metadata and future automation location. No workflows are enabled.

## Development roadmap

1. Establish reusable module interfaces and synthetic examples.
2. Validate the desktop configuration in a VM; separately evaluate exact hardware support and recovery plans.
3. Test native NixOS media on each machine before any migration, including Wi-Fi, GPU, displays, audio, sleep, and required build/network paths.
4. Implement and validate the seven features incrementally, keeping secrets and private deployment data out of this repository.
5. Compare local, remote, and automatic execution with repeated identical workloads; report medians, launch latency, monitoring overhead, and recovery behavior.

Migration, installation, and network benchmarking are outside this initial scaffold.

## Current status

**Documentation scaffold only.** No feature implementation, NixOS configuration, hardware compatibility result, network test, or benchmark is included. All seven deliverables are planned. No GitHub Actions workflows are present or enabled.

## Security and contribution

See [SECURITY.md](SECURITY.md) for reporting guidance and the project's handling boundaries. Keep secrets out of Git history and the Nix store. Private host configuration belongs in the separate private repository. Do not publish measured claims without reproducible evidence.
