"""Diagnose report freshness from synthetic run and refresh records."""
import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path


def read_time(value):
    timestamp = datetime.fromisoformat(value)
    if timestamp.tzinfo is None:
        raise ValueError("Timestamps must include a timezone.")
    return timestamp


def diagnose(record):
    checked = read_time(record["checked_at"])
    refresh = record.get("last_refresh_at")
    run = record.get("latest_run") or {}
    previous = read_time(refresh) if refresh else None
    if previous and previous > checked:
        raise ValueError("Refresh time cannot be later than the check time.")
    stale = previous is None or checked - previous > timedelta(hours=record["max_age_hours"])
    status = run.get("status", "unknown")
    if not refresh:
        answer = "No successful refresh timestamp is available."
    elif stale and status == "failed":
        answer = "The data is stale and the latest run failed. Inspect its task logs for the cause."
    elif stale:
        answer = "The data is stale. The available run evidence does not establish the cause."
    else:
        answer = "The last recorded refresh is within the expected window."
    return {"answer": answer, "freshness": "unknown" if not refresh else "stale" if stale else "current",
            "evidence": {"run_id": run.get("id"), "run_status": status, "last_refresh_at": refresh,
                         "checked_at": record["checked_at"]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("sample.json"))
    args = parser.parse_args()
    print(json.dumps(diagnose(json.loads(args.input.read_text(encoding="utf-8"))), indent=2))
