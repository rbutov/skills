"""Read one GitHub Actions attempt from stdin and report observed intervals in seconds."""

import argparse
from datetime import datetime
import json
import sys


def timestamp(value):
    if value is None:
        return None
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError("Timestamps need a UTC offset")
    return instant


def interval(start, end):
    if start is None or end is None:
        return None
    seconds = (end - start).total_seconds()
    if seconds < 0:
        raise ValueError("Job timestamps are out of order")
    return seconds


def summarize(payload, gate=None, needs=()):
    pages = payload if isinstance(payload, list) else [payload]
    jobs = [job for page in pages for job in page["jobs"]]
    if not jobs:
        raise ValueError("No jobs returned. Check the workflow status and access.")
    if any(page.get("total_count", len(jobs)) != len(jobs) for page in pages):
        raise ValueError("Incomplete or changing pages. Fetch all pages for one attempt.")
    if len({j["id"] for j in jobs}) != len(jobs):
        raise ValueError("Duplicate job IDs")
    for key in ("run_id", "run_attempt"):
        if len({j.get(key) for j in jobs}) > 1:
            raise ValueError("Mixed runs or attempts")

    records = []
    by_name = {}
    starts, ends = [], []
    for job in jobs:
        name = job["name"]
        skipped = job.get("conclusion") == "skipped"
        created = timestamp(job.get("created_at"))
        start = timestamp(job.get("started_at"))
        end = timestamp(job.get("completed_at"))
        by_name.setdefault(name, []).append((created, start, end, skipped))
        if not skipped:
            starts.append(created)
            ends.append(end)
        records.append({
            "id": job["id"], "name": name, "state": job.get("conclusion") or job.get("status"),
            "before_start_s": None if skipped else interval(created, start),
            "in_job_s": None if skipped else interval(start, end),
        })

    result = {"jobs": records, "job_span_s": None}
    if starts and all(starts) and all(ends):
        result["job_span_s"] = interval(min(starts), max(ends))
    if gate is None and not needs:
        return result
    if not gate or not needs or gate in needs or len(set(needs)) != len(needs):
        raise ValueError("Provide --gate and its distinct prerequisites with --needs")
    if any(len(by_name.get(name, [])) != 1 for name in [gate, *needs]):
        raise ValueError("Missing or ambiguous job name")

    created, start, _, skipped = by_name[gate][0]
    ready = [created] + [by_name[name][0][2] for name in needs]
    result["after_prerequisites_s"] = None
    if not skipped and start and all(ready):
        result["after_prerequisites_s"] = interval(max(ready), start)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gate")
    parser.add_argument("--needs", action="append", default=[])
    args = parser.parse_args()
    try:
        report = summarize(json.load(sys.stdin), args.gate, args.needs)
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        parser.error(f"Invalid jobs input or dependencies: {error}")
    print(json.dumps(report, indent=2))
