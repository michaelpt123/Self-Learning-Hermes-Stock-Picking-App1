"""Run the locked MVP refresh after an XNYS close and check the resulting dashboard."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from datetime import UTC, date, datetime, timedelta
from io import StringIO

from mrie.mvp.config import ALL_SYMBOLS
from mrie.mvp.pipeline import RUN_ID_META_PATTERN
from mrie.paths import AUTHORIZED_ROOT, safe_read_text
from mrie.sources.calendar import XNYS_TIMEZONE, xnys_sessions


def target_session(now: datetime, *, verify_now: bool = False) -> date | None:
    """Allow automatic runs only from close + 30 minutes to New York midnight."""
    if now.utcoffset() is None:
        raise ValueError("The scheduler needs a timezone-aware clock")
    today = now.astimezone(XNYS_TIMEZONE).date()
    start = today - timedelta(days=14) if verify_now else today
    delay = timedelta() if verify_now else timedelta(minutes=30)
    for session in reversed(xnys_sessions(start, today)):
        if now >= session.close_time + delay:
            return session.session_date
    if verify_now:
        raise RuntimeError("No recently completed XNYS session found")
    return None


def _dashboard() -> tuple[str, str]:
    path = AUTHORIZED_ROOT / "reports/mvp/market-rotation-dashboard.html"
    html = safe_read_text(path, AUTHORIZED_ROOT, required=False) or ""
    match = RUN_ID_META_PATTERN.search(html)
    return (match[1] if match else "", html)


def _current(target: date) -> bool:
    """Check the same files that a clean checkout will have on the retry."""
    run_id, html = _dashboard()
    day = target.isoformat()
    if not run_id or f"Market data through</span><strong>{day}</strong>" not in html:
        return False
    root = AUTHORIZED_ROOT
    snapshot = root / "data/mvp/snapshots" / run_id
    report = root / "reports/mvp" / run_id
    marker = safe_read_text(snapshot / "complete.json", root, required=False)
    if not marker or marker != safe_read_text(report / "complete.json", root, required=False):
        return False
    try:
        complete = json.loads(marker)
        source = json.loads(safe_read_text(snapshot / "source.json", root, required=False) or "")
        analysis = json.loads(
            safe_read_text(snapshot / "analysis.json", root, required=False) or ""
        )
        market = safe_read_text(snapshot / "market.csv", root, required=False) or ""
        rows = csv.DictReader(StringIO(market))
        symbols = [row["symbol"] for row in rows if row["date"] == day]
        return (
            complete["status"] == "COMPLETE"
            and complete["run_id"] == source["run_id"] == run_id
            and complete["as_of"] == analysis["as_of_date"] == day
            and source["last_completed_session"] == source["last_session"] == day
            and source["completed_session_lag"] == 0
            and sorted(symbols) == sorted(ALL_SYMBOLS)
        )
    except (KeyError, TypeError, ValueError, csv.Error):
        return False


def _launch() -> int:
    previous, _ = _dashboard()
    launcher = AUTHORIZED_ROOT / "scripts/mvp_scheduled_refresh.py"
    result = subprocess.run([sys.executable, "-I", "-B", str(launcher)], cwd=AUTHORIZED_ROOT)
    if result.returncode:
        return result.returncode
    run_id, html = _dashboard()
    if not run_id or run_id == previous:
        print("The launcher did not publish a new dashboard.", file=sys.stderr)
        return 1
    report = AUTHORIZED_ROOT / "reports/mvp" / run_id / "dashboard.html"
    if html != safe_read_text(report, AUTHORIZED_ROOT, required=False):
        print("Latest dashboard differs from the completed run.", file=sys.stderr)
        return 1
    return 0


def run(now: datetime, *, verify_now: bool = False) -> int:
    target = target_session(now, verify_now=verify_now)
    if target is None:
        print("Skipped. Outside the XNYS post-close window.")
        return 0
    if not verify_now and _current(target):
        print(f"Skipped. Dashboard already covers {target}.")
        return 0
    print(f"Refreshing the dashboard for XNYS {target}.", flush=True)
    status = _launch()
    if status:
        return status
    if not _current(target):
        print(f"Incomplete or stale dashboard for XNYS {target}.", file=sys.stderr)
        return 1
    print(f"Verified dashboard and {len(ALL_SYMBOLS)} instruments for XNYS {target}.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify-now",
        action="store_true",
        help="Refresh the last completed session even on holidays.",
    )
    raise SystemExit(run(datetime.now(UTC), verify_now=parser.parse_args().verify_now))
