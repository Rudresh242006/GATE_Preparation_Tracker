import json, os

scratch_dir = r"C:\Users\ASUS\.gemini\antigravity\brain\22ab6132-e427-4ad5-b584-860bea93cab5\scratch"
os.makedirs(scratch_dir, exist_ok=True)

with open("data/pyqs_tagged.json", encoding="utf-8") as f:
    qs = json.load(f)

by_sec = {}
for q in qs:
    by_sec.setdefault(q["section_id"], []).append(q)

for sec, items in by_sec.items():
    p = os.path.join(scratch_dir, f"{sec}.txt")
    with open(p, "w", encoding="utf-8") as out:
        for q in items:
            out.write(f"=== {q['id']} | {q['topic_id']} | {q['marks']}m | {q['type']} ===\n")
            out.write(q["text"] + "\n\n")

print("Wrote section dumps:", sorted(by_sec.keys()))
