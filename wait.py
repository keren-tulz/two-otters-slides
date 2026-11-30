#!/usr/bin/env python3
"""Sleep until tonight's slot, so a post lands on time.

GitHub's scheduler starts runs hours late or not at all, which put posts on the
profile at midnight instead of 20:00. A late start cannot be fixed, but an early
one can be held: the workflow is started several times in the afternoon, and
whichever start GitHub honours waits here until the exact minute.

Prints the number of seconds slept. Does nothing if the next post is more than
MAX_WAIT away, or if something is already overdue.
"""
import datetime
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).parent
MAX_WAIT = 5 * 3600 + 20 * 60          # a job may run six hours in all


def pending():
    done = json.loads((HERE / "published.json").read_text())
    for p in json.loads((HERE / "schedule.json").read_text()):
        if str(p["post"]) not in done:
            yield p["at"], f"post {p['post']}"
    reels = HERE / "reels.json"
    if reels.exists():
        for r in json.loads(reels.read_text()):
            if f"reel:{r['id']}" not in done:
                yield r["at"], f"reel {r['id']}"


now = datetime.datetime.now(datetime.timezone.utc)
ahead = sorted((datetime.datetime.fromisoformat(at), what) for at, what in pending())
if any(at <= now and what.startswith("post") for at, what in ahead):
    print("a carousel is already overdue, not waiting")
    sys.exit(0)
ahead = [(at, what) for at, what in ahead if at > now]
if not ahead:
    print("nothing scheduled")
    sys.exit(0)
at, what = ahead[0]
gap = (at - now).total_seconds()
if gap > MAX_WAIT:
    print(f"{what} is {gap / 3600:.1f} hours away, not waiting")
    sys.exit(0)
print(f"holding {gap / 60:.0f} minutes for {what} at {at:%H:%M} UTC", flush=True)
if "--dry" not in sys.argv:
    time.sleep(gap + 3)
