import json, os

TOPICS_PART3 = [
    {
        "id": "os_proc_sched",
        "section_id": "os",
        "section_name": "Operating Systems",
        "title": "Processes, Threads, fork() & CPU Scheduling",
        "tier": "Tier 1",
        "allocated_hours": 4.5,
        "deadline_day": 15,
        "deadline_date": "2027-01-07",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "fork() + wait() + continue/break process tree counting",
            "Thread vs Process shared vs private resources (stack/registers vs heap/FD table)",
            "Process state transitions & ready-queue entry counting on I/O",
            "SRTF, SJF, FCFS & multi-processor priority scheduling Gantt charts"
        ],
        "prerequisites": [
            {
                "title": "Process Memory vs Thread Sharing",
                "explanation": "Threads of the SAME process share Code, Data/Global variables, Heap, and Open File Descriptor Table. Each thread has its OWN Stack, Registers, Program Counter (PC), and Thread ID."
            }
        ],
        "concepts": [
            {
                "heading": "fork() & Process States",
                "points": [
                    "`fork()` returns `0` to the newly created child and `child_PID (> 0)` to the parent.",
                    "`n` unconditional sequential `fork()` calls create `2^n` total processes (`2^n - 1` children).",
                    "Process transitions: Running->Ready (preemption/timer), Running->Waiting (I/O or blocking syscall), Waiting->Ready (I/O done), Ready->Running (dispatch). Ready->Waiting and Waiting->Running NEVER happen directly!"
                ],
                "formulas": [
                    "Turnaround Time (TAT) = Completion Time - Arrival Time",
                    "Waiting Time (WT) = TAT - CPU Burst Time"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Chain vs Tree fork() Pattern",
                "trick": "In `for(i=0;i<3;i++) { if(fork()==0) continue; break; }`, the parent breaks immediately so ONLY the child continues the loop -> forms a linear CHAIN of `3 + 1 = 4` processes (NOT `2^3 = 8`!).",
                "trap_warning": "TRAP: In `while(x > 0) { fork(); printf(...); wait(NULL); x--; }`, `printf` runs inside EVERY iteration by ALL existing processes (`2 + 4 + 8 = 14`), whereas if `printf` is AFTER the loop, it runs once per final leaf process!"
            }
        ]
    },
    {
        "id": "os_sync_deadlock",
        "section_id": "os",
        "section_name": "Operating Systems",
        "title": "Synchronization, Semaphores & Deadlocks",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 16,
        "deadline_date": "2027-01-08",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Concurrent thread interleavings on shared variables (atomic statements)",
            "Binary semaphore trace & deadlock / print-pattern possibilities",
            "Resource Allocation Graph (RAG) cycle & aborting minimum processes",
            "Deadlock-free minimum resource formula: sum(max_i - 1) + 1"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Semaphores & Deadlocks",
                "points": [
                    "`Wait(S)` (P): `while(S <= 0) block; S--;`. `Signal(S)` (V): `S++` and wake one blocked process.",
                    "Banker's Algorithm is Deadlock AVOIDANCE (safe state check), NOT deadlock prevention (which breaks one of the 4 Coffman conditions: Mutual Exclusion, Hold & Wait, No Preemption, Circular Wait).",
                    "In a single-instance RAG, a cycle is BOTH necessary and sufficient for deadlock. Edge `R -> P` = `R` assigned to `P`; `P -> R` = `P` waiting for `R`."
                ],
                "formulas": [
                    "Min resources for deadlock-freedom with N processes needing Max_i each: R >= sum_{i=1..N}(Max_i - 1) + 1",
                    "If all N processes need at most M instances: R_min = N*(M - 1) + 1"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Worst-Case Deadlock Formula",
                "trick": "Give every process `Max - 1` resources (`5 * (2 - 1) = 5`) so everyone is stuck 1 short, then add `+ 1` (`5 + 1 = 6`) so at least one process can finish and release!",
                "trap_warning": "TRAP: In `RAG` abort questions, aborting a process inside ONE cycle might leave another cycle intact — check ALL cycles (e.g., `P1->R2->P2->R3->P3->R1->P1` AND `P2->R4->P4->R2->P2` share `P2`, so aborting `P2` breaks BOTH!)."
            }
        ]
    },
    {
        "id": "os_mem_fs",
        "section_id": "os",
        "section_name": "Operating Systems",
        "title": "Memory Management, Virtual Memory, Paging & File Systems",
        "tier": "Tier 1",
        "allocated_hours": 7.0,
        "deadline_day": 19,
        "deadline_date": "2027-01-11",
        "recommended_q_count": 8,
        "patterns_to_cover": [
            "Virtual -> Physical address translation & Page Table entry count",
            "Multi-level (2-level) hierarchical page table size & index bit split",
            "TLB reach, TLB size & TLB/Page-Table/Cache valid event sequences",
            "Page replacement (Optimal, Lookahead-k Optimal, LRU, FIFO)",
            "Contiguous allocation (Best-Fit / First-Fit) & Linked file allocation fragmentation",
            "Hard disk geometry (cylinders, RPM, seek + rotational latency + transfer)"
        ],
        "prerequisites": [
            {
                "title": "Powers of 2 & Disk Units",
                "explanation": "`1K = 2^10 = 1024`, `1M = 2^20`, `1G = 2^30`. Address bits for `2^k` bytes = `k` bits. Disk RPM -> rotation time `T_rot = 60,000 ms / RPM`, average rotational latency = `T_rot / 2`."
            }
        ],
        "concepts": [
            {
                "heading": "Paging, Multi-Level PT & TLB",
                "points": [
                    "With `V`-bit virtual address and `2^p` page size: `VPN = V - p` bits, max page table entries = `2^(V - p)`.",
                    "In 2-level paging: entries fitting in one inner page table page = `Page_Size / PTE_Size = 2^k` => inner PT index = `k` bits, outer index `b = VPN - k` bits.",
                    "TLB Reach = `(# of TLB entries) * Page_Size`.",
                    "Physical cache with eviction invalidation: a TLB hit CANNOT be a Page Table miss (since TLB caches valid PTEs), and a Page Table miss (page fault -> not in RAM) CANNOT be a Cache hit!"
                ],
                "formulas": [
                    "Physical Address = Frame_Number * Page_Size + Offset",
                    "Disk Capacity = Cylinders * Surfaces * Sectors/Track * Bytes/Sector",
                    "Random sector read time = Seek Time + (0.5 * Rotation Time) + (Rotation Time / Sectors_per_track)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "2-Level Page Table Min/Max Page Count",
                "trick": "Outer directory = 1 page. Min inner PT pages = `ceil(active_pages / PTEs_per_page)` (all active pages packed contiguously). Max inner PT pages = `min(active_pages, total_outer_entries)` (spread 1 per inner page)!",
                "trap_warning": "TRAP: In `Best-Fit` memory allocation, NEVER pick the first hole or largest hole — pick the SMALLEST hole `>= request`!"
            }
        ]
    },
    {
        "id": "dbms_er_rel",
        "section_id": "dbms",
        "section_name": "Databases",
        "title": "ER Model, Relational Algebra, Tuple Calculus & SQL",
        "tier": "Tier 1",
        "allocated_hours": 4.5,
        "deadline_day": 20,
        "deadline_date": "2027-01-12",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "SQL nested IN / EXISTS / COUNT / NATURAL JOIN queries",
            "Relational Algebra join + selection tuple counting",
            "Tuple Relational Calculus (TRC) <-> Relational Algebra equivalence",
            "ER model weak entity total participation & 3-schema architecture"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "SQL, RA & TRC Core Rules",
                "points": [
                    "Weak entity set MUST have total participation (double line) in its identifying relationship.",
                    "`NATURAL JOIN` automatically equates ALL same-named columns across both tables (`Students` and `Enrolled` share `rollno`).",
                    "In TRC `{t.a | P(t)}`, every free tuple variable must have its domain specified (`p in players`), and join attributes must match explicitly (`p.tid = t.tid`).",
                    "Finding 'at least 3 occurrences' in pure RA without aggregation (`COUNT`) needs 2 self-cross-products (`R x R x R` with `p1.pid != p2.pid`, etc.)."
                ],
                "formulas": [
                    "Three-schema architecture: External (Views) -> Logical/Conceptual (Relations) -> Physical (File org & indexes)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Trace SQL from Inside Out",
                "trick": "Evaluate the inner subquery (`SELECT M.pid ...`) first to get a tiny set of IDs (`{1, 3}`), then filter the outer table!",
                "trap_warning": "TRAP: Standard SQL has `EXISTS` and `COUNT(*)`, NOT `SIZEOF(...)`! Also watch out for TRC options that forget the join equality `p.tid = t.tid` (which turns into a cross-product!)."
            }
        ]
    },
    {
        "id": "dbms_norm",
        "section_id": "dbms",
        "section_name": "Databases",
        "title": "Functional Dependencies, Candidate Keys & Normal Forms",
        "tier": "Tier 1",
        "allocated_hours": 4.5,
        "deadline_day": 21,
        "deadline_date": "2027-01-13",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "Finding Candidate Keys & counting total Superkeys",
            "Testing 1NF, 2NF, 3NF, BCNF on given schemas + FDs",
            "Armstrong's Axioms & deriving Union/Pseudotransitivity",
            "Lossless-join & dependency-preservation decomposition theorems"
        ],
        "prerequisites": [
            {
                "title": "Attribute Closure X+",
                "explanation": "Start with `X`. Repeatedly scan FDs `L -> R`: if `L subseteq X+`, add `R` to `X+`. `K` is a superkey iff `K+` = all attributes; `K` is a candidate key iff minimal superkey."
            }
        ],
        "concepts": [
            {
                "heading": "Normal Form Checklist (Check Every FD X -> Y)",
                "points": [
                    "Prime attribute = appears in AT LEAST ONE candidate key.",
                    "2NF: No non-prime attribute is partially dependent on a candidate key.",
                    "3NF: For every non-trivial FD `X -> A`, EITHER `X` is a superkey OR `A` is a prime attribute.",
                    "BCNF: For every non-trivial FD `X -> A`, `X` MUST be a superkey.",
                    "Lossless & Dependency Preservation: 3NF is ALWAYS achievable with both lossless join AND dependency preservation. BCNF guarantees lossless join, NOT always dependency preservation!"
                ],
                "formulas": [
                    "Superkey count with two CKs K1, K2 on n attributes: 2^(n-|K1|) + 2^(n-|K2|) - 2^(n-|K1 U K2|)",
                    "Useful FDs (X!=0, Y!=0, X cap Y = 0) on n attrs = 3^n - 2*(2^n) + 1"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Inclusion-Exclusion for Superkeys",
                "trick": "Never list superkeys by hand! Use `|S(K1) U S(K2)| = 2^(n-|K1|) + 2^(n-|K2|) - 2^(n-|K1 U K2|)`! For `R(A,B,C,D)` with CKs `AB` and `AC`: `2^2 + 2^2 - 2^1 = 4 + 4 - 2 = 6`!",
                "trap_warning": "TRAP: In `R(A,B,C,D)` with `{A->D, A->B, C->A}`, `C+ = ABCD` so `C` is the ONLY candidate key! Then `A -> D` has non-superkey LHS `A` AND non-prime RHS `D`, violating BOTH 3NF and BCNF!"
            }
        ]
    },
    {
        "id": "dbms_index_txn",
        "section_id": "dbms",
        "section_name": "Databases",
        "title": "B/B+ Trees, Indexing, Transactions & Concurrency Control",
        "tier": "Tier 1",
        "allocated_hours": 5.0,
        "deadline_day": 21,
        "deadline_date": "2027-01-13",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "Conflict serializability (precedence graph cycles) & conflict equivalence",
            "ACID properties, cascading aborts & Two-Phase Locking (2PL)",
            "B+ tree insertion & node splitting",
            "Dense vs sparse indexing & file scan I/O efficiency"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Transactions & 2PL",
                "points": [
                    "Conflicting operations: two operations from DIFFERENT transactions on the SAME data item where at least one is a WRITE (`R-W`, `W-R`, `W-W`). Two reads (`R-R`) NEVER conflict.",
                    "A schedule is conflict-serializable iff its precedence graph (edges `Ti -> Tj` for every conflict `op_i` before `op_j`) is ACYCLIC; valid serial equivalents are topological sorts of that graph.",
                    "2PL: growing phase (only acquire locks) then shrinking phase (only release locks). Guarantees conflict-serializability, does NOT prevent deadlocks or cascading aborts (Strict 2PL prevents cascading aborts)."
                ],
                "formulas": [
                    "Root of B+ tree can have < 50% occupancy (min 2 children if non-leaf); all other nodes >= ceil(order/2)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Quick Conflict Graph Check",
                "trick": "Scan schedule left-to-right per data item (`X` separately, `Y` separately). Only check pairs involving at least one `W`! A cycle `T1 -> T2` on `X` and `T2 -> T1` on `Y` immediately kills conflict-serializability.",
                "trap_warning": "TRAP: In `B+` tree insertion, when a LEAF splits, a copy of the split key is COPIED up to the parent (stays in the leaf too!); when an INTERNAL node splits, the middle key is PUSHED up (removed from the internal nodes)!"
            }
        ]
    }
]

