import base64
import datetime
import http.server
import json
import os
import socketserver
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROGRESS_FILE = os.path.join(BASE_DIR, "progress.json")
GEMINI_CONFIG_FILE = os.path.join(BASE_DIR, "gemini_config.json")
AI_CACHE_FILE = os.path.join(BASE_DIR, "data", "ai_solutions_cache.json")
AI_CHATS_FILE = os.path.join(BASE_DIR, "data", "ai_chats.json")
PYQS_FILE = os.path.join(BASE_DIR, "data", "pyqs_tagged.json")
SOLVED_FILE = os.path.join(BASE_DIR, "data", "solved_pyqs.json")
TOPICS_FILE = os.path.join(BASE_DIR, "data", "topics.json")

PROGRESS_LOCK = threading.Lock()
GEMINI_CONFIG_LOCK = threading.Lock()
AI_CACHE_LOCK = threading.Lock()
AI_CHATS_LOCK = threading.Lock()


def default_progress():
    return {
        "version": 1,
        "hours_logged": 0.0,
        "topic_status": {},
        "topic_confidence": {},
        "pattern_checks": {},
        "day_completed": {},
        "day_hours": {},
        "pyq_status": {},
        "pyq_attempts": {},
        "pyq_notes": {},
        "mock_scores": [],
        "last_topic_id": "pds_c_rec",
    }


def _read_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default


def _write_json_atomic(path, data):
    os.makedirs(os.path.dirname(path) or BASE_DIR, exist_ok=True)
    tmp_path = f"{path}.{threading.get_ident()}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, path)


def load_progress():
    with PROGRESS_LOCK:
        data = _read_json(PROGRESS_FILE, None)
        if isinstance(data, dict):
            base = default_progress()
            base.update(data)
            return base
        return default_progress()


def save_progress(data):
    with PROGRESS_LOCK:
        _write_json_atomic(PROGRESS_FILE, data)


def load_gemini_config():
    with GEMINI_CONFIG_LOCK:
        cfg = _read_json(GEMINI_CONFIG_FILE, {})
        return {
            "api_key": cfg.get("api_key", ""),
            "model": cfg.get("model", "gemini-2.5-flash"),
        }


def save_gemini_config(api_key, model):
    with GEMINI_CONFIG_LOCK:
        _write_json_atomic(
            GEMINI_CONFIG_FILE,
            {"api_key": api_key.strip(), "model": (model or "gemini-2.5-flash").strip()},
        )


def load_ai_cache():
    with AI_CACHE_LOCK:
        return _read_json(AI_CACHE_FILE, {})


def save_ai_cache(cache):
    with AI_CACHE_LOCK:
        _write_json_atomic(AI_CACHE_FILE, cache)


def ai_chat_context_key(qid=None, topic_id=None):
    if qid:
        return f"q:{qid}"
    if topic_id:
        return f"topic:{topic_id}"
    return "general"


def load_ai_chats():
    with AI_CHATS_LOCK:
        data = _read_json(AI_CHATS_FILE, {})
        return data if isinstance(data, dict) else {}


def save_ai_chats(chats):
    with AI_CHATS_LOCK:
        _write_json_atomic(AI_CHATS_FILE, chats)


def clear_ai_chat_thread(context_key):
    with AI_CHATS_LOCK:
        chats = _read_json(AI_CHATS_FILE, {})
        if not isinstance(chats, dict):
            chats = {}
        existed = context_key in chats
        if existed:
            del chats[context_key]
            _write_json_atomic(AI_CHATS_FILE, chats)
        return existed


def is_blocked_static_path(url_path):
    clean = urllib.parse.unquote(url_path).split("?", 1)[0].replace("\\", "/").lstrip("/")
    if not clean:
        return False
    norm = os.path.normpath(clean).replace("\\", "/").lower()
    if norm in ("", "."):
        return False
    if norm.startswith("..") or "/../" in norm:
        return True
    parts = [p for p in norm.split("/") if p]
    if any(p.startswith(".") for p in parts):
        return True
    blocked_exact = {"gemini_config.json", "progress.json", "server.py", "start_gate_tracker.bat"}
    if norm in blocked_exact or parts[0] == "scripts" or norm.endswith(".tmp"):
        return True
    return False


