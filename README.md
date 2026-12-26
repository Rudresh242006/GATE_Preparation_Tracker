# GATE CS 2027 Rank Command Center

Local, offline-first study planner, PYQ practice arena, full-paper Mock CBT simulator, and Gemini AI Tutor built from **GATE CS 2024, 2025 & 2026 (CS1 & CS2 — 390 Questions)** mapped to the **GATE CS 2027 Syllabus**.

## Features
- **39-Topic Concept & Trick Lab**: Prerequisites, formulas, shortcut tricks, trap warnings, interactive pattern checklists, and 180+ pre-verified step-by-step PYQ solutions.
- **Full 390-PYQ Explorer**: Original paper crops across 2024–2026 (CS1 & CS2), filterable by year, set, section, type (`MCQ` / `MSQ` / `NAT`), and attempt status.
- **65-Question Full-Paper GATE CBT Mock Mode**: 3-hour countdown, Question Palette (`Answered`, `Not Answered`, `Marked`, `Unvisited`), virtual scientific calculator, official negative marking (`-1/3`, `-2/3`), and saved **Mock Exam History & Review**.
- **44-Day Roadmap & Today's Mission**: 3 hours/day plan (132h total) with daily pacing, topic deadlines, and persistent study stopwatch.
- **Optional Gemini AI Tutor**: Enter your own free Gemini API key (`aistudio.google.com/apikey`) in **🔑 AI Key** to solve remaining PYQs and save per-question / per-topic AI Q&A notes locally.

## How to Run on Your Laptop

### Requirements
- **Python 3.9+** (standard library only — no `pip install` needed)

### Windows
1. Download or clone this repository.
2. Double-click **`Start_GATE_Tracker.bat`** (or open a terminal inside the folder and run `python server.py`).
3. Open `http://127.0.0.1:8765` in your browser.

### macOS / Linux
```bash
git clone https://github.com/Rudresh242006/GATE_Preparation_Tracker.git
cd GATE_Preparation_Tracker
python3 server.py
```
Then open `http://127.0.0.1:8765`.

> Your progress (`progress.json`), AI key (`gemini_config.json`), and AI chat notes (`data/ai_chats.json`) are stored privately on your own laptop and excluded by `.gitignore`.
