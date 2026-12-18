"""USPM Code Cartographer - a read-only GUI over Gemini CLI.

Python standard library only. Double-click start.bat to run.
It opens http://127.0.0.1:8765 in your browser (local only, nothing is exposed).
"""
import json
import re
import shutil
import subprocess
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_FILE = HERE / "config.json"
PROMPTS = HERE / "prompts"
OUT = HERE / "output"
PORT = 8765
ACTIONS = ("card", "map", "links", "ask")
JOBS = {}
LOCK = threading.Lock()


# ---------- config ----------
def load_config():
    with open(CONFIG_FILE, encoding="utf-8") as f:
        return json.load(f)


def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


# ---------- prompts ----------
def build_prompt(cfg, module, action, question):
    rules = (PROMPTS / "rules.md").read_text(encoding="utf-8")
    task = (PROMPTS / f"{action}.md").read_text(encoding="utf-8")
    modules = cfg.get("modules", {})
    others = ", ".join(f"{m} (folder: {p})" for m, p in modules.items() if m != module) or "none"
    task = (task.replace("{{MODULE}}", module)
                .replace("{{FOLDER}}", modules.get(module, "."))
                .replace("{{OTHERS}}", others)
                .replace("{{QUESTION}}", question or ""))
    return rules + "\n\n" + task


def extract_json(text):
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("Gemini's answer had no JSON in it. Open output/logs to see what it said.")
    return json.loads(text[start:end + 1])


# ---------- citation checker (the anti-hallucination guard) ----------
CITE_RE = re.compile(r"^(.+?):(\d+)(?:\s*-\s*\d+)?$")


def check_cite(cfg, module, cite):
    m = CITE_RE.match(str(cite).strip())
    if not m:
        return False
    rel = m.group(1).strip().replace("\\", "/").lstrip("./")
    line = int(m.group(2))
    root = Path(cfg["codebase_root"])
    for base in (root, root / cfg.get("modules", {}).get(module, "")):
        p = base / rel
        if p.is_file():
            try:
                with open(p, "rb") as f:
                    count = sum(1 for _ in f)
            except OSError:
                return False
            return 1 <= line <= max(count, 1)
    return False


def verify(node, cfg, module):
    """Walk the JSON and add verified: true/false next to every cite."""
    if isinstance(node, dict):
        if isinstance(node.get("cite"), str) and node["cite"].strip():
            node["verified"] = check_cite(cfg, module, node["cite"])
        for v in node.values():
            verify(v, cfg, module)
    elif isinstance(node, list):
        for v in node:
            verify(v, cfg, module)


# ---------- saving ----------
def save_result(result):
    folder = OUT / result["module"]
    folder.mkdir(parents=True, exist_ok=True)
    if result["action"] == "ask":
        path = folder / "ask.json"
        history = []
        if path.exists():
            history = json.loads(path.read_text(encoding="utf-8"))
        history.insert(0, result)
        path.write_text(json.dumps(history[:50], indent=2), encoding="utf-8")
    else:
        (folder / f"{result['action']}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


def load_saved():
    saved = {}
    if not OUT.exists():
        return saved
    for folder in OUT.iterdir():
        if not folder.is_dir() or folder.name == "logs":
            continue
        entry = {}
        for action in ACTIONS:
            p = folder / f"{action}.json"
            if p.exists():
                try:
                    entry[action] = json.loads(p.read_text(encoding="utf-8"))
                except ValueError:
                    pass
        saved[folder.name] = entry
    return saved


# ---------- running Gemini ----------
def gemini_command(cfg):
    cmd = list(cfg.get("gemini_command") or ["gemini"])
    cmd[0] = shutil.which(cmd[0]) or cmd[0]
    return cmd


def run_job(job_id, module, action, question):
    job = JOBS[job_id]
    try:
        cfg = load_config()
        root = Path(cfg.get("codebase_root", ""))
        if not root.is_dir():
            raise RuntimeError(f"Codebase folder not found: {root}. Open Settings and set it.")
        prompt = build_prompt(cfg, module, action, question)
        cmd = gemini_command(cfg)
        if cfg.get("prompt_via", "stdin") == "stdin":
            cmd += ["-p", "Follow the instructions given on standard input exactly."]
            stdin = prompt
        else:
            cmd += ["-p", prompt]
            stdin = None
        proc = subprocess.run(
            cmd, input=stdin, capture_output=True, text=True, encoding="utf-8",
            errors="replace", cwd=str(root), timeout=int(cfg.get("timeout_seconds", 600)),
        )
        logs = OUT / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        (logs / f"{stamp}-{module}-{action}.txt").write_text(
            f"PROMPT:\n{prompt}\n\nSTDOUT:\n{proc.stdout}\n\nSTDERR:\n{proc.stderr}", encoding="utf-8")
        if proc.returncode != 0 and not proc.stdout.strip():
            raise RuntimeError("Gemini stopped with an error: " + (proc.stderr.strip()[-400:] or "no details"))
        data = extract_json(proc.stdout)
        verify(data, cfg, module)
        result = {"module": module, "action": action, "question": question,
                  "created": time.strftime("%Y-%m-%d %H:%M"), "data": data}
        save_result(result)
        job.update(status="done", result=result)
    except FileNotFoundError:
        job.update(status="error", error="Couldn't start Gemini CLI. Check that it's installed, or put its full path in config.json under gemini_command.")
    except subprocess.TimeoutExpired:
        job.update(status="error", error="Gemini took too long. Try a smaller module folder or raise timeout_seconds in Settings.")
    except Exception as e:  # shown to the user in the GUI
        job.update(status="error", error=str(e))


# ---------- web server ----------
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (HERE / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            self.send_json({"config": load_config(), "saved": load_saved()})
        elif self.path.startswith("/api/job?id="):
            job = JOBS.get(self.path.split("=", 1)[1])
            self.send_json(job or {"status": "error", "error": "Unknown job"})
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        try:
            body = self.read_body()
        except ValueError:
            return self.send_json({"error": "Bad request"}, 400)
        if self.path == "/api/run":
            module, action = body.get("module"), body.get("action")
            question = (body.get("question") or "").strip()
            if action not in ACTIONS or module not in load_config().get("modules", {}):
                return self.send_json({"error": "Pick a module and an action first."}, 400)
            if action == "ask" and not question:
                return self.send_json({"error": "Type a question first."}, 400)
            job_id = uuid.uuid4().hex[:8]
            with LOCK:
                JOBS[job_id] = {"status": "running", "started": time.time()}
            threading.Thread(target=run_job, args=(job_id, module, action, question), daemon=True).start()
            self.send_json({"job": job_id})
        elif self.path == "/api/config":
            cfg = load_config()
            cfg["codebase_root"] = body.get("codebase_root", cfg.get("codebase_root", ""))
            if isinstance(body.get("modules"), dict):
                cfg["modules"] = {k.strip(): v.strip() for k, v in body["modules"].items() if k.strip()}
            save_config(cfg)
            self.send_json({"ok": True, "config": cfg})
        else:
            self.send_json({"error": "Not found"}, 404)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"USPM Cartographer is running at {url}  (close this window to stop)")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    server.serve_forever()


if __name__ == "__main__":
    main()
