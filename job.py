"""Bounded deterministic CPU and memory workload."""

import hashlib
import sys


def workload(rows):
    # A deterministic batch of synthetic event IDs. No user files or network.
    import resource

    limit = 384 * 1024 * 1024
    hard = resource.getrlimit(resource.RLIMIT_AS)[1]
    if hard != resource.RLIM_INFINITY:
        limit = min(limit, hard)
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    ids = [(i * 2654435761) & 0xffffffff for i in range(rows)]
    ids.sort()
    digest = hashlib.sha256()
    for number in ids:
        digest.update(number.to_bytes(4, "big"))
    print(digest.hexdigest())


if __name__ == "__main__":
    workload(int(sys.argv[1]))
