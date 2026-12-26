import json
from datetime import date, timedelta

with open("data/pyqs_tagged.json", encoding="utf-8") as f:
    all_pyqs = json.load(f)

pyq_by_id = {q["id"]: q for q in all_pyqs}
pyqs_by_topic = {}
for q in all_pyqs:
    pyqs_by_topic.setdefault(q["topic_id"], []).append(q["id"])

topics = []
solved = {}
for p in ["data/parts/part1.json", "data/parts/part2.json", "data/parts/part3.json", "data/parts/part4.json"]:
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    topics.extend(d["topics"])
    solved.update(d["solved"])

# Attach real empirical stats & solved_ids per topic
solved_by_topic = {}
for qid in solved:
    assert qid in pyq_by_id, f"Unknown solved qid {qid}"
    tid = pyq_by_id[qid]["topic_id"]
    solved_by_topic.setdefault(tid, []).append(qid)

EXACT_PHASE1_HOURS = {
    "pds_c_rec": 4.5, "pds_linear": 2.0, "pds_trees_heaps": 3.0,
    "algo_asymp": 2.0, "algo_search_sort_hash": 2.5, "algo_graph": 4.0, "algo_design": 1.5,
    "dl_bool_kmap": 2.5, "dl_num_rep": 2.0, "dl_comb_seq": 2.5,
    "math_prob": 3.5, "math_linalg": 3.0, "math_calc": 2.0, "math_graphs": 2.0,
    "math_sets_rel_groups": 2.0, "math_logic": 1.5, "math_comb": 1.5,
    "ga_quant": 3.0, "ga_analytical": 3.0, "ga_verbal": 2.0,
    "os_proc_sched": 3.0, "os_sync_deadlock": 2.5, "os_mem_fs": 5.0,
    "dbms_er_rel": 2.5, "dbms_norm": 2.5, "dbms_index_txn": 3.0,
    "coa_memory": 3.0, "coa_pipeline": 2.5, "coa_isa_alu": 2.5, "coa_io_dma": 1.0,
    "cn_ip_routing": 3.0, "cn_layer_mac": 2.5, "cn_tcp_app": 2.5,
    "toc_reg_fa": 3.5, "toc_cfg_pda": 2.5, "toc_tm_undec": 1.0,
    "cd_lex_parse": 3.0, "cd_sdt_icg": 1.5, "cd_opt_dfa": 2.0
}

for t in topics:
    tid = t["id"]
    t["allocated_hours"] = EXACT_PHASE1_HOURS[tid]
    qids = pyqs_by_topic.get(tid, [])
    m1 = sum(1 for qid in qids if pyq_by_id[qid]["marks"] == 1)
    m2 = sum(1 for qid in qids if pyq_by_id[qid]["marks"] == 2)
    total_marks = sum(pyq_by_id[qid]["marks"] for qid in qids)
    sets_seen = len({f"{pyq_by_id[qid]['set']}_{pyq_by_id[qid]['year']}" for qid in qids})
    t["pyq_stats"] = {
        "total_qs": len(qids),
        "m1_count": m1,
        "m2_count": m2,
        "total_marks": total_marks,
        "avg_marks_per_paper": round(total_marks / 6.0, 2),
        "papers_appeared": sets_seen,
    }
    t["pyq_ids"] = qids
    t["solved_ids"] = solved_by_topic.get(tid, [])
    print(f"{tid:22s} | {t['tier']:6s} | {t['allocated_hours']:4.1f}h | deadline Day {t['deadline_day']:2d} ({t['deadline_date']}) | PYQs={len(qids):2d} ({total_marks:2d}m) | Solved={len(t['solved_ids']):2d}")

# Verify total allocated hours across all 39 topics
total_topic_hrs = sum(t["allocated_hours"] for t in topics)
print(f"\nTotal topics: {len(topics)}, Total solved PYQs: {len(solved)}, Total topic hrs: {total_topic_hrs:.1f}h")

# Build 44-Day Master Schedule (Dec 24, 2026 -> Feb 5, 2027, 3h/day = 132h)
# Phase 1 (Days 1-33 = 99h): Topics + GA/Math drills
# Phase 2 (Days 34-39 = 18h): 3 Full 3h Mocks + 3 Deep Error-Analysis & Patch Days
# Phase 3 (Days 40-44 = 15h): Final Formula, Trap Sheet & Bookmarked PYQ Revision

