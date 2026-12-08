import contextlib
import fcntl
import json
import os
import signal
import subprocess
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

TOKEN = os.environ.get("BOT_CTRL_TOKEN", "CHANGE_ME_TOKEN")
PORT = int(os.environ.get("BOT_CTRL_PORT", "8787"))
PY_BIN = "/Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python"
LOCK_DIR = Path("/tmp/robot_v2_locks")
LOCK_DIR.mkdir(parents=True, exist_ok=True)

BOTS = {
    "relay": {
        "script": "/path/to/robot_v2_demo/relay/relay_main.py",
        "cwd": "/path/to/robot_v2_demo/relay",
        "log": "/path/to/robot_v2_demo/relay/relay_live.log",
    },
    "demoplat": {
        "script": "/path/to/robot_v2_demo/demoplat/demo_check_bot.py",
        "cwd": "/path/to/robot_v2_demo/demoplat",
        "log": "/path/to/robot_v2_demo/demoplat/choice_live.log",
    },
}

@contextlib.contextmanager
def bot_lock(bot_key: str):
    lock_path = LOCK_DIR / f"{bot_key}.lock"
    with open(lock_path, "w", encoding="utf-8") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)

def find_pids(script_path: str):
    out = subprocess.check_output(["ps", "-eo", "pid=,args="], text=True)
    pids = []
    for line in out.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and script_path in parts[1] and "remote_switch.py" not in parts[1]:
            pids.append(int(parts[0]))
    return pids

def stop_bot_locked(script: str):
    pids = find_pids(script)
    for pid in pids:
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGTERM)
    deadline = time.time() + 5.0
    while time.time() < deadline:
        if not find_pids(script):
            break
        time.sleep(0.2)
    for pid in find_pids(script):
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
    time.sleep(0.3)
    return find_pids(script)

def action_bot(bot_key: str, act: str):
    cfg = BOTS[bot_key]
    script = cfg["script"]
    if act == "status":
        pids = find_pids(script)
        return {"bot": bot_key, "running": bool(pids), "pids": pids}
    with bot_lock(bot_key):
        if act == "stop":
            rem = stop_bot_locked(script)
            return {"bot": bot_key, "status": "stopped", "pids": rem}
        if act == "start":
            pids = find_pids(script)
            if pids:
                return {"bot": bot_key, "status": "already_running", "pids": pids}
            with open(cfg["log"], "a", encoding="utf-8") as log_f:
                subprocess.Popen(
                    [PY_BIN, "-u", script],
                    cwd=cfg["cwd"],
                    stdout=log_f,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL,
                    start_new_session=True,
                )
            time.sleep(1.5)
            return {"bot": bot_key, "status": "started", "pids": find_pids(script)}
    return {"error": "unknown_action"}

class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, payload: dict):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        token = qs.get("token", [""])[0] or self.headers.get("X-Token")
        if token != TOKEN:
            self._send(401, {"error": "unauthorized"})
            return
        parts = [x for x in parsed.path.strip("/").split("/") if x]
        if len(parts) == 2 and parts[0] in BOTS and parts[1] in ("status", "start", "stop"):
            self._send(200, action_bot(parts[0], parts[1]))
        else:
            self._send(404, {"error": "not_found", "usage": "/<relay|demoplat>/<status|start|stop>?token=..."})

    def log_message(self, fmt, *args):
        return

if __name__ == "__main__":
    print(f"REMOTE_SWITCH_LISTENING on 203.0.113.10:{PORT}")
    ThreadingHTTPServer(("203.0.113.10", PORT), Handler).serve_forever()