def call_gemini_api(api_key, model, contents, system_instruction=None, response_mime=None, max_output_tokens=None):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
    body = {"contents": contents}
    if system_instruction:
        body["systemInstruction"] = {"parts": [{"text": system_instruction}]}
    gen_cfg = {"temperature": 0.2}
    if response_mime:
        gen_cfg["responseMimeType"] = response_mime
    if max_output_tokens is not None:
        gen_cfg["maxOutputTokens"] = max_output_tokens
    body["generationConfig"] = gen_cfg

    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(err_body)
            msg = err_json.get("error", {}).get("message", err_body)
        except Exception:
            msg = err_body
        raise RuntimeError(f"Gemini API HTTP {e.code}: {msg}")
    except Exception as e:
        raise RuntimeError(f"Network error calling Gemini: {e}")

    candidates = raw.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini returned no candidates.")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts).strip()
    if not text:
        raise RuntimeError("Gemini returned an empty response.")
    return text


def verify_gemini_config(api_key, model):
    key = (api_key or "").strip()
    if not key:
        raise ValueError("No Gemini API key entered. Please enter a valid key.")
    if any(ch.isspace() for ch in key):
        raise ValueError("Invalid API key format: remove any spaces or line breaks.")
    if len(key) < 20:
        raise ValueError("Invalid API key format: key looks too short. Copy the full key from Google AI Studio.")
    target_model = (model or "gemini-2.5-flash").strip()
    call_gemini_api(
        key,
        target_model,
        [{"role": "user", "parts": [{"text": "Reply with OK"}]}],
        max_output_tokens=8,
    )
    return target_model


