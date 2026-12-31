# Orbit · Make your laptop part of your PC

**My PC was running out of RAM. My MacBook was sitting beside it, mostly idle. So I gave the MacBook the next job.**

With Orbit, I can keep a game and browser on my desktop, press a shortcut on the same keyboard and open a terminal on my MacBook Air. When I start a program in that terminal, the MacBook supplies the CPU and memory. I can use the laptop screen without switching keyboards or reaching for its trackpad.

![Two PC displays keep the browser and game while a new analysis job starts on the laptop over SSH](docs/orbit.svg)

[Try the demo](#try-the-demo) · [Use the workspace](#using-the-workspace) · [Architecture](#under-the-hood) · [Verification](#what-i-tested)

## What changed at my desk?

| Resource | PC alone | PC with Orbit and the MacBook |
| --- | --- | --- |
| CPU | AMD Ryzen 7 7700 · 8 cores | Ryzen 7 plus Apple M1 · 8 cores on each machine |
| Memory | About 14 GiB reported by Linux | Same desktop memory, plus a separate 8 GB of unified memory on the MacBook |
| Displays | Two desktop monitors | Three work areas, including the laptop display |
| Input | One keyboard and mouse | The same keyboard and mouse control both machines |
| Where a new job can run | Desktop only | Desktop or MacBook, over the home network |

The PC figure comes from my original Linux inventory. The MacBook figure is its installed capacity.

**What does that extra 8 GB mean?** It belongs to the MacBook and is shared with its operating system and graphics. A game on the PC still has the same memory limit. But a data analysis job started on the MacBook uses the laptop’s memory instead of competing with the game for PC RAM.

Both machines run NixOS. The [M1 has four performance and four efficiency cores](https://support.apple.com/en-us/111883). The PC and laptop can work at the same time on separate tasks. The table describes hardware capacity. It makes no prediction about speed or memory savings.

## Try the demo

This repository includes a **standalone placement simulator and Linux tools**. The custom graphical workspace shown in the architecture section runs on my own machines. Cloning this repository will leave your desktop settings untouched.

With Git and Python 3.9 or newer, try the decision Orbit makes when you open a new window.

```bash
git clone https://github.com/AbdullahSultan-IT/make-your-laptop-part-of-your-pc.git
cd make-your-laptop-part-of-your-pc
python3 orbit.py demo 3 2 1
```

```text
PC 3 + 2 | Laptop 1 -> Laptop (Fewest windows)
```

The numbers mean three windows on the first monitor, two on the second and one on the laptop. Change the last number to `2` and the PC wins the tie. The demo works offline and uses no third-party packages.

| Command | What you get |
| --- | --- |
| `python3 orbit.py demo` | Four examples, including a disconnected laptop |
| `python3 orbit.py inventory` | Local CPU architecture, logical CPU count and Linux memory figures |
| `python3 orbit.py --help` | Available commands, including the optional two-host experiment |

Run `inventory` on each Linux machine to see its separate resources. Logical CPU counts can include multiple threads per core. The inventory reports Linux-visible memory in MiB, which can differ from the capacity printed on the box.

## Using the workspace

Here is how I use the full setup. These shortcuts belong to my Hyprland configuration. The standalone demo above simulates the choice of machine.

1. **Choose where to start.** I press one of the shortcuts below. Super is the Windows key on my PC keyboard.
2. **Check the host.** In the terminal I run `uname -m`. My PC prints `x86_64` and my MacBook prints `aarch64`. This also catches a fallback when the MacBook is asleep.
3. **Run the job.** For example, to sort a large log on the laptop, I first make sure the file and tools are on the laptop. A terminal on the MacBook opens the MacBook’s filesystem.
4. **Switch back.** I click a window name under **PC** or **Mac** on either bar. **Super + M** minimizes a window. Clicking its name under **Hidden** restores it on its original machine.

| Shortcut on the PC | Destination for a new terminal |
| --- | --- |
| **Super + Shift + Enter** | PC |
| **Super + Ctrl + Enter** | MacBook, with local fallback if unavailable |
| **Super + Alt + Enter** | Automatic placement based on open windows |

The bar shows CPU and RAM usage for both computers and the MacBook battery level. The two machines keep separate sessions. If the laptop disconnects, local apps remain usable.

## Under the hood

```mermaid
flowchart LR
    A["One keyboard and mouse"] --> L
    subgraph PC["Desktop · AMD · NixOS"]
        L["Orbit launcher"] --> D["Local app · PC RAM"]
    end
    L -->|"SSH launch request"| S
    subgraph MAC["MacBook Air M1 · NixOS"]
        S["User session"] --> M["Remote app · Mac RAM"]
    end
    D <-->|"Orbit tracks windows and routes focus"| M
```

The desktop connects to the router over Ethernet and the MacBook over Wi-Fi. There is no cable between the computers. The laptop screen is a third work area with its own Linux session. Windows stay on the machine that runs them.

| Part | Job |
| --- | --- |
| **Lan Mouse and KDE Connect** | Share keyboard and pointer input, clipboard contents and files. |
| **Hyprland and Quickshell** | Track windows, display the Orbit bar and handle focus and restore actions. |
| **SSH and systemd** | Request a supported app and start it inside the MacBook’s graphical user session. |
| **Prometheus, Node Exporter and Grafana** | Record and visualize how resource use changes on each host. |
| **NixOS** | Define both systems, build for each CPU architecture and keep previous configurations available for rollback. |

### How automatic mode decides

The launcher supports terminals, browsers and file managers. For a new launch, it counts eligible windows on the active workspaces. An empty desktop workspace gets priority. Otherwise, the MacBook wins only when its count is lower than **both** desktop counts and the remote checks pass. Ties stay local.

**When memory matters, I choose the host explicitly.** CPU and memory readings are visible to the user. The current automatic policy does not use those readings. Orbit also cannot move an already-running process or lend the MacBook’s RAM to a game running on the PC.

## What I tested

| Check on the deployed setup | Result |
| --- | --- |
| Focus a window from the other computer | Worked in both directions. |
| Minimize a window and restore it from the other computer | Passed on both hosts. |
| Interrupt the connection between machines | Local tracking stayed responsive. Remote entries cleared and returned after reconnection. |
| Check the bar across three displays | The clock stayed centered and updated across a minute boundary. Narrow screens used a compact format. |

Run this repository’s tests on Linux with Python 3.9+. They exercise the placement rule, SSH command construction, memory guards, result integrity and chart generation. The loopback test runs both observers on one computer without contacting another machine.

```bash
python3 -B -m unittest discover -s tests -v
```

Separately, the deployment and Orbit test suites passed **70 automated checks** in the machine configuration project. Those checks cover behavior and recovery. They do not quantify performance.

### The bug that taught me the most

At one point, SSH connected successfully but clicking a PC window from the MacBook did nothing. An old bridge process still owned the communication socket after it stopped hearing from the desktop. The replacement could connect to the machine but could not take over the socket.

I added a timeout, cleanup and clearer error reporting. In one forced-disconnect test, the MacBook released the abandoned socket after **11.51 seconds** and a single replacement took over. A single observation tells me the stale socket was released in that test. It cannot predict every reconnection time.

## Explore further

- [Placement rules and command-line tools](orbit.py)
- [Optional two-host experiment](docs/measuring-offload.md) for readers who want to measure a workload on their own machines
- [Security and responsible reporting](SECURITY.md)

**What would you move to a spare laptop first?**