SOLVED_PART3 = {
    "CS1_2024_Q24": {
        "qid": "CS1_2024_Q24", "pattern": "Thread shared vs private resources", "answer": "D",
        "options": {"A": "Threads can only be implemented in kernel space", "B": "Each thread has its own file descriptor table for open files", "C": "All the threads belonging to a process share a common stack", "D": "Threads belonging to a process are by default not protected from each other"},
        "trick": "Threads share address space (heap, globals, FD table) -> no memory protection between sibling threads!",
        "solution_steps": [
            "(A) False: user-level threads exist. (B) False: threads share the process FD table.",
            "(C) False: each thread has its own private stack. (D) True: threads share one virtual address space, so no memory isolation. Correct: (D)."
        ]
    },
    "CS1_2024_Q57": {
        "qid": "CS1_2024_Q57", "pattern": "fork() inside loop with printf", "answer": "14", "options": None,
        "trick": "Track process count per iteration: `x=3 -> 2` prints, `x=2 -> 4` prints, `x=1 -> 8` prints!",
        "solution_steps": [
            "Start: 1 process (`x=3`).",
            "Iter 1 (`x=3`): `fork()` makes 2 processes; both print `\"hello\"` (+2), `wait()` waits if parent, both decrement `x` to 2.",
            "Iter 2 (`x=2`): each forks -> 4 processes; all 4 print `\"hello\"` (+4), `x` becomes 1.",
            "Iter 3 (`x=1`): each forks -> 8 processes; all 8 print `\"hello\"` (+8), `x` becomes 0 -> exit.",
            "Total `printf` executions = `2 + 4 + 8 = 14`."
        ]
    },
    "CS2_2024_Q37": {
        "qid": "CS2_2024_Q37", "pattern": "SRTF vs NP-SJF average waiting time", "answer": "B",
        "options": {"A": "SRTF = 6, NP-SJF = 7", "B": "SRTF = 6, NP-SJF = 7.5", "C": "SRTF = 7, NP-SJF = 7.5", "D": "SRTF = 7, NP-SJF = 8.5"},
        "trick": "Remember `WT = Completion - Arrival - Burst`!",
        "solution_steps": [
            "SRTF: `A` runs `0..2` (rem 8), `B` runs `2..4` (rem 4), `C` runs `4..7` (done), `B` runs `7..11` (done), `D` runs `11..18` (done), `A` runs `18..26` (done).",
            "SRTF WT: `A: 26-0-10=16`, `B: 11-2-6=3`, `C: 7-4-3=0`, `D: 18-6-7=5` -> `(16+3+0+5)/4 = 6.0`.",
            "NP-SJF: `A: 0..10`, `C: 10..13`, `B: 13..19`, `D: 19..26`.",
            "NP-SJF WT: `A: 0`, `C: 10-4=6`, `B: 13-2=11`, `D: 19-6=13` -> `(0+6+11+13)/4 = 7.5`. Correct: (B)."
        ]
    },
    "CS1_2025_Q38": {
        "qid": "CS1_2025_Q38", "pattern": "Dual-processor priority scheduling", "answer": "A",
        "options": {"A": "9.00", "B": "8.75", "C": "6.50", "D": "7.50"},
        "trick": "`M1` picks `P1` (20ms) and `M2` picks `P2` (16ms) at `t=0`; `M2` finishes first at `t=16` and takes `P3`!",
        "solution_steps": [
            "`t=0`: `M1` picks highest (`P1`, burst 20); `M2` picks highest (`P2`, burst 16).",
            "`t=16`: `M2` finishes `P2`; among `{P3, P4}`, `M2` prefers `P3` (burst 25 -> runs `16..41`).",
            "`t=20`: `M1` finishes `P1` and takes remaining `P4` (`20..30`).",
            "Waiting times: `P1=0, P2=0, P3=16, P4=20` -> avg = `36 / 4 = 9.00`. Correct: (A)."
        ]
    },
    "CS1_2026_Q63": {
        "qid": "CS1_2026_Q63", "pattern": "fork() linear process chain", "answer": "4", "options": None,
        "trick": "`if(fork()==0) continue; break;` makes ONLY the child iterate, creating a chain of 1 parent + 3 children = 4!",
        "solution_steps": [
            "`i=0`: Parent forks C1 and breaks -> prints once. C1 continues to `i=1`.",
            "`i=1`: C1 forks C2 and breaks -> prints once. C2 continues to `i=2`.",
            "`i=2`: C2 forks C3 and breaks -> prints once. C3 finishes loop (`i=3`) -> prints once.",
            "Total `printf` calls = `4`."
        ]
    },
    "CS1_2024_Q40": {
        "qid": "CS1_2024_Q40", "pattern": "Two-thread atomic statement interleavings", "answer": "A",
        "options": {"A": "(4,4); (3,3); (4,3)", "B": "(3,4); (4,3); (3,3)", "C": "(4,4); (4,3); (3,4)", "D": "(2,2); (2,3); (3,4)"},
        "trick": "Check `(3, 4)` vs `(4, 3)`: to get `a = 3`, `T2: a*=2` MUST run before `T1: a+=1`, which forces `T2: b*=2` (already ran!) BEFORE `T1: b+=1`, forcing `b = 3` too (`(3, 3)`)! So `(3, 4)` is IMPOSSIBLE!",
        "solution_steps": [
            "T1: (1) `a = a + 1`, (2) `b = b + 1`. T2: (1) `b = 2 * b`, (2) `a = 2 * a`.",
            "Case `T1` all before `T2`: `(4, 4)`. Case `T2` all before `T1`: `(3, 3)`.",
            "Interleaving `a=a+1` -> `b=2*b` -> `b=b+1` -> `a=2*a`: `(4, 3)`.",
            "Can we get `(a=3, b=4)`? `a=3` requires `a*=2` before `a+=1`, which forces `b*=2` before `b+=1`, giving `b=3 != 4`. Thus `(3, 4)` is impossible! Correct: (A)."
        ]
    },
    "CS2_2024_Q46": {
        "qid": "CS2_2024_Q46", "pattern": "Semaphore deadlock vs completion", "answer": ["B", "C"],
        "options": {"A": "T1 runs first and prints 1, T2 runs next and prints 2", "B": "T2 runs first and prints 1, T1 runs next and prints 2", "C": "T1 runs first and prints 1, T2 does not print anything (deadlock)", "D": "T2 runs first and prints 1, T1 does not print anything (deadlock)"},
        "trick": "`T1` holds `s1` while calling `wait(s2)` (initially 0!) — if `T1` gets `s1` first, `T1` blocks forever on `s2`, and `T2` blocks forever on `s1`!",
        "solution_steps": [
            "If `T1` runs `wait(s1)` first: `s1` becomes 0, `T1` increments `x=1`, prints `1`, and blocks on `wait(s2)` while STILL holding `s1`. Then `T2` blocks on `wait(s1)` -> DEADLOCK! (C is possible, A is impossible).",
            "If `T2` runs `wait(s1)` first: `T2` prints `1`, calls `signal(s2)` (`s2=1`), `signal(s1)` (`s1=1`). Then `T1` enters `wait(s1)`, prints `2`, consumes `wait(s2)`, `signal(s1)` -> (B is possible, D impossible). Correct: (B), (C)."
        ]
    },
    "CS2_2025_Q48": {
        "qid": "CS2_2025_Q48", "pattern": "RAG cycles & aborting one process", "answer": ["C", "D"],
        "options": {"A": "Aborting P1 makes the system deadlock free.", "B": "Aborting P3 makes the system deadlock free.", "C": "Aborting P2 makes the system deadlock free.", "D": "Aborting P1 and P4 makes the system deadlock free."},
        "trick": "Find ALL cycles in the directed RAG (`R->P` and `P->R`): any process set hitting EVERY cycle breaks all deadlocks!",
        "solution_steps": [
            "Cycle 1: `P1 -> R2 -> P2 -> R3 -> P3 -> R1 -> P1`.",
            "Cycle 2: `P2 -> R4 -> P4 -> R2 -> P2`.",
            "`P2` is in BOTH cycles -> aborting `P2` (C) breaks both cycles!",
            "Aborting `P1` and `P4` (D) breaks Cycle 1 (via P1) and Cycle 2 (via P4)! Aborting only `P1` leaves Cycle 2; aborting only `P3` leaves Cycle 2. Correct: (C), (D)."
        ]
    },
    "CS1_2026_Q35": {
        "qid": "CS1_2026_Q35", "pattern": "Minimum deadlock-free resource instances", "answer": "6", "options": None,
        "trick": "Worst-case: give each of 5 processes `2 - 1 = 1` unit (`5`), then add `+1` (`6`)!",
        "solution_steps": [
            "`N = 5` processes, each needs max `M = 2` instances.",
            "Minimum `k` guaranteeing no deadlock = `N*(M - 1) + 1 = 5*(2 - 1) + 1 = 6`."
        ]
    },
    "CS1_2024_Q62": {
        "qid": "CS1_2024_Q62", "pattern": "Basic paging VA to PA translation", "answer": "6596", "options": None,
        "trick": "Page number = `VA // PageSize`, Offset = `VA % PageSize`, `PA = Frame * PageSize + Offset`!",
        "solution_steps": [
            "Page size = `2 KB = 2048` bytes. `VA = 2500`.",
            "Page number = `2500 // 2048 = 1`, Offset = `2500 - 2048 = 452`.",
            "Page `1` is in Frame `3`. `PA = 3 * 2048 + 452 = 6144 + 452 = 6596`."
        ]
    },
    "CS2_2024_Q64": {
        "qid": "CS2_2024_Q64", "pattern": "2-level page table min/max pages", "answer": "1028", "options": None,
        "trick": "1024 PTEs fit in one 4KB inner PT page. Min packs 2000 pages into `ceil(2000/1024)=2` inner pages; Max spreads across all `1024` inner pages!",
        "solution_steps": [
            "Entries per 4KB page = `4096 / 4 = 1024`.",
            "Outer directory always uses `1` page (contains 1024 entries).",
            "Min inner PT pages for 2000 pages = `ceil(2000 / 1024) = 2` => `X = 1 + 2 = 3`.",
            "Max inner PT pages (at most 1024 exist!) = `1024` => `Y = 1 + 1024 = 1025`.",
            "`X + Y = 3 + 1025 = 1028`."
        ]
    },
    "CS1_2025_Q54": {
        "qid": "CS1_2025_Q54", "pattern": "Lookahead-k Optimal page replacement", "answer": "6", "options": None,
        "trick": "On a fault when frames are full, inspect ONLY the next 3 references (`window = 4` includes current page) to pick the victim!",
        "solution_steps": [
            "Ref `1, 3, 2`: 3 cold misses (`[1,3,2]`, faults=3).",
            "Ref `4` (next 3: `2,3,1`): `1` is farthest (`pos 3`) -> evict `1`, frames `[4,3,2]` (faults=4).",
            "Ref `2, 3`: hits.",
            "Ref `1` (next 3: `2,4,3`): `3` is farthest (`pos 3`) -> evict `3`, frames `[4,1,2]` (faults=5).",
            "Ref `2, 4`: hits.",
            "Ref `3` (next 3: `1,4`): `2` does not appear -> evict `2`, frames `[4,1,3]` (faults=6).",
            "Ref `1, 4`: hits. Total page faults = `6`."
        ]
    },
    "CS2_2025_Q58": {
        "qid": "CS2_2025_Q58", "pattern": "2-level hierarchical paging bit split", "answer": "11", "options": None,
        "trick": "`VPN = 32 - 12 = 20` bits; inner PT entries per page = `4096 / 8 = 512 = 2^9` -> `b = 20 - 9 = 11`!",
        "solution_steps": [
            "Logical address = `32` bits, page size = `4096 = 2^12` -> page offset = `12` bits, total VPN = `20` bits.",
            "Inner PT fits `4096 / 8 = 512 = 2^9` entries -> inner PT index = `9` bits.",
            "Outer PT index `b = 20 - 9 = 11` bits."
        ]
    },
    "CS1_2026_Q54": {
        "qid": "CS1_2026_Q54", "pattern": "TLB + Page Table + Cache valid sequences", "answer": ["B", "C"],
        "options": {"A": "TLB miss, Page table hit, Cache hit", "B": "TLB hit, Page table miss, Cache hit", "C": "TLB miss, Page table miss, Cache hit", "D": "TLB miss, Page table miss, Cache miss"},
        "trick": "Page Table miss = page is NOT in RAM, and evicted pages invalidate cache blocks -> Cache hit is IMPOSSIBLE after Page Table miss!",
        "solution_steps": [
            "(B) TLB hit implies valid translation in page table (cannot have Page Table miss) -> IMPOSSIBLE.",
            "(C) Page Table miss means page was evicted from RAM and its cache lines were invalidated -> Cache hit is IMPOSSIBLE.",
            "(A) and (D) are normal valid sequences. Correct: (B), (C)."
        ]
    },
    "CS1_2026_Q59": {
        "qid": "CS1_2026_Q59", "pattern": "Hard disk seek + rotational + transfer time", "answer": "77.3", "options": None,
        "trick": "Seek happens ONCE per track (`0->5->12->7 = 17` tracks * 1ms), while rotational+transfer (`2.01 ms`) happens for each of the `30` random sectors!",
        "solution_steps": [
            "15000 RPM = `250 rev/s` -> 1 rotation = `4 ms`. Avg rotational latency = `2 ms`. Sector transfer = `4 / 400 = 0.01 ms`.",
            "Total seek distance: `|5-0| + |12-5| + |7-12| = 5 + 7 + 5 = 17` tracks -> `17 * 1 ms = 17 ms`.",
            "30 random sectors * `(2 + 0.01) ms = 60.3 ms`.",
            "Total time = `17 + 60.3 = 77.3 ms`."
        ]
    },
    "CS2_2026_Q54": {
        "qid": "CS2_2026_Q54", "pattern": "TLB reach & hardware size in bytes", "answer": "1536", "options": None,
        "trick": "`TLB entries = TLB_Reach / Page_Size = 1MB / 4KB = 256`!",
        "solution_steps": [
            "Number of TLB entries = `2^20 / 2^12 = 256`.",
            "VAS `64 GB = 2^36` -> VPN = `36 - 12 = 24` bits. PAS `1 GB = 2^30` -> PFN = `30 - 12 = 18` bits.",
            "Bits per entry = `4 (PID) + 24 (VPN) + 18 (PFN) + 2 (ctrl) = 48` bits = `6` bytes.",
            "Total TLB size = `256 * 6 = 1536` bytes."
        ]
    },
    "CS2_2026_Q55": {
        "qid": "CS2_2026_Q55", "pattern": "Best-fit contiguous allocation", "answer": "3", "options": None,
        "trick": "Pick the smallest hole `>= request` for each process in arrival order!",
        "solution_steps": [
            "Initial holes: `[20, 4, 25, 18, 7, 9, 15, 12]`.",
            "Allocate `P1 = 16 KB`: smallest `>= 16` is `18` -> leaves `2 KB`.",
            "Allocate `P2 = 9 KB`: smallest `>= 9` is `9` -> leaves `0 KB` (gone).",
            "Remaining holes `< 8 KB`: `4 KB, 7 KB, 2 KB` -> `3` holes."
        ]
    },
    "CS1_2024_Q35": {
        "qid": "CS1_2024_Q35", "pattern": "Relational Algebra equijoin + selection", "answer": "2", "options": None,
        "trick": "Match `R.A == S.A` pairs first, then count rows where `B < C`!",
        "solution_steps": [
            "`R = {(10,20), (20,30), (30,40), (30,50), (50,95)}` and `S = {(10,90), (30,45), (40,80)}`.",
            "Equijoin `R join_{R.A = S.A} S` produces `(10, 20, 90)`, `(30, 40, 45)`, `(30, 50, 45)`.",
            "Selection `B < C` keeps `(10, 20, 90)` and `(30, 40, 45)` (`50 < 45` fails). Total tuples = `2`."
        ]
    },
    "CS2_2024_Q45": {
        "qid": "CS2_2024_Q45", "pattern": "Minimum cross-products for 'at least 3'", "answer": "B",
        "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
        "trick": "To check 3 distinct people in the same city without `GROUP BY/COUNT`, you need 3 copies `P1 x P2 x P3` -> `2` cross products!",
        "solution_steps": [
            "Form `P1 x P2 x P3` (using 2 cross-product operations) and select `P1.city = P2.city AND P2.city = P3.city AND P1.pid != P2.pid AND P2.pid != P3.pid AND P1.pid != P3.pid`, then project `city`.",
            "1 cross product can only compare pairs (`>= 2`). Minimum required = `2`. Correct: (B)."
        ]
    },
    "CS1_2025_Q55": {
        "qid": "CS1_2025_Q55", "pattern": "Nested SQL IN + MIN aggregate", "answer": "26", "options": None,
        "trick": "Evaluate inner subquery bottom-up: `Mark (102) -> team MI (10) -> pid {1, 3} -> min(31, 26) = 26`!",
        "solution_steps": [
            "`coach`: `'Mark'` has `cid = 102`.",
            "`team`: `cid = 102` matches `tid = 10` (`MI`).",
            "`members`: `tid = 10` has `pid = 1` (Jasprit, 31) and `pid = 3` (Ishan, 26).",
            "`MIN(P.age) = min(31, 26) = 26`."
        ]
    },
    "CS1_2026_Q43": {
        "qid": "CS1_2026_Q43", "pattern": "TRC to Relational Algebra translation", "answer": "B",
        "options": {"A": "pi_P(R join_{R.P=S.X} S)", "B": "pi_P(S join_{S.X=R.Q} R)", "C": "pi_P(R join_{R.P=S.Y} S)", "D": "pi_P(S join_{S.Y=R.Q} R)"},
        "trick": "In `<u, v> in R(P, Q)` and `<v, w> in S(X, Y)`, the shared variable `v` sits at `R.Q` and `S.X`!",
        "solution_steps": [
            "`<u, v> in R(P, Q)` binds `u = R.P`, `v = R.Q`. `<v, w> in S(X, Y)` binds `v = S.X`, `w = S.Y`.",
            "Join condition is `R.Q = S.X`, and output `<u >` projects `P`. Since natural/theta join commutes, `pi_P(S join_{S.X=R.Q} R)` matches! Correct: (B)."
        ]
    },
    "CS2_2024_Q56": {
        "qid": "CS2_2024_Q56", "pattern": "Counting disjoint non-empty FDs", "answer": "50", "options": None,
        "trick": "Each of 4 attributes goes into `X`, `Y`, or `Neither` (`3^4 = 81`), minus cases where `X=empty` (`2^4`) or `Y=empty` (`2^4`), plus double-counted `X=Y=empty` (`+1`)!",
        "solution_steps": [
            "Total partitions `(X, Y, Neither)` = `3^4 = 81`.",
            "Subtract `X = empty` (`2^4 = 16`) and `Y = empty` (`2^4 = 16`), add back `X = Y = empty` (`1`):",
            "`81 - 16 - 16 + 1 = 50`."
        ]
    },
    "CS1_2025_Q47": {
        "qid": "CS1_2025_Q47", "pattern": "BCNF & lossless decomposition check", "answer": ["B", "C"],
        "options": {"A": "team is NOT in BCNF", "B": "t1 and t2 are in BCNF", "C": "decomposition is lossless join", "D": "team is NOT in 3NF"},
        "trick": "`name -> city, owner` makes `name` a candidate key (superkey!) of `team`, so `team` IS ALREADY in BCNF and 3NF!",
        "solution_steps": [
            "`name+ = {name, city, owner}` -> `name` is the only candidate key, and both FDs have `name` on LHS -> `team` is in BCNF and 3NF (A, D false).",
            "Each 2-attribute relation `t1(name, city)` and `t2(name, owner)` is in BCNF (B true), and `t1 cap t2 = {name}` is a key of both -> lossless join (C true). Correct: (B), (C)."
        ]
    },
    "CS2_2025_Q46": {
        "qid": "CS2_2025_Q46", "pattern": "3NF check on two schemas", "answer": ["C", "D"],
        "options": {"A": "R1 is in 3NF", "B": "R2 is in 3NF", "C": "R1 is NOT in 3NF", "D": "R2 is NOT in 3NF"},
        "trick": "Find candidate keys FIRST! `AD` is the only CK of `R1` (so `D -> E` violates 3NF), and `C` is the only CK of `R2` (so `A -> D` violates 3NF)!",
        "solution_steps": [
            "`R1(A,B,C,D,E)`: `A, D` are absent on all RHS -> `AD+ = {A,D,E,B,C}` -> `AD` is the unique CK (prime: `A, D`). `D -> E` has non-superkey LHS `D` and non-prime RHS `E` -> `R1` is NOT in 3NF (`(C)` TRUE).",
            "`R2(A,B,C,D)`: `C` is absent on all RHS -> `C+ = {C,A,D,B}` -> `C` is the unique CK (prime: `C`). `A -> D` has non-superkey `A` and non-prime `D` -> `R2` is NOT in 3NF (`(D)` TRUE). Correct: (C), (D)."
        ]
    },
    "CS1_2026_Q65": {
        "qid": "CS1_2026_Q65", "pattern": "Counting superkeys from candidate keys", "answer": "6", "options": None,
        "trick": "`|SK| = |superset(AB)| + |superset(AC)| - |superset(ABC)| = 2^2 + 2^2 - 2^1`!",
        "solution_steps": [
            "Superkeys containing `AB` (`C, D` free): `2^2 = 4`.",
            "Superkeys containing `AC` (`B, D` free): `2^2 = 4`.",
            "Overlap containing `ABC` (`D` free): `2^1 = 2`.",
            "Total superkeys = `4 + 4 - 2 = 6`."
        ]
    },
    "CS1_2024_Q46": {
        "qid": "CS1_2024_Q46", "pattern": "Conflict serializable equivalent order", "answer": ["B", "D"],
        "options": {"A": "T1 T2 T3", "B": "T1 T3 T2", "C": "T3 T2 T1", "D": "T3 T1 T2"},
        "trick": "Check conflicts on `Y`: `w3(y)` precedes `r2(y)` and `w2(y)`, forcing `T3 -> T2`, while `T1` only touches `z` (disjoint from `T2, T3`)!",
        "solution_steps": [
            "`T1` only accesses `z`; `T2` accesses `x, y`; `T3` accesses `y`. Thus `T1` has NO conflicts with `T2` or `T3`.",
            "On `y`: `r3(y), w3(y)` appear before `r2(y), w2(y)`, creating forced edge `T3 -> T2`.",
            "Any topological order placing `T3` before `T2` is conflict-equivalent: `T1 T3 T2` (B) AND `T3 T1 T2` (D). Correct: (B), (D)."
        ]
    },
    "CS2_2025_Q53": {
        "qid": "CS2_2025_Q53", "pattern": "Testing 4 schedules for conflict serializability", "answer": ["B"],
        "options": {"A": "R1(X), W2(X), W1(Y), W2(Y), R1(X), W1(X), COMMIT(T2), COMMIT(T1)", "B": "W2(X), R1(X), W2(Y), W1(Y), R1(X), COMMIT(T2), W1(X), COMMIT(T1)", "C": "R1(X), W1(Y), W2(X), W2(Y), R1(X), W1(X), COMMIT(T1), COMMIT(T2)", "D": "W2(X), R1(X), W1(Y), W2(Y), R1(X), COMMIT(T2), W1(X), COMMIT(T1)"},
        "trick": "In a 2-transaction schedule, it's conflict-serializable iff all cross-transaction conflicts point ONE way (`T1->T2` or `T2->T1`)!",
        "solution_steps": [
            "(A): `R1(X)->W2(X)` (`1->2`) and `W2(X)->R1(X)` (`2->1`) -> CYCLE.",
            "(B): `W2(X)->R1(X), W1(X)` (`2->1`) and `W2(Y)->W1(Y)` (`2->1`) -> Acyclic (`T2 -> T1`)! Conflict serializable!",
            "(C): `R1(X)->W2(X)` (`1->2`) and `W2(X)->R1(X)` (`2->1`) -> CYCLE.",
            "(D): `W2(X)->R1(X)` (`2->1`) and `W1(Y)->W2(Y)` (`1->2`) -> CYCLE. Correct: (B)."
        ]
    },
    "CS2_2025_Q57": {
        "qid": "CS2_2025_Q57", "pattern": "B+ tree insertion & double split", "answer": "33", "options": None,
        "trick": "Inserting `23` overflows leaf `C` and cascades into parent `B=(7,19,33,44)`, splitting `B` into `(7,19)` and `(33,44)`!",
        "solution_steps": [
            "Leaf `C=(20*,22*,25*,26*)` receives `23*` -> 5 keys -> splits into `(20*,22*)` and `(23*,25*,26*)` (or `(20*,22*,23*)` and `(25*,26*)`).",
            "Split key (`23` or `25`) is copied up to `B=(7,19,33,44)` -> 5 keys -> `B` splits into `B1=(7,19)` and `B2=(33,44)`, pushing middle key (`23` or `25`) up to root `A`.",
            "Since `25* >= 25` (and `>= 23`), its leaf sits under `B2 = (33, 44)`. Smallest key in `B2` = `33`."
        ]
    }
}

with open("data/parts/part3.json", "w", encoding="utf-8") as f:
    json.dump({"topics": TOPICS_PART3, "solved": SOLVED_PART3}, f, indent=2, ensure_ascii=False)
print("Part 3 saved:", len(TOPICS_PART3), "topics,", len(SOLVED_PART3), "solved PYQs")
