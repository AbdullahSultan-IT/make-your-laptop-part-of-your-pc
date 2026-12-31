"""Linux memory observer, run by orbit.py on each endpoint."""

import json
import platform
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path


def snapshot():
    values = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        key, value = line.split(":", 1)
        if key in ("MemTotal", "MemAvailable"):
            values[key] = int(value.split()[0]) / 1024
    try:
        line = Path("/proc/pressure/memory").read_text().splitlines()[0]
        stalls = int(line.split("total=")[1])
    except (OSError, IndexError, ValueError):
        stalls = None
    return values["MemTotal"], values["MemAvailable"], stalls


def inventory():
    import os

    total, available, _ = snapshot()
    return dict(architecture=platform.machine(), logical_cpus=os.cpu_count(),
                linux_memory_mib=round(total), available_mib=round(available),
                python=platform.python_version())


def observe(active, rows, baseline, sort_code):
    samples = []
    until = time.monotonic() + baseline
    while time.monotonic() < until:
        samples.append(snapshot()[1])
        time.sleep(0.2)
    if min(samples) < 768:
        raise RuntimeError("Less than 768 MiB available. Skipping experiment.")
    print("ready", flush=True)
    if input() != "start":
        raise RuntimeError("Missing start signal")
    _, low, before = snapshot()
    started = time.monotonic()
    child = None
    if active:
        child = subprocess.Popen(
            [sys.executable, "-I", "-B", "-c", sort_code, str(rows)],
            stdout=subprocess.PIPE, text=True, stdin=subprocess.DEVNULL)
    else:
        import select

    count = 0
    try:
        while True:
            low = min(low, snapshot()[1])
            count += 1
            if time.monotonic() - started > 50:
                raise TimeoutError("Trial timed out")
            if active:
                if child.poll() is not None:
                    break
                time.sleep(0.05)
            elif select.select([sys.stdin], [], [], 0.05)[0]:
                if input() != "stop":
                    raise RuntimeError("Missing stop signal")
                break
        elapsed = time.monotonic() - started
        _, last, after = snapshot()
        digest = None
        if active:
            digest = child.communicate()[0].strip()
            if child.returncode or not re.fullmatch("[0-9a-f]{64}", digest):
                raise RuntimeError("Worker failed")
    finally:
        if child and child.poll() is None:
            child.kill()
            child.wait()
    return dict(baseline_mib=statistics.median(samples), minimum_mib=min(low, last),
                drop_mib=round(statistics.median(samples) - min(low, last), 2),
                stall_ms=None if None in (before, after) else (after - before) / 1000,
                seconds=round(elapsed, 4), samples=count, digest=digest)


if __name__ == "__main__":
    if sys.argv[2] == "inventory":
        print(json.dumps(inventory()))
    else:
        result = observe(sys.argv[2] == "active", int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
        print(json.dumps(result))
