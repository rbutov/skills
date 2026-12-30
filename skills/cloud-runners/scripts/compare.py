"""Compare successful, matched macOS /usr/bin/time -l measurements offline."""

import argparse
from pathlib import Path
import re
from statistics import median


def read_sample(path):
    text = path.read_text(encoding="utf-8")
    times = re.findall(r"^\s*([0-9]+\.\d+) real\s+([0-9]+\.\d+) user\s+([0-9]+\.\d+) sys\s*$", text, re.M)
    memory = re.findall(r"^\s*(\d+)\s+maximum resident set size\s*$", text, re.M)
    if len(times) != 1 or len(memory) != 1 or "terminated abnormally" in text:
        raise ValueError(f"Expected one complete macOS time -l result in {path}")
    wall, user, system = map(float, times[0])
    return wall, user + system, int(memory[0]) / 2**20


def compare(local, cloud):
    if not local or len(local) != len(cloud):
        raise ValueError("Provide equal numbers of completed local and cloud samples")
    paths = [p.resolve() for p in local + cloud]
    if len(set(paths)) != len(paths):
        raise ValueError("Use a distinct measurement file for each sample")
    rows = [f"Median of {len(local)} sample(s) per route. Change relative to local.",
            "| Metric | Local | Cloud client | Change |", "| --- | ---: | ---: | ---: |"]
    groups = [list(zip(*(read_sample(p) for p in group))) for group in (local, cloud)]
    for name, left, right in zip(("Wall seconds", "CPU seconds", "Peak RSS MiB"), *groups):
        before, after = median(left), median(right)
        change = f"{(after / before - 1):+.1%}" if before else "n/a"
        rows.append(f"| {name} | {before:.2f} | {after:.2f} | {change} |")
    return "\n".join(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for lane in ("local", "cloud"):
        parser.add_argument("--" + lane, type=Path, nargs="+", required=True)
    args = parser.parse_args()
    try:
        print(compare(args.local, args.cloud))
    except (ValueError, OSError) as error:
        parser.error(str(error))
