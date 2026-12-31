"""Orbit reference demo and paired Linux offload experiment. Python 3.9+."""

import argparse
import json
import re
import shlex
import statistics
import subprocess
import sys
import time
from pathlib import Path

from observer import inventory


def choose(left, right, laptop):
    """Window counts for two active PC workspaces and a ready laptop."""
    if laptop is None:
        return "PC", "Laptop unavailable"
    if min(left, right) == 0:
        return "PC", "Empty PC workspace"
    if laptop < min(left, right):
        return "Laptop", "Fewest windows"
    return "PC", "PC wins ties or has more room"


def command(peer, *args):
    folder = Path(__file__).parent
    observer = (folder / "observer.py").read_text()
    job = (folder / "job.py").read_text()
    cmd = ["python3" if peer else sys.executable, "-I", "-B", "-c",
           observer, "agent", *map(str, args), job]
    if peer is None:
        return cmd
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", peer):
        raise ValueError("Use a trusted SSH config alias")
    return ["ssh", "-T", "-oBatchMode=yes", "-oStrictHostKeyChecking=yes",
            "-oConnectTimeout=6", "-oForwardAgent=no", "-oClearAllForwardings=yes",
            "-oServerAliveInterval=5", "-oServerAliveCountMax=2", peer, shlex.join(cmd)]


def receive(proc, timeout):
    import select
    if not select.select([proc.stdout], [], [], timeout)[0]:
        raise TimeoutError("No response from observer")
    line = proc.stdout.readline()
    if not line:
        raise RuntimeError("Observer disconnected or rejected the run")
    return line.strip()


def send(proc, line):
    proc.stdin.write(line + "\n")
    proc.stdin.flush()


def trial(peer, target, rows, baseline):
    processes = {}
    other = "laptop" if target == "pc" else "pc"
    try:
        for host, alias in [("pc", None), ("laptop", peer)]:
            mode = "active" if host == target else "passive"
            processes[host] = subprocess.Popen(
                command(alias, mode, rows, baseline), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, text=True)
        for proc in processes.values():
            if receive(proc, baseline + 20) != "ready":
                raise RuntimeError("Unexpected observer greeting")
        send(processes[other], "start")
        start = time.monotonic()
        send(processes[target], "start")
        result = {target: json.loads(receive(processes[target], 55))}
        elapsed = time.monotonic() - start
        send(processes[other], "stop")
        result[other] = json.loads(receive(processes[other], 10))
        for proc in processes.values():
            if proc.wait(timeout=10):
                raise RuntimeError("Observer exited unsuccessfully")
        return dict(target=target, elapsed_s=round(elapsed, 4), **result)
    finally:
        for proc in processes.values():
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            proc.stdin.close()
            proc.stdout.close()


def summarize(runs):
    if not runs or len(runs) % 2:
        raise ValueError("Incomplete pairs")
    digests = {r[r["target"]]["digest"] for r in runs}
    if len(digests) != 1 or not re.fullmatch("[a-f0-9]{64}", next(iter(digests)) or ""):
        raise ValueError("Results differ or are missing")
    relief = []
    for idx in range(0, len(runs), 2):
        pair = {r["target"]: r for r in runs[idx:idx + 2]}
        if set(pair) != {"pc", "laptop"}:
            raise ValueError("Each pair requires both hosts")
        relief.append(round(pair["pc"]["pc"]["drop_mib"] -
                            pair["laptop"]["pc"]["drop_mib"], 2))
    return dict(paired_relief_mib=relief, median_relief_mib=statistics.median(relief),
                range_mib=[min(relief), max(relief)],
                median_seconds={h: statistics.median(r["elapsed_s"] for r in runs
                                                      if r["target"] == h)
                                for h in ("pc", "laptop")})


def benchmark(peer, pairs, rows):
    pc = inventory()
    laptop = json.loads(subprocess.check_output(command(peer, "inventory"),
                                                 timeout=20, text=True))
    if pc["architecture"] == laptop["architecture"]:
        raise ValueError("This cross-architecture experiment needs distinct architectures")
    order = ["pc", "laptop"]
    warmup = [trial(peer, h, rows, 3) for h in order]
    summarize(warmup)
    runs = []
    for index in range(pairs):
        for host in order:
            print(f"Pair {index + 1}/{pairs} · {host}", file=sys.stderr)
            runs.append(trial(peer, host, rows, 30))
        order.reverse()
    summarize(warmup + runs)  # Check all digests, including warmup.
    return dict(pc=pc, laptop=laptop, rows=rows, runs=runs, summary=summarize(runs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    demo = sub.add_parser("demo", help="simulate placement without network access")
    demo.add_argument("counts", nargs="*", type=int, metavar="WINDOWS")
    sub.add_parser("inventory", help="show local Linux capacity")
    bench = sub.add_parser("benchmark", help="compare PC and trusted Linux laptop")
    bench.add_argument("peer", help="existing SSH config alias")
    bench.add_argument("--pairs", type=int, choices=range(1, 11), default=5)
    bench.add_argument("--rows", type=int, choices=[500000, 1000000, 2000000], default=2000000)
    args = parser.parse_args()
    if args.action == "demo":
        if args.counts and (len(args.counts) != 3 or min(args.counts) < 0):
            parser.error("Provide three nonnegative window counts or none")
        for counts in ([args.counts] if args.counts else
                       [(3, 2, 1), (3, 2, 2), (0, 2, 1), (3, 2, None)]):
            host, reason = choose(*counts)
            print(f"PC {counts[0]} + {counts[1]} | Laptop {counts[2]} -> {host} ({reason})")
        return
    try:
        data = (inventory() if args.action == "inventory"
                else benchmark(args.peer, args.pairs, args.rows))
    except (ValueError, RuntimeError, subprocess.SubprocessError, OSError, KeyError) as error:
        parser.exit(1, f"No result ({type(error).__name__}). Check Linux memory, SSH and Python.\n")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
