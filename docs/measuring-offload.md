# Does running the job on the laptop help the PC?

[Back to Orbit](../README.md)

A window opening on another machine proves where the app started. To find out whether that choice helps, measure what happens to **both computers** while they complete the same work.

## Run a controlled comparison

The included runner measures a specific question. How much more memory remains available on the PC when the laptop sorts the same batch of synthetic event IDs? No files from your home directory are used as workload input.

**Requirements** · Two Linux machines with different CPU architectures, Python 3.9+ on both, and a trusted SSH alias that already works with key authentication and a verified host key. The remote user must have `python3` on their noninteractive PATH. Use an unprivileged account. The example alias is `my-laptop`.

From the repository root on the PC, review [the controller](../orbit.py), [observer](../observer.py) and [job](../job.py) before running them. The controller sends Python source over SSH for execution. It does not install packages or request sudo.

```bash
python3 orbit.py inventory
mkdir -p benchmarks/results
python3 orbit.py benchmark my-laptop --pairs 5 > benchmarks/results/run.json
python3 chart.py < benchmarks/results/run.json > benchmarks/results/relief.svg
```

Allow about six minutes. Use fresh filenames to keep earlier results. Only render the chart after a successful run. Keep the resulting JSON and SVG private until reviewed. The output directory is ignored by Git.

### What the runner does

1. Records the architecture, logical CPU count, Python version and Linux-visible memory on each host. The architecture check is specific to this cross-architecture setup.
2. Warms up both machines, then alternates the order within consecutive pairs. Each measured run has a 30-second baseline on both hosts. The job creates, sorts and hashes two million deterministic IDs in memory. Use `--rows 500000` for a smaller run.
3. Measures available memory about every 50 ms during work and records changes in Linux memory stall time where supported. Checks the completed output hashes across runs. No silent local fallback is allowed.
4. Reports the paired memory differences, median, range and median elapsed time. Timing starts after the SSH session and observers are ready. It includes dispatch and receipt of the result but excludes setup, file transfer and application startup.
5. [The chart](../chart.py) recalculates the paired differences from the JSON. Bars to the right mean more memory remained available on the PC. Bars to the left indicate the opposite.

**Limits** · At least 768 MiB of available memory must be observed on both hosts during baseline sampling. Each sort has a 384 MiB virtual address space limit and 30 CPU-second limit. Observers time out after 50 seconds of work. A disconnect aborts the comparison. An already started sort may finish within its limits. Run on idle physical hosts with room to spare. Container limits can be lower than host memory readings.

The runner measures the sort and the observers on both systems. It cannot establish how much memory your browser, game or IDE would use, or how responsive the PC feels. The following extended protocol covers those questions separately.

## Extend the test to everyday workloads

Use a repeatable task that can run on both CPU architectures. One example is sorting the same synthetic log file with the same tool version, locale, memory limit and thread count. Verify the output checksum. Use generated data so the results can be shared without exposing real logs.

| Condition | Where to run the task | What it tells us |
| --- | --- | --- |
| Local | Force the PC | Baseline cost of doing the work on the desktop |
| Remote | Request the MacBook and confirm the actual host | Cost of moving that work to the laptop |
| Automatic | Let Orbit choose with a recorded window layout | How often the placement rule picks each host |

In this setup, `uname -m` reports `x86_64` on the PC and `aarch64` on the MacBook. Record a fallback separately. A failed remote launch that falls back to the PC is a reliability observation, not a successful remote run.

## Procedure

1. Keep the PC’s foreground workload, display layout, network and both machines’ power settings consistent. Record software versions and whether the MacBook is charging.
2. Start with identical input files already on both computers. Warm up once per host. Run a separate experiment that includes file transfers if that matches everyday use.
3. Sample both hosts at the same interval, ideally once per second for a long-running job. Establish a 30-second idle baseline before each trial. Keep the monitoring setup unchanged across conditions.
4. Record the launch request, first usable window, job start and verified completion. Use a single observer’s monotonic clock for elapsed times. Record the actual execution host and any retries.
5. Alternate local and remote runs for at least five pairs. Let resource use settle between trials. Repeat automatic mode separately with the same starting window counts.
6. Report the median and range, the number of successful runs, and any failures. Keep raw traces private until reviewed and sanitized.

## Calculate desktop memory relief

Use Linux `MemAvailable` from `/proc/meminfo` or the corresponding Node Exporter metric `node_memory_MemAvailable_bytes`. It estimates memory available for new work, including reclaimable memory.

For each run, calculate the PC’s peak drop in available memory.

```text
peak drop = median available memory before launch
            − lowest available memory during the run

desktop relief for a pair = local peak drop − remote peak drop
```

A positive result means the desktop had a smaller drop in available memory when the laptop ran the task. Report the median of the paired differences in MiB. Keep negative values. This is a whole-system estimate affected by caches, background activity and sampling frequency.

## What to report for the extended test

| Measure | Reason |
| --- | --- |
| PC memory relief and MacBook peak drop, MiB | Shows where memory pressure shifted |
| Launch delay and total completion time, seconds | Separates the wait for a window from the wait for a result |
| PC foreground response time, milliseconds | Checks whether the user’s original task actually benefits |
| CPU utilization, swap activity and network bytes on each host | Reveals additional work and transfer costs |
| Fallbacks, failures and recovery times | Shows how often the requested placement works |

Choose a repeatable foreground action before testing, such as opening the same local document and measuring time to first render. If you cannot measure that action consistently, leave responsiveness unreported. Lower memory use alone does not establish a smoother experience.

To estimate monitoring overhead, compare otherwise identical idle periods with collection enabled and disabled in an isolated test environment. Report it separately from the workload comparison.
