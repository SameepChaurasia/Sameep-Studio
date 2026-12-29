#!/usr/bin/env python3
"""Studio-wide GPU lock: one GPU render at a time on this computer; a second job waits, it never fails.

  python tools/studio/gpu_lock.py run -- <command ...>    wait for the lock, run the command, release (exit code passed on)
  python tools/studio/gpu_lock.py status                  who holds it

  from gpu_lock import hold
  with hold('my render'):
      ...render...

The lock is logs/gpu.lock, created exclusively (O_EXCL) with the holder's PID, job and start time. A lock whose PID is no
longer running (a crashed or killed job) is stale and taken over. Waiting prints one line every 5 minutes.
"""
import contextlib
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

LOCK = Path(__file__).resolve().parents[2] / 'logs' / 'gpu.lock'


def alive(pid):
    out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout if os.name == 'nt' else ''
    if os.name == 'nt':
        return str(pid) in out
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def holder():
    try:
        return json.loads(LOCK.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def acquire(job, poll=10):
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    said = 0.0
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump({'pid': os.getpid(), 'job': job, 'since': dt.datetime.now().isoformat(timespec='seconds')}, f)
            return
        except FileExistsError:
            h = holder()
            if h is None or not alive(h.get('pid', -1)):   # stale: its job is gone
                with contextlib.suppress(OSError):
                    LOCK.unlink()
                continue
            if time.time() - said > 300:
                print(f'  GPU busy ({h["job"]}, PID {h["pid"]}, since {h["since"]}) -> {job} waits', flush=True)
                said = time.time()
            time.sleep(poll)


def release():
    h = holder()
    if h and h.get('pid') == os.getpid():
        with contextlib.suppress(OSError):
            LOCK.unlink()


@contextlib.contextmanager
def hold(job):
    acquire(job)
    try:
        yield
    finally:
        release()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'status':
        h = holder()
        print('free' if not h or not alive(h.get('pid', -1)) else f"held by {h['job']} (PID {h['pid']}) since {h['since']}")
        return 0
    if len(sys.argv) > 2 and sys.argv[1] == 'run':
        cmd = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[2:]
        with hold(' '.join(cmd)[:120]):
            return subprocess.run(cmd, shell=os.name == 'nt').returncode
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main())
