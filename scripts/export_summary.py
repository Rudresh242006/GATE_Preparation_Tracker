import json

with open("data/pyqs_raw.json", encoding="utf-8") as f:
    qs = json.load(f)

lines = []
for q in qs:
    t = " ".join(q["text"].split())[:240]
    lines.append(f"{q['id']}|{q['marks']}m|{q['type']}|{t}")

with open("data/pyqs_summary.txt", "w", encoding="utf-8") as out:
    out.write("\n".join(lines))

print("Exported", len(lines), "lines")
