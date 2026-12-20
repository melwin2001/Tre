"""Logging that is readable in a terminal AND in GitHub Actions (collapsible groups, annotations). Everything flushes immediately."""
import contextlib, os, sys, time

T0 = time.time()
IN_ACTIONS = os.environ.get("GITHUB_ACTIONS") == "true"

def _p(s: str):
    sys.stdout.write(s + "\n"); sys.stdout.flush()

def log(stage: str, msg: str):
    for line in str(msg).splitlines() or [""]:
        _p(f"[{time.time() - T0:7.1f}s] [{stage}] {line}")

def warn(stage: str, msg: str):
    log(stage, f"WARNING: {msg}")
    if IN_ACTIONS: _p(f"::warning title={stage}::{str(msg).splitlines()[0][:200]}")

def error(stage: str, msg: str):
    log(stage, f"ERROR: {msg}")
    if IN_ACTIONS: _p(f"::error title={stage}::{str(msg).splitlines()[0][:200]}")

@contextlib.contextmanager
def group(title: str):
    t = time.time()
    _p(f"::group::{title}" if IN_ACTIONS else f"\n{'=' * 8} {title} {'=' * 8}")
    try:
        yield
    finally:
        _p(f"[{time.time() - T0:7.1f}s] finished '{title}' in {time.time() - t:.1f}s")
        if IN_ACTIONS: _p("::endgroup::")
