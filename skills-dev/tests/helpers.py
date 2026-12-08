"""Run a skill script on a JSON payload and return its parsed output."""
import json
import subprocess
import sys
from pathlib import Path

Q4 = Path(__file__).resolve().parent.parent / "q4-2026"


def run(skill, script, payload):
    p = subprocess.run([sys.executable, str(Q4 / skill / "scripts" / script)],
                       input=json.dumps(payload), capture_output=True, text=True)
    if p.returncode:
        raise AssertionError("%s exited %d: %s" % (script, p.returncode, p.stderr.strip()))
    return json.loads(p.stdout)