def encode_image_part(rel_path):
    if not rel_path:
        return None
    full = os.path.join(BASE_DIR, rel_path.replace("/", os.sep))
    if not os.path.exists(full):
        return None
    with open(full, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": "image/png", "data": b64}}


def list_gemini_models(api_key):
    default_models = [
        {"id": "gemini-2.5-flash", "label": "gemini-2.5-flash (Fast & Vision-ready — Recommended)"},
        {"id": "gemini-2.5-pro", "label": "gemini-2.5-pro (Deepest Reasoning for Hard 2-Markers)"},
        {"id": "gemini-2.0-flash", "label": "gemini-2.0-flash"},
    ]
    if not api_key:
        return default_models
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={urllib.parse.quote(api_key)}"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        out = []
        seen = set()
        for m in raw.get("models", []):
            methods = m.get("supportedGenerationMethods") or []
            if "generateContent" not in methods:
                continue
            mid = m.get("name", "").replace("models/", "")
            if not mid or not mid.startswith("gemini-"):
                continue
            if "embedding" in mid or "imagen" in mid or "veo" in mid or "tts" in mid:
                continue
            if mid in seen:
                continue
            seen.add(mid)
            disp = m.get("displayName") or mid
            out.append({"id": mid, "label": f"{mid} ({disp})"})
        if out:
            return out
    except Exception:
        pass
    return default_models


def solve_question_with_gemini(qid, force=False):
    if not force:
        with AI_CACHE_LOCK:
            cache = _read_json(AI_CACHE_FILE, {})
            if qid in cache:
                return cache[qid], True

    cfg = load_gemini_config()
    if not cfg["api_key"]:
        raise PermissionError("Gemini API key is not configured yet.")

    pyqs = {q["id"]: q for q in _read_json(PYQS_FILE, [])}
    q = pyqs.get(qid)
    if not q:
        raise KeyError(f"Question {qid} not found.")

    parts = []
    img_part = encode_image_part(q.get("image"))
    if img_part:
        parts.append(img_part)

    prompt = (
        f"Solve this GATE Computer Science ({q['set']} {q['year']} Q.{q['qnum']}, {q['marks']} marks, type: {q['type']}) question carefully.\n"
        f"Extracted text (verify against the attached image, especially diagrams/equations):\n{q['text']}\n\n"
        "Return a valid JSON object with these exact keys:\n"
        '- "answer": for MCQ a single uppercase letter like "A"; for MSQ an array of uppercase letters like ["A","C"]; for NAT a numeric/short string like "42" or "3.50".\n'
        '- "pattern": short 3-6 word topic pattern label.\n'
        '- "trick": 1-2 sentence GATE shortcut / fast elimination trick or common trap warning.\n'
        '- "solution_steps": array of 3-6 clear, rigorous step-by-step strings explaining why the answer is right (and why wrong options fail if MCQ/MSQ).\n'
    )
    parts.append({"text": prompt})

    raw_text = call_gemini_api(
        cfg["api_key"],
        cfg["model"],
        [{"role": "user", "parts": parts}],
        system_instruction="You are an expert GATE CS/IT rank-1 mentor. Be mathematically exact and verify every option carefully.",
        response_mime="application/json",
    )

    # Strip accidental markdown fences if present
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

    parsed = json.loads(cleaned)
    entry = {
        "qid": qid,
        "pattern": str(parsed.get("pattern", "AI Generated Solution")),
        "answer": parsed.get("answer", ""),
        "trick": str(parsed.get("trick", "")),
        "solution_steps": parsed.get("solution_steps", []),
        "source": "gemini",
        "model": cfg["model"],
    }
    if not isinstance(entry["solution_steps"], list):
        entry["solution_steps"] = [str(entry["solution_steps"])]

    with AI_CACHE_LOCK:
        cache = _read_json(AI_CACHE_FILE, {})
        cache[qid] = entry
        _write_json_atomic(AI_CACHE_FILE, cache)
    return entry, False


def _utc_now_iso():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def chat_with_gemini(payload):
    cfg = load_gemini_config()
    if not cfg["api_key"]:
        raise PermissionError("Gemini API key is not configured yet.")

    messages = payload.get("messages", [])
    qid = payload.get("qid") or None
    topic_id = payload.get("topic_id") or None
    ctx_key = ai_chat_context_key(qid, topic_id)

    sys_parts = [
        "You are an encouraging, crystal-clear GATE CS 2027 rank-1 AI Tutor helping a student maximize their score for PSU/government job calls.",
        "Keep answers clear, structured, exam-oriented, and highlight shortcuts and common GATE traps.",
    ]

    context_parts = []
    if qid:
        pyqs = {q["id"]: q for q in _read_json(PYQS_FILE, [])}
        solved = _read_json(SOLVED_FILE, {})
        ai_cache = load_ai_cache()
        q = pyqs.get(qid)
        if q:
            img_part = encode_image_part(q.get("image"))
            if img_part:
                context_parts.append(img_part)
            ctx_txt = f"Active Question ({qid}, {q['marks']} marks, {q['type']}):\n{q['text']}\n"
            sol = solved.get(qid) or ai_cache.get(qid)
            if sol:
                ctx_txt += f"\nKnown Answer: {sol.get('answer')}\nTrick: {sol.get('trick')}\nSteps: {json.dumps(sol.get('solution_steps', []))}\n"
            context_parts.append({"text": ctx_txt})
    elif topic_id:
        topics = {t["id"]: t for t in _read_json(TOPICS_FILE, [])}
        t = topics.get(topic_id)
        if t:
            sys_parts.append(f"Current Topic Context: {t['section_name']} -> {t['title']}. Concepts: {json.dumps(t['concepts'])}")

    # Normalize turns so consecutive messages of the same role are merged cleanly for Gemini
    normalized = []
    for m in messages:
        role = "model" if m.get("role") == "model" else "user"
        txt = str(m.get("text", "")).strip()
        if not txt:
            continue
        if normalized and normalized[-1]["role"] == role:
            normalized[-1]["text"] += "\n\n" + txt
        else:
            normalized.append({
                "role": role,
                "text": txt,
                "timestamp": m.get("timestamp") or _utc_now_iso(),
                **({"model": m["model"]} if m.get("model") else {}),
            })

    if not normalized or normalized[-1]["role"] != "user":
        raise ValueError("Chat payload must end with a non-empty user message.")

    contents = []
    for idx, m in enumerate(normalized):
        parts = []
        if idx == 0 and m["role"] == "user" and context_parts:
            parts.extend(context_parts)
        parts.append({"text": m["text"]})
        contents.append({"role": m["role"], "parts": parts})

    reply = call_gemini_api(
        cfg["api_key"],
        cfg["model"],
        contents,
        system_instruction="\n".join(sys_parts),
    )

    model_msg = {
        "role": "model",
        "text": reply,
        "model": cfg["model"],
        "timestamp": _utc_now_iso(),
    }
    saved_thread = normalized + [model_msg]

    with AI_CHATS_LOCK:
        chats = _read_json(AI_CHATS_FILE, {})
        if not isinstance(chats, dict):
            chats = {}
        chats[ctx_key] = {
            "context_key": ctx_key,
            "qid": qid,
            "topic_id": topic_id,
            "updated_at": _utc_now_iso(),
            "messages": saved_thread,
        }
        _write_json_atomic(AI_CHATS_FILE, chats)

    return reply, ctx_key, chats[ctx_key]


class GateTrackerHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _send_json(self, status, obj):
        payload = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > 10 * 1024 * 1024:
            raise ValueError("Request payload too large.")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8")) if raw else {}

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/progress":
            return self._send_json(200, load_progress())
        if parsed.path == "/api/ai-cache":
            return self._send_json(200, load_ai_cache())
        if parsed.path == "/api/ai-chats":
            return self._send_json(200, load_ai_chats())
        if parsed.path == "/api/gemini/config":
            cfg = load_gemini_config()
            key = cfg["api_key"]
            masked = (key[:4] + "..." + key[-4:]) if len(key) > 10 else ("set" if key else "")
            return self._send_json(200, {"configured": bool(key), "masked_key": masked, "model": cfg["model"]})
        if parsed.path == "/api/gemini/models":
            cfg = load_gemini_config()
            return self._send_json(200, {"models": list_gemini_models(cfg["api_key"])})
        if parsed.path == "/api/health":
            return self._send_json(200, {"status": "ok"})
        if parsed.path == "/favicon.ico" and not os.path.exists(os.path.join(BASE_DIR, "favicon.ico")):
            self.send_response(204)
            self.end_headers()
            return
        if is_blocked_static_path(parsed.path):
            return self._send_json(403, {"ok": False, "error": "Access denied"})
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/progress":
            try:
                data = self._read_json_body()
                save_progress(data)
                return self._send_json(200, {"ok": True})
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if parsed.path == "/api/gemini/config":
            try:
                body = self._read_json_body()
                cfg = load_gemini_config()
                model = (body.get("model") or cfg["model"] or "gemini-2.5-flash").strip()
                if body.get("clear_key"):
                    save_gemini_config("", model)
                    return self._send_json(200, {"ok": True, "configured": False, "model": model, "cleared": True})
                typed_key = body.get("api_key", "").strip()
                new_key = typed_key if typed_key else cfg["api_key"]
                if not new_key:
                    return self._send_json(400, {"ok": False, "error": "No Gemini API key entered. Please enter your API key before saving."})
                verify_gemini_config(new_key, model)
                save_gemini_config(new_key, model)
                return self._send_json(200, {"ok": True, "configured": True, "verified": True, "model": model})
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if parsed.path == "/api/gemini/solve":
            try:
                body = self._read_json_body()
                qid = body.get("qid", "")
                force = bool(body.get("force", False))
                entry, cached = solve_question_with_gemini(qid, force=force)
                return self._send_json(200, {"ok": True, "solution": entry, "cached": cached})
            except PermissionError as e:
                return self._send_json(401, {"ok": False, "needs_key": True, "error": str(e)})
            except Exception as e:
                return self._send_json(500, {"ok": False, "error": str(e)})

        if parsed.path == "/api/gemini/chat":
            try:
                body = self._read_json_body()
                reply, ctx_key, thread = chat_with_gemini(body)
                return self._send_json(200, {"ok": True, "reply": reply, "context_key": ctx_key, "thread": thread})
            except PermissionError as e:
                return self._send_json(401, {"ok": False, "needs_key": True, "error": str(e)})
            except Exception as e:
                return self._send_json(500, {"ok": False, "error": str(e)})

        if parsed.path == "/api/ai-chats/clear":
            try:
                body = self._read_json_body()
                ctx_key = body.get("context_key") or ai_chat_context_key(body.get("qid"), body.get("topic_id"))
                cleared = clear_ai_chat_thread(ctx_key)
                return self._send_json(200, {"ok": True, "context_key": ctx_key, "cleared": cleared})
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        self.send_error(404, "Not found")

    def log_message(self, format, *args):
        first = str(args[0]) if args else ""
        if "/api/" in first or (args and isinstance(args[0], int)):
            super().log_message(format, *args)


class ReusableTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True


def _is_tracker_alive(url):
    try:
        with urllib.request.urlopen(f"{url}/api/health", timeout=1.5) as resp:
            return resp.status == 200
    except Exception:
        return False


if __name__ == "__main__":
    port = 8765
    open_browser = True
    if "--port" in sys.argv:
        idx = sys.argv.index("--port")
        port = int(sys.argv[idx + 1])
    if "--no-browser" in sys.argv:
        open_browser = False
    url = f"http://127.0.0.1:{port}"
    try:
        with ReusableTCPServer(("127.0.0.1", port), GateTrackerHandler) as httpd:
            print(f"GATE 2027 CS Rank Tracker running at {url}")
            print(f"Progress file: {PROGRESS_FILE}")
            if open_browser:
                threading.Timer(0.6, lambda: webbrowser.open(url)).start()
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\nShutting down cleanly.")
    except OSError as e:
        if _is_tracker_alive(url):
            print(f"GATE 2027 CS Rank Tracker is already running at {url}. Opening browser...")
            if open_browser:
                webbrowser.open(url)
        else:
            print(f"Failed to start server on {url}: {e}")
            sys.exit(1)