DAY_PLAN = [
    # Week 1: PDS + Algo Basics + Linear Algebra
    (1, "Phase 1: Core High-ROI", "C Pointers, Memory & Scoping + GA Quant Drill", ["pds_c_rec", "ga_quant"], []),
    (2, "Phase 1: Core High-ROI", "C Recursion, Precedence & String Literals + GA Quant", ["pds_c_rec", "ga_quant"], []),
    (3, "Phase 1: Core High-ROI", "Finish C/Recursion + Start Stacks, Queues & Linked Lists", ["pds_c_rec", "pds_linear"], ["pds_c_rec"]),
    (4, "Phase 1: Core High-ROI", "Finish Linear DS + Start Binary Trees & BSTs", ["pds_linear", "pds_trees_heaps"], ["pds_linear"]),
    (5, "Phase 1: Core High-ROI", "Finish Binary Trees, BSTs & Binary Heaps + Math Drill", ["pds_trees_heaps", "math_linalg"], ["pds_trees_heaps"]),
    (6, "Phase 1: Core High-ROI", "Asymptotic Complexity, Master Theorem & T(sqrt(n)) + Linear Algebra", ["algo_asymp", "math_linalg"], ["algo_asymp"]),
    (7, "Phase 1: Core High-ROI", "Searching, Sorting, Hashing + Finish Linear Algebra", ["algo_search_sort_hash", "math_linalg"], ["algo_search_sort_hash", "math_linalg"]),
    # Week 2: Graph Algo, Algo Design, Digital Logic, Probability, Calculus
    (8, "Phase 1: Core High-ROI", "Graph Traversals (DFS/BFS) & Parenthesis Theorem + GA Quant", ["algo_graph", "ga_quant"], []),
    (9, "Phase 1: Core High-ROI", "MST Cut/Cycle Theorems, Shortest Paths & DAGs", ["algo_graph"], ["algo_graph"]),
    (10, "Phase 1: Core High-ROI", "DP, Greedy & Divide-and-Conquer + Boolean Algebra/K-Maps", ["algo_design", "dl_bool_kmap"], ["algo_design"]),
    (11, "Phase 1: Core High-ROI", "Finish K-Maps + Complete Number Representation & IEEE 754", ["dl_bool_kmap", "dl_num_rep"], ["dl_bool_kmap", "dl_num_rep"]),
    (12, "Phase 1: Core High-ROI", "Combinational/Sequential Circuits (MUX, Counters, FSM) + Probability", ["dl_comb_seq", "math_prob"], ["dl_comb_seq"]),
    (13, "Phase 1: Core High-ROI", "Probability, Bayes, Distributions & Conditional Expectation", ["math_prob"], ["math_prob"]),
    (14, "Phase 1: Core High-ROI", "Calculus (Continuity, Integrals) + Finish Core GA Quant", ["math_calc", "ga_quant"], ["math_calc", "ga_quant"]),
    # Week 3: Operating Systems & Databases
    (15, "Phase 1: Core High-ROI", "OS Processes, Threads, fork() & CPU Scheduling", ["os_proc_sched"], ["os_proc_sched"]),
    (16, "Phase 1: Core High-ROI", "OS Synchronization, Semaphores, RAG & Deadlock Avoidance", ["os_sync_deadlock"], ["os_sync_deadlock"]),
    (17, "Phase 1: Core High-ROI", "OS Paging, Multi-Level Page Tables & TLB", ["os_mem_fs"], []),
    (18, "Phase 1: Core High-ROI", "OS Page Replacement, Contiguous Alloc & Disk Scheduling", ["os_mem_fs"], []),
    (19, "Phase 1: Core High-ROI", "Finish OS Memory/File Systems + Start DBMS ER/SQL/RA", ["os_mem_fs", "dbms_er_rel"], ["os_mem_fs"]),
    (20, "Phase 1: Core High-ROI", "DBMS SQL, TRC, Relational Algebra + Start Normalization", ["dbms_er_rel", "dbms_norm"], ["dbms_er_rel"]),
    (21, "Phase 1: Core High-ROI", "DBMS FDs/BCNF/3NF + B+ Trees & Conflict Serializability", ["dbms_norm", "dbms_index_txn"], ["dbms_norm", "dbms_index_txn"]),
    # Week 4: COA, Computer Networks, TOC
    (22, "Phase 1: Core High-ROI", "COA Cache Mapping, Tag Math, Write Policies & AMAT", ["coa_memory"], ["coa_memory"]),
    (23, "Phase 1: Core High-ROI", "COA Instruction Pipelining, Hazards & Speedup", ["coa_pipeline"], ["coa_pipeline"]),
    (24, "Phase 1: Core High-ROI", "COA ISA Encoding, Booth's Algo & I/O/DMA Interrupts", ["coa_isa_alu", "coa_io_dma"], ["coa_isa_alu", "coa_io_dma"]),
    (25, "Phase 1: Core High-ROI", "CN IPv4 Addressing, CIDR, Longest Prefix Match & Fragmentation", ["cn_ip_routing"], ["cn_ip_routing"]),
    (26, "Phase 1: Core High-ROI", "CN Switching, Stop-and-Wait/Sliding Window, CRC & TCP", ["cn_layer_mac", "cn_tcp_app"], ["cn_layer_mac", "cn_tcp_app"]),
    (27, "Phase 1: Core High-ROI", "TOC Finite Automata, Regex, Closure & Minimal DFA", ["toc_reg_fa"], ["toc_reg_fa"]),
    (28, "Phase 1: Core High-ROI", "TOC CFGs, CNF, PDA, Decidability + GA Analytical Drill", ["toc_cfg_pda", "toc_tm_undec", "ga_analytical"], ["toc_cfg_pda", "toc_tm_undec", "ga_analytical"]),
    # Week 5: Compiler Design, Discrete Math & GA Verbal
    (29, "Phase 1: Core High-ROI", "Compiler Lexical Analysis, Ambiguity & LL(1) Parsing", ["cd_lex_parse"], []),
    (30, "Phase 1: Core High-ROI", "Finish LR(0)/SLR/LALR Conflicts + Start SDT & 3AC", ["cd_lex_parse", "cd_sdt_icg"], ["cd_lex_parse"]),
    (31, "Phase 1: Core High-ROI", "Finish SDT/Triples + Basic Blocks, Available Exprs & Live Vars", ["cd_sdt_icg", "cd_opt_dfa"], ["cd_sdt_icg", "cd_opt_dfa"]),
    (32, "Phase 1: Core High-ROI", "Discrete Math: Graph Coloring/Matching + Sets/Posets/Groups", ["math_graphs", "math_sets_rel_groups"], ["math_graphs", "math_sets_rel_groups"]),
    (33, "Phase 1: Core High-ROI", "FOL/Logic, Combinatorics & GA Verbal Intensive (Syllabus Complete!)", ["math_logic", "math_comb", "ga_verbal"], ["math_logic", "math_comb", "ga_verbal"]),
    # Phase 2: Mocks & Gap-Fix Sprint
    (34, "Phase 2: Mock & Patch", "Full-Length 3-Hour Mock #1 (Timed Simulation: 2024 CS1/CS2 mix)", [], []),
    (35, "Phase 2: Mock & Patch", "Mock #1 Deep Error Analysis + Re-solve Missed Weak Topics", [], []),
    (36, "Phase 2: Mock & Patch", "Full-Length 3-Hour Mock #2 (Timed Simulation: 2025 CS1/CS2 mix)", [], []),
    (37, "Phase 2: Mock & Patch", "Mock #2 Deep Error Analysis + Patch NAT/MSQ Accuracy Traps", [], []),
    (38, "Phase 2: Mock & Patch", "Full-Length 3-Hour Mock #3 (Timed Simulation: 2026 CS1/CS2 mix)", [], []),
    (39, "Phase 2: Mock & Patch", "Mock #3 Deep Error Analysis + High-Yield MSQ Speed Drill", [], []),
    # Phase 3: Final Lock-In Revision
    (40, "Phase 3: Final Revision", "Rapid Revision Day 1: C, DS, Algorithms & Discrete Math Formulas", ["pds_c_rec", "pds_trees_heaps", "algo_graph", "math_prob"], []),
    (41, "Phase 3: Final Revision", "Rapid Revision Day 2: OS (Paging/Sync) & DBMS (Norm/Txn/B+)", ["os_mem_fs", "os_sync_deadlock", "dbms_norm", "dbms_index_txn"], []),
    (42, "Phase 3: Final Revision", "Rapid Revision Day 3: COA (Cache/Pipe), Digital Logic & CN (IP/TCP)", ["coa_memory", "coa_pipeline", "dl_num_rep", "cn_ip_routing"], []),
    (43, "Phase 3: Final Revision", "Rapid Revision Day 4: TOC, Compiler Design & All Bookmarked PYQs", ["toc_reg_fa", "cd_lex_parse", "cd_opt_dfa"], []),
    (44, "Phase 3: Final Revision", "Final Light Scan: Formula Cheat-Sheet, GA Speed & Exam Strategy (Rest Early!)", ["ga_quant", "ga_analytical", "math_linalg"], []),
]

start_date = date(2026, 12, 24)
schedule = []
for day_num, phase, title, topic_ids, deadlines in DAY_PLAN:
    d_str = (start_date + timedelta(days=day_num - 1)).isoformat()
    schedule.append({
        "day": day_num,
        "date": d_str,
        "phase": phase,
        "title": title,
        "hours": 3.0,
        "topic_ids": topic_ids,
        "deadlines": deadlines
    })

with open("data/topics.json", "w", encoding="utf-8") as f:
    json.dump(topics, f, indent=2, ensure_ascii=False)
with open("data/solved_pyqs.json", "w", encoding="utf-8") as f:
    json.dump(solved, f, indent=2, ensure_ascii=False)
with open("data/schedule.json", "w", encoding="utf-8") as f:
    json.dump(schedule, f, indent=2, ensure_ascii=False)

print("Successfully built data/topics.json, data/solved_pyqs.json, and data/schedule.json!")
