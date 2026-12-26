import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server

# 1. Integrity check across all JSONs and PNG images
topics = json.load(open("data/topics.json", encoding="utf-8"))
solved = json.load(open("data/solved_pyqs.json", encoding="utf-8"))
pyqs = json.load(open("data/pyqs_tagged.json", encoding="utf-8"))
schedule = json.load(open("data/schedule.json", encoding="utf-8"))

assert len(topics) == 39
assert len(pyqs) == 390
assert len(schedule) == 44
assert len(solved) == 180

missing_imgs = [q["image"] for q in pyqs if not os.path.exists(q["image"])]
assert not missing_imgs

# 2. Test static files, security path blocker, & Gemini helpers
html = open("index.html", encoding="utf-8").read()
assert "openAiChatBtn" in html and "geminiModal" in html and "aiDrawer" in html and "calcModal" in html and "mockExamModal" in html
js = open("app.js", encoding="utf-8").read()
html_ids = set(re.findall(r'id="([^"]+)"', html))
static_gets = set(re.findall(r'getElementById\("([A-Za-z0-9_]+)"\)', js))
dynamic_ids = {"mockCbtClock", "mockNatInput", "mockAutoGradeBtn", "savedMockAiGradeBtn"}
missing_dom = [i for i in sorted(static_gets) if i not in html_ids and i not in dynamic_ids]
assert not missing_dom, f"Missing DOM IDs in index.html: {missing_dom}"

img_part = server.encode_image_part("assets/questions/CS1_2024_Q48.png")
assert img_part and img_part["inlineData"]["mimeType"] == "image/png" and len(img_part["inlineData"]["data"]) > 1000

from http import HTTPStatus
for blocked in ["/gemini_config.json", "/progress.json", "/scripts/test_app.py", "/../secret", "/.env", "/server.py", "/assets/../gemini_config.json"]:
    assert server.is_blocked_static_path(blocked), f"Should block {blocked}"
for allowed in ["/", "", "/index.html", "/data/topics.json", "/assets/questions/CS1_2024_Q48.png", "/?v=1"]:
    assert not server.is_blocked_static_path(allowed), f"Should allow {allowed}"
# Ensure log_message handles HTTPStatus integers from send_error without TypeError
dummy_handler = object.__new__(server.GateTrackerHandler)
dummy_handler.address_string = lambda: "127.0.0.1"
dummy_handler.log_message("code %d, message %s", HTTPStatus.NOT_FOUND, "File not found")
dummy_handler.log_message('"%s" %s %s', "GET /index.html HTTP/1.1", "200", "-")

# 3. Isolated temp-dir persistence tests (never touch live user files!)
orig_paths = (server.PROGRESS_FILE, server.GEMINI_CONFIG_FILE, server.AI_CACHE_FILE, server.AI_CHATS_FILE)
orig_call = server.call_gemini_api
try:
    with tempfile.TemporaryDirectory() as tmpdir:
        server.PROGRESS_FILE = os.path.join(tmpdir, "progress.json")
        server.GEMINI_CONFIG_FILE = os.path.join(tmpdir, "gemini_config.json")
        server.AI_CACHE_FILE = os.path.join(tmpdir, "ai_solutions_cache.json")
        server.AI_CHATS_FILE = os.path.join(tmpdir, "ai_chats.json")

        # Gemini config round-trip & validation
        server.save_gemini_config("AIzaTestDummy1234567890", "gemini-2.5-flash")
        cfg = server.load_gemini_config()
        assert cfg["api_key"] == "AIzaTestDummy1234567890" and cfg["model"] == "gemini-2.5-flash"
        for bad in ["", "   ", "AIza bad key", "short"]:
            try:
                server.verify_gemini_config(bad, "gemini-2.5-flash")
                raise AssertionError(f"Expected ValueError for {bad!r}")
            except ValueError:
                pass

        # Progress round-trip
        test_data = server.default_progress()
        test_data["hours_logged"] = 4.5
        test_data["day_hours"]["2026-12-26"] = 3.0
        server.save_progress(test_data)
        loaded = server.load_progress()
        assert loaded["hours_logged"] == 4.5 and loaded["day_hours"]["2026-12-26"] == 3.0

        # Permanent AI chat persistence per question & per topic
        server.call_gemini_api = lambda k, m, c, **kw: "Mocked detailed explanation."
        reply, ctx_key, thread = server.chat_with_gemini({
            "qid": "CS1_2024_Q48",
            "topic_id": "pds_c_rec",
            "messages": [{"role": "user", "text": "Why does loop overflow?"}],
        })
        assert ctx_key == "q:CS1_2024_Q48" and reply == "Mocked detailed explanation."
        assert len(thread["messages"]) == 2
        chats = server.load_ai_chats()
        assert "q:CS1_2024_Q48" in chats and chats["q:CS1_2024_Q48"]["messages"][1]["text"] == reply

        reply2, ctx_key2, thread2 = server.chat_with_gemini({
            "qid": None,
            "topic_id": "pds_c_rec",
            "messages": [{"role": "user", "text": "Summarize static scoping"}],
        })
        assert ctx_key2 == "topic:pds_c_rec" and "topic:pds_c_rec" in server.load_ai_chats()
        assert server.clear_ai_chat_thread("topic:pds_c_rec") is True
        assert "topic:pds_c_rec" not in server.load_ai_chats()
finally:
    server.PROGRESS_FILE, server.GEMINI_CONFIG_FILE, server.AI_CACHE_FILE, server.AI_CHATS_FILE = orig_paths
    server.call_gemini_api = orig_call

print("ALL DATA, SECURITY, GEMINI CONFIG, AI CHAT & PERSISTENCE CHECKS PASSED!")
