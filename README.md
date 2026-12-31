# Orbit · Make your laptop part of your PC

**My PC was running out of RAM. My MacBook was sitting next to it, barely doing anything. Could I put that spare memory to work without leaving my desktop?**

I built Orbit to answer that question. I use one keyboard and mouse across two desktop monitors and a MacBook Air M1. When the PC is busy, I can open my next terminal on the MacBook from the PC keyboard. The MacBook runs the terminal and the programs I start inside it.

![The PC keeps the browser and game while a new job runs on the MacBook over SSH](docs/orbit.svg)

The useful trick is choosing **where the work starts**. Each computer keeps its own CPU, memory and operating system. Orbit makes it easier to use both from the same desk.

[How it works](#under-the-hood) · [Live setup](#one-keyboard-two-possible-destinations) · [Benchmark guide](docs/measuring-offload.md) · [Tests](#what-i-tested)

## Try Orbit in 30 seconds

With Python 3.9 or newer, run the placement demo from the repository root. It uses sample window counts and makes no network connections.

```bash
python3 orbit.py demo 3 2 1
```

```text
PC 3 + 2 | Laptop 1 -> Laptop (Fewest windows)
```

Those numbers are open windows on the two PC screens and the laptop. Change the last number to `2` and the PC wins the tie. Run `python3 orbit.py demo` for all four scenarios.

**Want to run real work on the laptop?** The [paired benchmark](docs/measuring-offload.md) sorts identical data on each computer, checks the answers and charts how much PC memory was available in each case.

| Included here | Runs in my personal setup |
| --- | --- |
| Standalone placement demo, Linux inventory, SSH benchmark, SVG chart generator and tests | Full NixOS desktop, graphical launcher, shared input, Orbit bar and monitoring |

The tools here run independently. They do not install or change your desktop environment.

## One keyboard, two possible destinations

Imagine the PC is running a game and a browser. I want to analyze a large log file without competing for the same memory. If the file and tools are available on the MacBook, I can start the analysis there.

| From the PC keyboard | What happens in my setup |
| --- | --- |
| **Super + Shift + Enter** | Open a terminal on the PC. |
| **Super + Ctrl + Enter** | Request a terminal on the MacBook. The launcher can fall back to the PC if the MacBook is unavailable. |
| **Super + Alt + Enter** | Let Orbit pick a screen in automatic mode. |

**How can I tell which computer is doing the work?** I run `uname -m` in the new terminal. On my PC it prints `x86_64`. On my MacBook it prints `aarch64`. That check also catches an unexpected local fallback.

I can see running apps grouped under **PC**, **Mac** and **Hidden** on either screen. Clicking a name focuses the window on its own machine. I can even restore a minimized PC window from the MacBook. The bar shows CPU and RAM usage for both computers, plus the MacBook battery.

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

<details>
<summary><strong>Try it mentally</strong> · The PC screens have 3 and 2 windows. The MacBook has 1. Where does the next terminal open?</summary>

On the MacBook, assuming it is reachable and ready. Change its count to 2 and the PC wins the tie.

Now imagine the MacBook’s single window is compiling a large project. It still wins the first example. This is why window count is a useful layout rule and a poor measure of spare memory.

</details>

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

## How much RAM does this save?

**No verified two-machine result has been published yet.** A job started on the MacBook allocates its working memory there. The PC still pays for the connection, monitoring and interface. A task that needs large files copied over Wi-Fi may also take longer overall.

The meaningful comparison is the same job, with the same input and output, run once on each host and repeated under similar conditions. Measure the change in available PC memory, the cost on the MacBook and the time until the result is ready.

[Read the measurement protocol](docs/measuring-offload.md) · [Report a security issue privately](SECURITY.md)

**What would you move to a spare laptop first?** A build, a browser session, a data analysis job, or something else? I’m especially interested in workloads where keeping the desktop responsive matters more than finishing the second job as quickly as possible.
