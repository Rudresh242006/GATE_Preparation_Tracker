import json, os

TOPICS_PART1 = [
    {
        "id": "pds_c_rec",
        "section_id": "pds",
        "section_name": "Programming & Data Structures",
        "title": "Programming in C, Pointers, Scoping & Recursion",
        "tier": "Tier 1",
        "allocated_hours": 6.5,
        "deadline_day": 3,
        "deadline_date": "2026-12-26",
        "recommended_q_count": 10,
        "patterns_to_cover": [
            "Pointer arithmetic & double/char array subtraction",
            "Block vs static vs global scoping & parameter evaluation order",
            "Iterated-log & array-run recursion in C",
            "Custom operator precedence & associativity tables",
            "String literals, heap vs stack vs data segment memory"
        ],
        "prerequisites": [
            {
                "title": "Memory Segments & Pointer Basics",
                "explanation": "C programs use 4 segments: Code/Text (instructions + string literals in read-only memory), Data/BSS (global & static variables), Heap (malloc/calloc/free), and Stack (local variables, parameters, return addresses). Array name `a` decays to `&a[0]` except inside `sizeof(a)` and `&a`."
            },
            {
                "title": "Pointer Subtraction Rule",
                "explanation": "If `p` and `q` point into the same array of type `T`, then `q - p` equals `(address(q) - address(p)) / sizeof(T)` — it counts ELEMENTS, NOT bytes! Meanwhile `*q - *p` subtracts the values stored."
            }
        ],
        "concepts": [
            {
                "heading": "Scoping, Lifetime & Parameter Evaluation",
                "points": [
                    "Static lexical scoping: inner block `int i = 0;` shadows outer `i`, and changes to inner `i` never modify outer `i`.",
                    "`static` local variables retain values across calls and live in the Data/BSS segment, not the stack.",
                    "In standard C, function argument evaluation order is unspecified unless explicitly stated in the GATE question (e.g., 'right to left')."
                ],
                "formulas": [
                    "Pointer increment: p + k advances address by k * sizeof(*p) bytes",
                    "String literal char *s = \"abc\" -> read-only; char s[] = \"abc\" -> mutable stack array"
                ]
            },
            {
                "heading": "Recursion Tracing",
                "points": [
                    "Always draw a compact recursion call tree or input-output table for small `n` (`n = 1, 2, 4, 8...`).",
                    "Check whether work happens BEFORE the recursive call (top-down) or AFTER the recursive call (bottom-up/reverse order, like `getchar` followed by recursive call then `putchar`)."
                ],
                "formulas": [
                    "Iterated log recursion: bar(n)=floor(log2 n), foo(n)=1+foo(bar(n)) -> tower of 2s: 1, 2, 4, 16, 65536",
                    "Static/global variable in recursion is shared across ALL stack frames"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Box-and-Arrow Trace for Pointers",
                "trick": "Draw boxes with variable names and arrows for every pointer statement (`ptr = &c; a = *(&b);`). Never evaluate `(*ptr)++` vs `*ptr++` in your head.",
                "trap_warning": "TRAP: Modifying a string literal (`char *p = \"abc\"; p[0] = 'x';`) is undefined behavior, whereas `char a[] = \"abc\";` is a modifiable local array."
            },
            {
                "title": "Precedence Table Questions",
                "trick": "Never assume standard C precedence when GATE gives a custom operator table. Parenthesize strictly from Highest precedence down to Lowest, obeying Left/Right associativity at each tier.",
                "trap_warning": "TRAP: Right-associative subtraction `a - b - c` means `a - (b - c)`, NOT `(a - b) - c`!"
            }
        ]
    },
    {
        "id": "pds_linear",
        "section_id": "pds",
        "section_name": "Programming & Data Structures",
        "title": "Arrays, Stacks, Queues & Linked Lists",
        "tier": "Tier 1",
        "allocated_hours": 3.5,
        "deadline_day": 4,
        "deadline_date": "2026-12-27",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Stack-sortable / stack+queue valid output permutations",
            "Augmenting Stack/Queue with O(1) MIN/MAX without hurting Push/Pop",
            "Singly/Doubly Linked List pointer manipulation & recursion",
            "Bounded-capacity two-stack simulation"
        ],
        "prerequisites": [
            {
                "title": "LIFO vs FIFO Order Invariants",
                "explanation": "A Stack (LIFO) reverses arrival order unless elements are popped immediately. A Queue (FIFO) strictly preserves arrival order among elements placed in it."
            }
        ],
        "concepts": [
            {
                "heading": "Linked Lists & Complexity",
                "points": [
                    "Recursive list traversal base case: check `head == NULL` for 0-based empty handling, or `head->next == NULL` ONLY if guaranteed non-empty and returning 1.",
                    "Deleting a node in singly linked list requires pointer to predecessor (or copying `next->data` if not tail).",
                    "Doubly linked list with head & tail pointers supports O(1) meld/concatenation."
                ],
                "formulas": [
                    "Number of valid stack permutations of n elements = Catalan number C_n = (1/(n+1)) * C(2n, n)",
                    "O(1) Min-Stack: store pair (val, min_so_far) or pointer to min-below-it per node"
                ]
            }
        ],
        "tricks": [
            {
                "title": "213 Forbidden Pattern for Stack Permutations",
                "trick": "In a stack output from input `1,2,...,n`, after `k` is popped, all smaller elements `< k` that have not yet been output MUST appear in strictly DESCENDING order!",
                "trap_warning": "TRAP: In `S` then `Q` questions, remember `S` reverses its subset and `Q` keeps its subset in ascending arrival order — test the options directly by simulating!"
            }
        ]
    },
    {
        "id": "pds_trees_heaps",
        "section_id": "pds",
        "section_name": "Programming & Data Structures",
        "title": "Trees, Binary Search Trees & Binary Heaps",
        "tier": "Tier 1",
        "allocated_hours": 4.5,
        "deadline_day": 5,
        "deadline_date": "2026-12-28",
        "recommended_q_count": 7,
        "patterns_to_cover": [
            "Full/Complete binary tree node-leaf-height relations",
            "BST insertion order, Preorder -> Postorder reconstruction, Inorder properties",
            "Build-Heap (bottom-up O(n)) array trace",
            "Min-Heap / Max-Heap extremal element valid index ranges",
            "Meld / Search / Insert worst-case complexities"
        ],
        "prerequisites": [
            {
                "title": "Height Definition Check",
                "explanation": "GATE almost always defines height = number of EDGES on longest root-to-leaf path (single node has height 0). Always read the question's definition!"
            }
        ],
        "concepts": [
            {
                "heading": "Binary Tree & BST Formulas",
                "points": [
                    "In any binary tree where every node has 0 or 2 children (strict/full binary tree): if `L` = leaves and `I` = internal nodes (degree 2), then `L = I + 1`, so total nodes `n = 2I + 1`, hence `I = (n - 1) / 2`.",
                    "Inorder traversal of ANY BST with distinct keys is ALWAYS the sorted ascending list (uniquely determined by the key set alone).",
                    "Preorder + Inorder (or Postorder + Inorder) uniquely determines a binary tree; for a BST, Preorder alone suffices because Inorder = sorted(Preorder)."
                ],
                "formulas": [
                    "Height of heap with n nodes (in edges) = floor(log2(n))",
                    "1-indexed heap: parent(i)=floor(i/2), left(i)=2i, right(i)=2i+1; leaves are indices floor(n/2)+1 .. n",
                    "Number of leaves in n-node complete binary tree = ceil(n/2)"
                ]
            },
            {
                "heading": "Binary Heaps",
                "points": [
                    "In a Min-Heap of `n` distinct elements, the MAXIMUM element MUST be at one of the leaves (`ceil(n/2)` possible indices).",
                    "Bottom-up `Build-Heap` starts heapifying from the last non-leaf down to root and runs in `Theta(n)` time."
                ],
                "formulas": [
                    "Heap meld of two array heaps of size n = Theta(n) (concatenate arrays + Build-Heap)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "BST Preorder-to-Postorder Shortcut",
                "trick": "First element is root `R`. Partition remaining elements into `< R` (left subtree) and `> R` (right subtree), recurse on both, then put `R` at the end. No need to draw pointers!",
                "trap_warning": "TRAP: Read whether heap array indexing starts at 0 or 1! For 1-indexed odd `n`, `(n+1)/2` IS a leaf, whereas `(n-1)/2` is the last internal node."
            }
        ]
    },
    {
        "id": "algo_asymp",
        "section_id": "algo",
        "section_name": "Algorithms",
        "title": "Asymptotic Complexity & Recurrences",
        "tier": "Tier 1",
        "allocated_hours": 3.5,
        "deadline_day": 6,
        "deadline_date": "2026-12-29",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Comparing asymptotic growth rates (n^eps vs log^k n vs 2^log n vs log(n!))",
            "Master Theorem & Extended Master Theorem (n^c log^k n)",
            "Variable substitution for T(sqrt(n)) recurrences",
            "Unrolling linear recurrences T(n) = aT(n-1) + f(n)"
        ],
        "prerequisites": [
            {
                "title": "Logarithm & Stirling Identities",
                "explanation": "`2^(log2 n) = n`, `log(n!) = Theta(n log n)` by Stirling's approximation, and any positive polynomial `n^eps` (`eps > 0`) dominates any polylogarithm `(log n)^k`."
            }
        ],
        "concepts": [
            {
                "heading": "Master Theorem & Beyond",
                "points": [
                    "For `T(n) = a T(n/b) + f(n)` (`a >= 1, b > 1`), compare `f(n)` against `n^(log_b a)`:",
                    "Case 1: `f(n) = O(n^(log_b a - eps))` => `Theta(n^(log_b a))`.",
                    "Case 2: `f(n) = Theta(n^(log_b a) * log^k n)` (`k >= 0`) => `Theta(n^(log_b a) * log^(k+1) n)`.",
                    "Case 3: `f(n) = Omega(n^(log_b a + eps))` + regularity => `Theta(f(n))`.",
                    "For `T(sqrt(n))` recurrences: divide by `n` first so `S(n) = T(n)/n = S(sqrt(n)) + 1` -> `S(n) = Theta(log log n)`, so `T(n) = Theta(n log log n)`!"
                ],
                "formulas": [
                    "T(n) = 2T(n-1) + n * 2^n -> unrolling gives sum_{i=1..n} i * 2^n = Theta(n^2 * 2^n)",
                    "T(n) = aT(n-1) + c: if a=1 -> Theta(nc); if a>1 -> Theta(a^n)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Simplify 2^(log n) and log(n!) Immediately",
                "trick": "Rewrite `2^(log2 n) = n` and `log(n!) = Theta(n log n)` on sight! Ordering becomes trivial: `log n < n^(1/3) < 2^(log n) [= n] < log(n!) [= n log n]`.",
                "trap_warning": "TRAP: In `T(n) = 2T(n-1) + n*2^n`, notice `2^n` matches the homogeneous base `2^n`, so the extra `n` sums up to `n^2 * 2^n`."
            }
        ]
    },
    {
        "id": "algo_search_sort_hash",
        "section_id": "algo",
        "section_name": "Algorithms",
        "title": "Searching, Sorting & Hashing",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 7,
        "deadline_date": "2026-12-30",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "Open addressing: Linear probing & Double hashing trace",
            "Chaining: bucket distribution & longest chain calculation",
            "Comparison lower/upper bounds (sorting, bitonic search, bubble/merge sort counts)",
            "Insertion/Selection/Merge/Quick sort worst & best case behaviors"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Hashing & Collision Resolution",
                "points": [
                    "Chaining: `h(k)` maps directly to bucket list; longest chain = max bucket size.",
                    "Linear Probing: `(h(k) + i) mod m` for `i = 0, 1, 2, ...` until empty slot.",
                    "Double Hashing: `(h1(k) + i * h2(k)) mod m` for `i = 0, 1, 2, ...`."
                ],
                "formulas": [
                    "Bubble sort swaps on reverse-sorted array of size n = n(n-1)/2",
                    "Bitonic array search: find peak via binary search O(log n) + binary search left/right O(log n) = Theta(log n)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Void Merge Check in Merge Sort",
                "trick": "A merge of sorted `L` and `R` is 'void' (just `L` followed by `R`) iff `max(L) <= min(R)`, i.e., `L.last <= R.first`. Trace the bottom-up merge tree cleanly!",
                "trap_warning": "TRAP: In double hashing, `i = 0` starts at `h1(k) mod m`, and on collision you step by `h2(k)` mod `m` — not `+ 1`!"
            }
        ]
    },
    {
        "id": "algo_graph",
        "section_id": "algo",
        "section_name": "Algorithms",
        "title": "Graph Traversals, MST & Shortest Paths",
        "tier": "Tier 1",
        "allocated_hours": 6.5,
        "deadline_day": 9,
        "deadline_date": "2027-01-01",
        "recommended_q_count": 8,
        "patterns_to_cover": [
            "DFS discovery/finishing timestamps & edge classification (Tree/Back/Forward/Cross)",
            "BFS shortest-path distance & tree diameter/component properties",
            "Cut & Cycle properties of Minimum Spanning Trees (MST) + counting MSTs",
            "Effect of uniform edge-weight shift (+alpha) on MST vs Shortest Path",
            "DAG shortest paths in O(V + E) via topological sort"
        ],
        "prerequisites": [
            {
                "title": "Forest Edge Count Formula",
                "explanation": "A forest on `n` vertices with `c` connected components ALWAYS has `n - c` edges! So `c = n - edges_in_DFS_forest`."
            }
        ],
        "concepts": [
            {
                "heading": "DFS / BFS Properties",
                "points": [
                    "Parenthesis Theorem: For any edge `(u, v)` in a DAG, there are NO back edges (`d[v] < d[u] < f[u] < f[v]`). Tree/forward edges satisfy `d[u] < d[v] < f[v] < f[u]`; cross edges satisfy `d[v] < f[v] < d[u] < f[u]`.",
                    "In an undirected graph: DFS has ONLY tree and back edges. BFS non-tree edges connect vertices whose levels differ by at most 1.",
                    "Two-BFS algorithm on any tree computes its exact diameter."
                ],
                "formulas": [
                    "DAG single-source shortest path = Theta(V + E) (topological sort + relax)",
                    "Dijkstra (binary heap) = O((V+E) log V); Bellman-Ford = O(VE)"
                ]
            },
            {
                "heading": "MST Cut & Cycle Theorems",
                "points": [
                    "Cycle Property: In ANY cycle `C`, the strictly heaviest edge is NOT in any MST.",
                    "Cut Property: Across ANY cut, the strictly lightest crossing edge IS in every MST.",
                    "Adding `+alpha` to every edge preserves ALL MSTs (`W'(T) = W(T) + (n-1)*alpha`), but does NOT preserve shortest paths (paths with fewer edges gain less weight!)."
                ],
                "formulas": [
                    "MST weight shift: W'(T) = W(T) + (n - 1) * alpha"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Counting Distinct MSTs",
                "trick": "Simulate Kruskal's weight-by-weight: contract components formed by smaller weights, then count spanning trees of the contracted multigraph at each tied weight tier and multiply!",
                "trap_warning": "TRAP: In `CS1_2026_Q50`, `d[u] < d[v] < f[u] < f[v]` violates the Parenthesis Theorem — intervals `[d[u], f[u]]` and `[d[v], f[v]]` are ALWAYS either nested or disjoint, NEVER overlapping!"
            }
        ]
    },
    {
        "id": "algo_design",
        "section_id": "algo",
        "section_name": "Algorithms",
        "title": "Algorithm Design: DP, Greedy & Divide-and-Conquer",
        "tier": "Tier 2",
        "allocated_hours": 3.0,
        "deadline_day": 10,
        "deadline_date": "2027-01-02",
        "recommended_q_count": 4,
        "patterns_to_cover": [
            "Longest Increasing / Non-decreasing Subsequence (LIS) reductions",
            "DP table evaluation order (row-major vs diagonal dependencies)",
            "Length-constrained shortest path DP (Bellman-Ford k-step recurrence)"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Dynamic Programming Dependency Orders",
                "points": [
                    "A bottom-up DP loop order is valid iff every subproblem `(i', j')` used on the RHS is already computed before `(i, j)`.",
                    "Both row-major (`i` then `j`) and anti-diagonal (`s = i + j`) satisfy `T[i-1][j]` and `T[i][j-1]` dependencies!",
                    "Min replacements to sort an array = `n - LNDS(array)` (Longest Non-Decreasing Subsequence)."
                ],
                "formulas": [
                    "d_{k+1}(u) <= d_k(u) always (allowing one more edge never increases min weight)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Counterexample Check for Graph DP Statements",
                "trick": "Graphs with negative edge weights can make `d_k(u) > d_k(v)` even along a shortest path! Always test with a 3-node negative-edge example.",
                "trap_warning": "TRAP: Longest Non-Decreasing Subsequence allows `<=` (equal elements), whereas Longest Strictly Increasing uses `<`."
            }
        ]
    },
    {
        "id": "dl_bool_kmap",
        "section_id": "dl",
        "section_name": "Digital Logic",
        "title": "Boolean Algebra, Logic Gates & K-Map Minimization",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 11,
        "deadline_date": "2027-01-03",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "4-variable K-map SOP minimization & cyclic prime implicants (MSQs)",
            "SOP <-> POS conversion & minterm/maxterm duality",
            "Boolean algebra identities (Consensus theorem, XOR/XNOR equivalence)",
            "3-input Majority / circuit output simplification"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Core Boolean Laws & K-Maps",
                "points": [
                    "Complement of SOP `sum m(S)` is `sum m(U - S)` = `prod M(S)`.",
                    "Consensus Theorem: `AB + A'C + BC = AB + A'C`.",
                    "XOR vs XNOR: `(P' XOR Q) = (P XOR Q') = (P XNOR Q)`. Odd number of complements flips XOR <-> XNOR; even number preserves it."
                ],
                "formulas": [
                    "Majority(a,b,c) = ab + bc + ac = sum m(3, 5, 6, 7) = prod M(0, 1, 2, 4)",
                    "4-var K-map Gray code order: 00, 01, 11, 10 (check wrap-around edges & corners!)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Truth-Table Plug-In for 2/3-Variable MSQs",
                "trick": "For 2-variable or 3-variable Boolean equivalences (like `CS1_2026_Q21`), evaluate all 4 rows `(00, 01, 10, 11)` in 15 seconds — zero algebra slips!",
                "trap_warning": "TRAP: In K-map MSQs, multiple distinct minimal SOP expressions can exist when there are cyclic prime implicants — check EVERY option against the exact minterm set!"
            }
        ]
    },
    {
        "id": "dl_num_rep",
        "section_id": "dl",
        "section_name": "Digital Logic",
        "title": "Number Representation & IEEE 754 Floating Point",
        "tier": "Tier 1",
        "allocated_hours": 3.5,
        "deadline_day": 11,
        "deadline_date": "2027-01-03",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "IEEE 754 Single Precision Hex <-> Decimal conversion & arithmetic",
            "Sign-extension in 2's complement (e.g. 4-bit to 8-bit/16-bit)",
            "Overflow conditions in 2's complement vs Sign-Magnitude",
            "Cross-radix (base-5, base-7, base-8, base-16) conversions"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "2's Complement & Overflow",
                "points": [
                    "Range of `n`-bit 2's complement: `[-2^(n-1), 2^(n-1) - 1]`. Sign-extension copies the MSB (sign bit) leftward!",
                    "2's complement overflow happens when two positives sum to negative, or two negatives sum to positive.",
                    "Sign-magnitude `n`-bit range: `[-(2^(n-1)-1), +(2^(n-1)-1)]` (for 8-bit: `-127` to `+127`)."
                ],
                "formulas": [
                    "IEEE 754 Single (32-bit): 1 Sign (S), 8 Exp (E, bias=127), 23 Mantissa (M)",
                    "Normalized (1 <= E <= 254): (-1)^S * (1.M)_2 * 2^(E - 127)",
                    "Largest finite single-precision: S=0, E=11111110 (254), M=all 1s (E=255 is Inf/NaN!)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Fast Hex-to-IEEE-754 Decoding",
                "trick": "Write the top 3 hex digits in binary (12 bits): bit 11 is Sign, bits 10..3 are `E`, and bit 2..0 start `M`. E.g. `0x41400000`: `0100 0001 0100...` -> `S=0, E=10000010 (130 -> exp +3), M=.100 -> 1.5 * 2^3 = 12`!",
                "trap_warning": "TRAP: In IEEE 754, `E = 255 (11111111)` is NOT a normal number — it represents Infinity (M=0) or NaN (M!=0)!"
            }
        ]
    },
    {
        "id": "dl_comb_seq",
        "section_id": "dl",
        "section_name": "Digital Logic",
        "title": "Combinational & Sequential Circuits (MUX, Counters, FSM)",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 12,
        "deadline_date": "2027-01-04",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Cascaded MUX / Decoder-to-MUX Boolean evaluation",
            "Synchronous counter next-state table -> Flip-flop input equations (D/JK/T)",
            "Ripple counter frequency division (f_out = f_in / 2^n)",
            "FSM state minimization (partitioning / implication table)"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Combinational & Sequential Rules",
                "points": [
                    "2:1 MUX with select `S`: `Y = S' I0 + S I1`. Active-high 2:4 Decoder outputs `Di = 1` iff `(A,B)` equals binary `i`.",
                    "D Flip-Flop characteristic equation: `Q+ = D`.",
                    "In an `n`-bit ripple counter, the last flip-flop divides clock frequency by `2^n` (period multiplied by `2^n`).",
                    "FSM minimization: Partition states by `(out0, out1)` first (0-equivalence), then refine until next-state equivalence classes stabilize."
                ],
                "formulas": [
                    "n-bit ripple counter clock frequency: f_clk = 2^n / T_last"
                ]
            }
        ],
        "tricks": [
            {
                "title": "D-FF Equation Shortcut",
                "trick": "For D flip-flops, `D1 = Q1+` and `D0 = Q0+`. Plug 2–3 rows of the truth table directly into options (A)–(D) to eliminate wrong choices in 20 seconds!",
                "trap_warning": "TRAP: In `n`-bit ripple counters, `T_last = 2^n * T_clk`, so `f_clk = 2^n / T_last` — watch units (`us` vs `kHz`: `1 / 1 us = 1000 kHz`)."
            }
        ]
    }
]

SOLVED_PART1 = {
    "CS1_2024_Q18": {
        "qid": "CS1_2024_Q18", "pattern": "Loop termination & integer division", "answer": "C",
        "options": {"A": "The program prints 9 as output", "B": "The program prints 10 as output", "C": "The program gets stuck in an infinite loop", "D": "The program prints 6 as output"},
        "trick": "Integer division `a / 12` becomes `0` whenever `0 <= a < 12`, trapping `a` at `1` forever!",
        "solution_steps": [
            "Initially `a = 6`, `b = 0`. Since `6 < 10`, enter while loop.",
            "Iteration 1: `a = 6 / 12 + 1 = 0 + 1 = 1` (integer division). `a += 0` keeps `a = 1`.",
            "Iteration 2+: `a = 1 < 10`, so `a = 1 / 12 + 1 = 1` again.",
            "Loop never terminates -> infinite loop. Correct: (C)."
        ]
    },
    "CS1_2024_Q19": {
        "qid": "CS1_2024_Q19", "pattern": "Recursion before vs after output", "answer": "C",
        "options": {"A": "The program will not terminate", "B": "The program will terminate with no output", "C": "The program will terminate with 4321 as output", "D": "The program will terminate with 1234 as output"},
        "trick": "Recursive call happens BEFORE `putchar(a)` and `a` is local to `fX()` -> stack reversal of input!",
        "solution_steps": [
            "`a` is local to `fX()`, so each stack frame stores its own character.",
            "Calls 1..4 read `'1'..'4'` and recurse immediately; Call 5 reads `'\\n'` and returns.",
            "Unwinding prints `'4'`, `'3'`, `'2'`, `'1'` -> `4321`. Correct: (C)."
        ]
    },
    "CS1_2024_Q33": {
        "qid": "CS1_2024_Q33", "pattern": "Custom operator precedence & associativity", "answer": "6", "options": None,
        "trick": "Parenthesize strictly from Highest precedence (+) down to Lowest (/) respecting Left/Right associativity.",
        "solution_steps": [
            "Expression: `3 + 1 + 5 * 2 / 7 + 2 - 4 - 7 - 6 / 2`.",
            "1) `+` (Highest, Left): `(3+1+5)=9` and `(7+2)=9` -> `9 * 2 / 9 - 4 - 7 - 6 / 2`.",
            "2) `-` (High, Right): `9 - (4 - (7 - 6)) = 9 - (4 - 1) = 6` -> `9 * 2 / 6 / 2`.",
            "3) `*` (Medium, Right): `18 / 6 / 2`.",
            "4) `/` (Low, Right): `18 / (6 / 2) = 18 / 3 = 6`. Answer: 6."
        ]
    },
    "CS2_2024_Q13": {
        "qid": "CS2_2024_Q13", "pattern": "Parameter evaluation order", "answer": "A",
        "options": {"A": "20101020", "B": "10202010", "C": "20102010", "D": "10201020"},
        "trick": "Arguments `g(10), h(20)` evaluate right-to-left (`20` then `10`), THEN `f` executes top-to-bottom (`10` then `20`)!",
        "solution_steps": [
            "Right-to-left argument evaluation: `h(20)` prints `20`, `g(10)` prints `10`.",
            "Inside `f(10, 20)`: `g(10)` prints `10`, then `h(20)` prints `20`.",
            "Combined output: `20101020`. Correct: (A)."
        ]
    },
    "CS2_2024_Q36": {
        "qid": "CS2_2024_Q36", "pattern": "Pointer subtraction vs value subtraction", "answer": "B",
        "options": {"A": "4,8", "B": "1,5", "C": "8,5", "D": "1,8"},
        "trick": "`q - p` counts elements (NOT bytes!), while `*q - *p` subtracts the double values.",
        "solution_steps": [
            "`p = &a[0]`, `q = p + 1 = &a[1]`.",
            "`q - p` = `1` (element offset).",
            "`*q - *p` = `25.0 - 20.0 = 5.0` -> `(int)5.0 = 5`.",
            "Output: `1,5`. Correct: (B)."
        ]
    },
    "CS1_2025_Q61": {
        "qid": "CS1_2025_Q61", "pattern": "Recursive array run-counting", "answer": "5", "options": None,
        "trick": "`foo` adds 1 at each change `S[0] != S[1]` plus 1 at the end -> counts consecutive runs!",
        "solution_steps": [
            "Runs in `{0, 1, 2, 2, 2, 0, 0, 1, 1}` are `[0], [1], [2,2,2], [0,0], [1,1]` -> 5 runs.",
            "Equivalently, 4 adjacent differences (`0!=1, 1!=2, 2!=0, 0!=1`) + 1 base case = `5`."
        ]
    },
    "CS1_2026_Q34": {
        "qid": "CS1_2026_Q34", "pattern": "Block shadowing in C", "answer": "9", "options": None,
        "trick": "`int i = 0;` inside `if(i < j)` shadows parameter `i` and dies at the closing brace `}`!",
        "solution_steps": [
            "`func(9, 10)` enters `if(9 < 10)` and declares inner `int i = 0`.",
            "Inner `i` increments to 10; outer parameter `i` stays `9`.",
            "After `if`, `printf(\"%d\", i)` prints outer parameter `i` = `9`."
        ]
    },
    "CS1_2026_Q61": {
        "qid": "CS1_2026_Q61", "pattern": "Iterated-log recursion in C", "answer": "65536", "options": None,
        "trick": "`bar(n) = floor(log2(n))`, so `foo` counts iterated logs: smallest `n` for `k` steps is the tower `2^(2^(...))` -> `1, 2, 4, 16, 65536`!",
        "solution_steps": [
            "`bar(n) = floor(log2(n))` for `n >= 1` (`bar(1)=0, bar(2)=1, bar(4)=2, bar(16)=4, bar(65536)=16`).",
            "`foo(1) = 1`.",
            "For `foo(n) = 2`, need smallest `n` with `bar(n) = 1` -> `n = 2`.",
            "For `foo(n) = 3`, need smallest `n` with `bar(n) = 2` -> `n = 4`.",
            "For `foo(n) = 4`, need smallest `n` with `bar(n) = 4` -> `n = 16`.",
            "For `foo(n) = 5`, need smallest `n` with `bar(n) = 16` -> `n = 2^16 = 65536`."
        ]
    },
    "CS2_2026_Q60": {
        "qid": "CS2_2026_Q60", "pattern": "Pointer aliasing trace", "answer": "9", "options": None,
        "trick": "`ptr = &c` points to `c` (20), while `a = *(&b)` sets `a = b` (11).",
        "solution_steps": [
            "`a=5, b=11, c=20` -> `ptr=&a; *ptr=c` sets `a=20`.",
            "`ptr=&c;` -> `*ptr` is `c` (20).",
            "`a = *(&b);` -> `a` becomes `11`.",
            "`c = *ptr - a = 20 - 11 = 9`. Output: `9`."
        ]
    },
    "CS2_2024_Q48": {
        "qid": "CS2_2024_Q48", "pattern": "Bounded two-stack permutation", "answer": "D",
        "options": {"A": "100, 200, 400, 300", "B": "200, 300, 400, 100", "C": "400, 200, 100, 300", "D": "300, 200, 400, 100"},
        "trick": "`S2` capacity is 2, so you can park at most 2 elements in `S2` while outputting from `S1`!",
        "solution_steps": [
            "`PushToS2` (400 -> S2), `GenerateOutput` (300), `GenerateOutput` (200).",
            "`PushToS1` (400 -> S1), `GenerateOutput` (400), `GenerateOutput` (100).",
            "Sequence `300, 200, 400, 100` is achievable! (A) and (B) need parking 3 items in S2; (C) cannot reverse {300,200,100} into 200,100,300. Correct: (D)."
        ]
    },
    "CS2_2025_Q45": {
        "qid": "CS2_2025_Q45", "pattern": "O(1) Min-Stack augmentation", "answer": "A",
        "options": {"A": "Keep with every record in the stack, a pointer to the record with the smallest key below it.", "B": "Keep a pointer to the record with the smallest key in the stack.", "C": "Keep an auxiliary array in which the key values of the records in the stack are maintained in sorted order.", "D": "Keep a Min-Heap in which the key values of the records in the stack are maintained."},
        "trick": "Storing the running-min pointer inside EVERY stack node gives O(1) rollback on POP.",
        "solution_steps": [
            "Option (A) maintains O(1) PUSH, O(1) POP, and O(1) MIN.",
            "(B) breaks on POP when min is removed; (C) & (D) worsen PUSH/POP beyond O(1). Correct: (A)."
        ]
    },
    "CS1_2026_Q39": {
        "qid": "CS1_2026_Q39", "pattern": "Recursive linked list length", "answer": "B",
        "options": {"A": "E1: head == NULL, E2: 1 + getListSize(head)", "B": "E1: head->next == NULL, E2: 1 + getListSize(head->next)", "C": "E1: head == NULL, E2: 1 + getListSize(head->next)", "D": "E1: head->next == NULL, E2: 1 + getListSize(head)"},
        "trick": "`if(E1) return 1;` returns 1 (not 0), so `E1` must check the single-node base case `head->next == NULL`!",
        "solution_steps": [
            "List is non-empty. Single-node list has `head->next == NULL` and returns `1`.",
            "Recursive step advances to `head->next` and adds 1: `1 + getListSize(head->next)`. Correct: (B)."
        ]
    },
    "CS2_2026_Q50": {
        "qid": "CS2_2026_Q50", "pattern": "Stack + Queue output reconstruction", "answer": ["A", "B"],
        "options": {"A": "1S, 2Q, 3S, 4S, 5Q", "B": "1Q, 2Q, 3S, 4S, 5Q", "C": "1Q, 2Q, 3Q, 4S, 5S", "D": "1S, 2S, 3S, 4Q, 5Q"},
        "trick": "Element `1` at position 3 can either be bottom of S or front of Q — test all 4 options directly!",
        "solution_steps": [
            "(A) S=[1,3,4]->pops 4,3,1; Q=[2,5]->dequeues 2,5 -> `4 3 1 2 5` (Valid).",
            "(B) S=[3,4]->pops 4,3; Q=[1,2,5]->dequeues 1,2,5 -> `4 3 1 2 5` (Valid).",
            "(C) gives `5 4 1 2 3`; (D) gives `3 2 1 4 5`. Correct: (A), (B)."
        ]
    },
    "CS1_2024_Q41": {
        "qid": "CS1_2024_Q41", "pattern": "Bottom-up Build-Max-Heap", "answer": "D",
        "options": {"A": "82, 90, 101", "B": "82, 11, 93", "C": "131, 11, 93", "D": "131, 111, 90"},
        "trick": "Max-heapify puts global max `131` at root `A[0]`, and max of left/right subtrees (`111`, `90`) at `A[1], A[2]`.",
        "solution_steps": [
            "Heapify bottom-up from index 4 down to 0 on `[82, 101, 90, 11, 111, 75, 33, 131, 44, 93]`.",
            "Index 3 (`11`) swaps with `131`; index 1 (`101`) swaps with `131`; index 0 (`82`) swaps with `131` then `111`.",
            "Result starts with `131, 111, 90`. Correct: (D)."
        ]
    },
    "CS1_2024_Q43": {
        "qid": "CS1_2024_Q43", "pattern": "Min-Heap max element index count", "answer": "A",
        "options": {"A": "53", "B": "52", "C": "27", "D": "1"},
        "trick": "In a Min-Heap of `n` distinct keys, max can sit at ANY leaf -> `ceil(n/2)` choices.",
        "solution_steps": [
            "Max cannot be an internal node (it would be smaller than its child).",
            "Number of leaves in 105-node complete binary tree = `ceil(105 / 2) = 53`. Correct: (A)."
        ]
    },
    "CS2_2024_Q39": {
        "qid": "CS2_2024_Q39", "pattern": "BST invariant from key set", "answer": "A",
        "options": {"A": "Inorder traversal of T can be determined from V", "B": "Root node of T can be determined from V", "C": "Preorder traversal of T can be determined from V", "D": "Postorder traversal of T can be determined from V"},
        "trick": "Inorder traversal of a BST is ALWAYS the sorted order of `V`, regardless of insertion sequence.",
        "solution_steps": [
            "Without insertion sequence, root, preorder, and postorder vary.",
            "Inorder of any BST is always `sorted(V)`. Correct: (A)."
        ]
    },
    "CS1_2025_Q35": {
        "qid": "CS1_2025_Q35", "pattern": "Heap height in edges", "answer": "5", "options": None,
        "trick": "Height of a complete binary tree with `n` nodes = `floor(log2(n))`.",
        "solution_steps": [
            "For `n = 32`, `floor(log2(32)) = 5`. Answer: `5`."
        ]
    },
    "CS1_2026_Q23": {
        "qid": "CS1_2026_Q23", "pattern": "1-indexed heap non-leaf indices", "answer": ["B", "C"],
        "options": {"A": "(n+1)/2", "B": "(n-1)/2", "C": "(n-3)/2", "D": "n"},
        "trick": "For odd `n` in 1-indexed heap, internal nodes are `1 .. (n-1)/2` and leaves start at `(n+1)/2`!",
        "solution_steps": [
            "Last internal node = `floor(n/2) = (n-1)/2` (since `n` is odd).",
            "Leaves are `(n+1)/2 .. n` -> `(A)` and `(D)` ARE leaves.",
            "Both `(B) (n-1)/2` and `(C) (n-3)/2` are `<= floor(n/2)`, so neither is a leaf. Correct: (B), (C)."
        ]
    },
    "CS1_2026_Q62": {
        "qid": "CS1_2026_Q62", "pattern": "BST Preorder to Postorder position", "answer": "7", "options": None,
        "trick": "Split Preorder around root `50`: left `< 50` (5 nodes) all come BEFORE right `> 50` in postorder!",
        "solution_steps": [
            "Left subtree of `50` has 5 nodes `{25, 13, 40, 30, 47}` -> positions 1..5 in postorder.",
            "Right subtree preorder is `75, 60, 70, 80, 77` -> root `75`, left child `60` (with right child `70`), right child `80` (with left child `77`).",
            "Postorder of `60` subtree: `70, 60` -> so `60` is at position `5 + 2 = 7`.",
            "Full postorder: `[13, 30, 47, 40, 25, 70, 60, 77, 80, 75, 50]` -> `60` is 7th. Answer: `7`."
        ]
    },
    "CS1_2024_Q42": {
        "qid": "CS1_2024_Q42", "pattern": "T(sqrt(n)) recurrence", "answer": "A",
        "options": {"A": "T(n) = Theta(n log log n)", "B": "T(n) = Theta(n log n)", "C": "T(n) = Theta(n^2 log n)", "D": "T(n) = Theta(n^2 log log n)"},
        "trick": "Divide by `n`: `T(n)/n = T(sqrt(n))/sqrt(n) + 1`, and `sqrt` takes `log log n` steps to reach 2!",
        "solution_steps": [
            "Let `S(n) = T(n)/n`. Then `S(n) = S(n^(1/2)) + 1`.",
            "Substitute `n = 2^(2^k)`: `S` drops `k -> k-1` per step, taking `k = log2(log2 n)` steps -> `S(n) = Theta(log log n)`.",
            "Thus `T(n) = n * S(n) = Theta(n log log n)`. Correct: (A)."
        ]
    },
    "CS1_2025_Q20": {
        "qid": "CS1_2025_Q20", "pattern": "Linear recurrence with n*2^n", "answer": "A",
        "options": {"A": "T(n) = Theta(n^2 * 2^n)", "B": "T(n) = Theta(n * 2^n)", "C": "T(n) = Theta((log n)^2 * 2^n)", "D": "T(n) = Theta(4^n)"},
        "trick": "Divide by `2^n`: `T(n)/2^n = T(n-1)/2^(n-1) + n`, which sums `1 + 2 + ... + n = Theta(n^2)`!",
        "solution_steps": [
            "Let `S(n) = T(n) / 2^n`. Then `S(n) = S(n-1) + n`, `S(0) = 1`.",
            "`S(n) = 1 + n(n+1)/2 = Theta(n^2)`.",
            "Multiply back by `2^n`: `T(n) = Theta(n^2 * 2^n)`. Correct: (A)."
        ]
    },
    "CS1_2026_Q17": {
        "qid": "CS1_2026_Q17", "pattern": "Coupled Master Theorem recurrences", "answer": "A",
        "options": {"A": "T1(n) = Theta(n^2)", "B": "T1(n) = Theta(n^2 log2 n)", "C": "T1(n) = Theta(n^(log4 5))", "D": "T1(n) = Theta(n^(log4 5) log2 n)"},
        "trick": "Solve `T2(n)` first (`n^(log4 5) ~ n^1.16`), then plug into `T1(n)` where `n^(log2 4) = n^2` dominates `n^1.16`!",
        "solution_steps": [
            "For `T2(n) = 5T2(n/4) + Theta(log^2 n)`: `n^(log4 5) approx n^1.16` dominates `log^2 n` -> `T2(n) = Theta(n^(log4 5))`.",
            "For `T1(n) = 4T1(n/2) + Theta(n^(log4 5))`: `n^(log2 4) = n^2` polynomially dominates `n^1.16` -> Case 1 of Master Theorem.",
            "Hence `T1(n) = Theta(n^2)`. Correct: (A)."
        ]
    },
    "CS2_2026_Q24": {
        "qid": "CS2_2026_Q24", "pattern": "Asymptotic growth ranking", "answer": "A",
        "options": {"A": "log(n), n^(1/3), 2^(log n), log(n!)", "B": "n^(1/3), log(n), log(n!), 2^(log n)", "C": "log(n), n^(1/3), log(n!), 2^(log n)", "D": "2^(log n), n^(1/3), log(n), log(n!)"},
        "trick": "`2^(log2 n) = n` and `log(n!) = Theta(n log n)`!",
        "solution_steps": [
            "Simplify: `log n`, `n^(1/3)`, `2^(log2 n) = n`, `log(n!) = Theta(n log n)`.",
            "Increasing order: `log n < n^(1/3) < n < n log n`. Correct: (A)."
        ]
    },
    "CS2_2026_Q38": {
        "qid": "CS2_2026_Q38", "pattern": "Optimal complexity of condition check", "answer": "A",
        "options": {"A": "Theta(n)", "B": "Theta(log n)", "C": "Theta(n log n)", "D": "Theta(n^2)"},
        "trick": "Strict increasing differences `(A[i+1]-A[i]) > (A[j+1]-A[j])` for all `i > j` just means adjacent differences are strictly increasing!",
        "solution_steps": [
            "Let `D[i] = A[i+1] - A[i]`. Condition holds iff `D[1] < D[2] < ... < D[n-1]`.",
            "Checking adjacent pairs of `D` takes one linear scan `O(n)` and requires reading all `n` elements `Omega(n)`.",
            "Optimal complexity: `Theta(n)`. Correct: (A)."
        ]
    },
    "CS1_2024_Q17": {
        "qid": "CS1_2024_Q17", "pattern": "Single-pass sortedness check bounds", "answer": "A",
        "options": {"A": "both O(N) and Omega(N)", "B": "O(N) but not Omega(N)", "C": "Omega(N) but not O(N)", "D": "neither O(N) nor Omega(N)"},
        "trick": "Worst-case input (an already sorted array!) forces the single pass to inspect all `N-1` adjacent pairs.",
        "solution_steps": [
            "Upper bound: single pass makes at most `N-1` comparisons -> `O(N)`.",
            "Worst-case lower bound: if array is sorted, loop cannot early-exit and makes `N-1` comparisons -> `Omega(N)`.",
            "Hence both `O(N)` and `Omega(N)`. Correct: (A)."
        ]
    },
    "CS1_2025_Q33": {
        "qid": "CS1_2025_Q33", "pattern": "Bubble sort swap count on reverse-sorted array", "answer": "435", "options": None,
        "trick": "Reverse-sorted array has maximum inversions `n(n-1)/2` — every comparison swaps!",
        "solution_steps": [
            "`fun()` is Bubble Sort. On a descending array of `n = 30` distinct integers, every pair `(j, j+1)` is inverted.",
            "Total swaps = `n(n-1)/2 = 30 * 29 / 2 = 435`."
        ]
    },
    "CS1_2025_Q65": {
        "qid": "CS1_2025_Q65", "pattern": "Double hashing trace", "answer": "10", "options": None,
        "trick": "Compute `h1(k) = k mod 11` and `h2(k) = 1 + (k mod 7)` step-by-step and mark occupied slots.",
        "solution_steps": [
            "63: `h1=8` -> slot 8.",
            "50: `h1=6` -> slot 6.",
            "25: `h1=3` -> slot 3.",
            "79: `h1=2` -> slot 2.",
            "67: `h1=1` -> slot 1.",
            "24: `h1=2` (collision), `h2 = 1 + (24 mod 7) = 4`. `i=1`: `(2+4)%11 = 6` (collision); `i=2`: `(2+8)%11 = 10` (free!). Slot = `10`."
        ]
    },
    "CS1_2026_Q24": {
        "qid": "CS1_2026_Q24", "pattern": "Linear probing empty slots", "answer": "C",
        "options": {"A": "0", "B": "10", "C": "2", "D": "1"},
        "trick": "Remember `h(x) = (x + 7) mod 11` wraps around 10 -> 0!",
        "solution_steps": [
            "1: `(1+7)%11 = 8` -> slot 8.",
            "13: `(13+7)%11 = 9` -> slot 9.",
            "22: `(22+7)%11 = 7` -> slot 7.",
            "15: `(15+7)%11 = 0` -> slot 0.",
            "11: `(11+7)%11 = 7` (occ) -> 8 (occ) -> 9 (occ) -> 10 (free!).",
            "24: `(24+7)%11 = 9` (occ) -> 10 (occ) -> 0 (occ) -> 1 (free!).",
            "Empty slots: `{2,3,4,5,6}`. Among options, ONLY `2` (C) is empty!"
        ]
    },
    "CS2_2026_Q30": {
        "qid": "CS2_2026_Q30", "pattern": "Chaining longest chain", "answer": "3", "options": None,
        "trick": "Compute `k mod 9` for each key and tally bucket frequencies.",
        "solution_steps": [
            "5%9=5, 28%9=1, 19%9=1, 15%9=6, 26%9=8, 33%9=6, 12%9=3, 17%9=8, 10%9=1.",
            "Bucket 1 has `{28, 19, 10}` (length 3); buckets 6, 8 have length 2.",
            "Longest chain length = `3`."
        ]
    },
    "CS2_2026_Q32": {
        "qid": "CS2_2026_Q32", "pattern": "Merge sort void merges", "answer": "3", "options": None,
        "trick": "Merge of sorted `L` and `R` is void iff `max(L) <= min(R)`!",
        "solution_steps": [
            "Level 1 pairs: `[10],[7]` (10>7, no); `[8],[19]` (8<=19, VOID #1); `[41],[35]` (41>35, no); `[25],[31]` (25<=31, VOID #2).",
            "Level 2 pairs: `[7,10],[8,19]` (10>8, no); `[35,41],[25,31]` (41>25, no).",
            "Level 3 root: `[7,8,10,19],[25,31,35,41]` -> `19 <= 25` (VOID #3!).",
            "Total void merges = `3`."
        ]
    },
    "CS1_2024_Q45": {
        "qid": "CS1_2024_Q45", "pattern": "Directed graph where DFS tree == BFS tree", "answer": ["C"],
        "options": {"A": "There are no back-edges in G with respect to the tree T", "B": "There are no cross-edges in G with respect to the tree T", "C": "There are no forward-edges in G with respect to the tree T", "D": "The only edges in G are the edges in T"},
        "trick": "In BFS from `r`, no edge can jump forward >1 level (so forward edges are impossible!), whereas cross edges `(u,v)` at the same BFS level CAN exist in a shared DFS+BFS tree!",
        "solution_steps": [
            "Counterexample for (A) and (D): `r -> a -> b` with back-edge `b -> r`. `T = {r->a, a->b}` is both a DFS tree and a BFS tree.",
            "Counterexample for (B): `r -> u, r -> v, u -> v`. BFS from `r` gives `T = {r->u, r->v}` (levels 0 and 1). DFS from `r` visiting `v` before `u` gives the SAME tree `T` and classifies `(u,v)` as a cross-edge!",
            "For (C): Suppose `(u, v)` is a forward edge in `T` (so `u` is a proper ancestor of `v` at distance >= 2 in `T`). Then in BFS from `r`, `level(v) <= level(u) + 1`, contradicting that `T` has `v` at depth >= `depth(u) + 2`. Thus no forward edges can exist. Correct: (C)."
        ]
    },
    "CS1_2024_Q60": {
        "qid": "CS1_2024_Q60", "pattern": "DFS forest edges & connected components", "answer": "60", "options": None,
        "trick": "In any forest, `components = vertices - edges`!",
        "solution_steps": [
            "A spanning forest on `|V| = 100` vertices with `k` connected components has `|V| - k` tree edges.",
            "`100 - k = 40` => `k = 60`."
        ]
    },
    "CS2_2024_Q59": {
        "qid": "CS2_2024_Q59", "pattern": "Counting distinct MSTs", "answer": "9", "options": None,
        "trick": "Lock in weight-1 edges first (`ab, af, cd, de`), then pick 1 of 3 weight-2 edges from left `{a,b,f}` to `g` and 1 of 3 weight-2 edges from right `{c,d,e}` to `g`!",
        "solution_steps": [
            "Weight-1 edges `ab, af, cd, de` form no cycles, so all 4 are in every MST, leaving 3 components: `{a,b,f}`, `{c,d,e}`, `{g}`.",
            "To connect `{a,b,f}` to `{g}` with minimum cost, choose any 1 of the 3 weight-2 edges `(ag, bg, fg)` -> 3 choices.",
            "To connect `{c,d,e}` to `{g}` with minimum cost, choose any 1 of the 3 weight-2 edges `(cg, dg, eg)` -> 3 choices.",
            "Total distinct MSTs = `3 * 3 = 9`."
        ]
    },
    "CS1_2025_Q64": {
        "qid": "CS1_2025_Q64", "pattern": "Threshold edge weight for every MST", "answer": "5", "options": None,
        "trick": "Edge `(B,C)` with weight `x` is in EVERY MST iff `x` is strictly less than the heaviest edge on every alternative path from `B` to `C`!",
        "solution_steps": [
            "Alternative paths from B to C in the 4-vertex graph: `B-D-C` (max edge = 8), `B-A-C` (max edge = 7), `B-D-A-C` (edges 1, 6, 3 -> max edge = `6`).",
            "The minimum over alternative paths of their bottleneck edge is `6` (via `B-D-A-C`, edge `A-D` of weight 6).",
            "For `(B,C)` to be in EVERY MST (strictly cheaper than 6), `x < 6`. Max integer `x = 5`."
        ]
    },
    "CS2_2025_Q59": {
        "qid": "CS2_2025_Q59", "pattern": "Tree diameter via two BFS runs", "answer": "6", "options": None,
        "trick": "Two-BFS finds the exact diameter (longest path in edges) of any tree!",
        "solution_steps": [
            "From any starting node `v`, BFS reaches a farthest endpoint `u` of a diameter.",
            "Second BFS from `u` finds `z`, the opposite endpoint of the diameter.",
            "Tracing the longest path from the leftmost bottom leaf (depth 2 from left hub) through the spine to the rightmost leaf gives `6` edges."
        ]
    },
    "CS1_2026_Q50": {
        "qid": "CS1_2026_Q50", "pattern": "DFS Parenthesis Theorem on DAG", "answer": ["B", "D"],
        "options": {"A": "d[u] < d[v] < f[v] < f[u]", "B": "d[v] < d[u] < f[u] < f[v]", "C": "d[v] < f[v] < d[u] < f[u]", "D": "d[u] < d[v] < f[u] < f[v]"},
        "trick": "In a DAG there are NO back edges (eliminates B), and by Parenthesis Theorem intervals never partially overlap (eliminates D)!",
        "solution_steps": [
            "(A) Tree/Forward edge `(u,v)`: `d[u] < d[v] < f[v] < f[u]` (valid in DAG).",
            "(C) Cross edge `(u,v)`: `d[v] < f[v] < d[u] < f[u]` (valid in DAG, e.g. `v` explored before `u`).",
            "(B) `d[v] < d[u] < f[u] < f[v]` means `v` is an ancestor of `u`, making `(u,v)` a back-edge -> forms a cycle, impossible in a DAG!",
            "(D) `d[u] < d[v] < f[u] < f[v]` violates the DFS Parenthesis Theorem -> impossible in any graph! Both (B) and (D) can never occur."
        ]
    },
    "CS2_2026_Q37": {
        "qid": "CS2_2026_Q37", "pattern": "DAG single-source shortest path complexity", "answer": "A",
        "options": {"A": "Theta(m + n)", "B": "Theta(m + n log n)", "C": "Theta(nm)", "D": "Theta(n^3)"},
        "trick": "In a DAG, topological sort + single-pass edge relaxation runs in linear `Theta(V + E)` = `Theta(m + n)`!",
        "solution_steps": [
            "Run topological sort in `Theta(m + n)` time.",
            "Process reachable vertices in topological order, relaxing each outgoing edge once -> `Theta(m + n)`. Correct: (A)."
        ]
    },
    "CS2_2024_Q35": {
        "qid": "CS2_2024_Q35", "pattern": "Min replacements to sort (LNDS)", "answer": "3", "options": None,
        "trick": "Keep the Longest Non-Decreasing Subsequence untouched and replace all other `n - LNDS` elements!",
        "solution_steps": [
            "Array `A = [2, 5, 3, 1, 4, 2, 6]` has length `7`.",
            "Longest Non-Decreasing Subsequence: `[2, 3, 4, 6]` (length 4).",
            "Minimum elements to replace = `7 - 4 = 3`."
        ]
    },
    "CS1_2026_Q41": {
        "qid": "CS1_2026_Q41", "pattern": "Bellman-Ford k-hop DP properties", "answer": "A",
        "options": {"A": "Only S1 is true", "B": "Only S2 is true", "C": "Both S1 and S2 are true", "D": "Neither S1 nor S2 is true"},
        "trick": "Edge weights are integers (can be NEGATIVE!), so `d_k(u)` could be > `d_k(v)` if `(u,v)` has negative weight!",
        "solution_steps": [
            "S1: Allowing up to `k+1` edges includes all paths of length `<= k`, so `d_{k+1}(u) <= d_k(u)` is ALWAYS true.",
            "S2: Counterexample: `s --(1)--> u --(-5)--> v` and `s --(10)--> v`? Wait: for `k=1`, `d_1(u) = 1`, `d_1(v) = 10` (Wait: with `s->v` of weight `-2` vs `u->v` of `-5`: `s->u(10)->v(-5)` has total 5; if edge `s->v` has weight `6`, `d_1(u)=10 > d_1(v)=6`, even though `(u,v)` is on shortest path `10-5=5 < 6`!). Thus S2 is FALSE. Correct: (A)."
        ]
    },
    "CS2_2026_Q39": {
        "qid": "CS2_2026_Q39", "pattern": "2D DP loop dependency order", "answer": "A",
        "options": {"A": "Both algorithms B1 and B2 are correct", "B": "Algorithm B1 is correct, but B2 is incorrect", "C": "Algorithm B2 is correct, but B1 is incorrect", "D": "Both algorithms B1 and B2 are incorrect"},
        "trick": "`T[i][j]` depends on `(i-1, j)` and `(i, j-1)`, both having smaller `i+j` and smaller row/col -> both row-major and anti-diagonal work!",
        "solution_steps": [
            "B1 computes row-by-row (`i` increasing, `j` increasing), so `(i-1, j)` and `(i, j-1)` are already computed.",
            "B2 computes by anti-diagonal `s = i + j` increasing from `2` to `2n`, and `(i-1)+j = i+(j-1) = s-1 < s`, so both dependencies are already computed.",
            "Both B1 and B2 are correct. Correct: (A)."
        ]
    },
    "CS1_2024_Q47": {
        "qid": "CS1_2024_Q47", "pattern": "3-var Majority function SOP/POS", "answer": ["A", "B"],
        "options": {"A": "F(X,Y,Z) = Pi(0,1,2,4)", "B": "F(X,Y,Z) = XY + YZ + XZ", "C": "F(X,Y,Z) is independent of input Y", "D": "F(X,Y,Z) is independent of input X"},
        "trick": "`sum m(3,5,6,7)` is the 3-input Majority function (`XY + YZ + XZ`)!",
        "solution_steps": [
            "Complementary maxterms are `{0,1,2,4}` -> (A) is TRUE.",
            "3-var K-map groups `(3,7)=YZ`, `(5,7)=XZ`, `(6,7)=XY` -> (B) is TRUE.",
            "Depends symmetrically on all 3 variables X, Y, Z -> (C),(D) FALSE. Correct: (A), (B)."
        ]
    },
    "CS1_2025_Q42": {
        "qid": "CS1_2025_Q42", "pattern": "4-var K-map minimization", "answer": "A",
        "options": {"A": "b1'b0' + b2'b0' + b1 b2' b3", "B": "b1'b0' + b2'b0'", "C": "b2'b0' + b1 b2 b3", "D": "b0'b2' + b3'"},
        "trick": "Notice minterm `11` (`1011`) is the only odd minterm (`b0 = 1`), so the minimal SOP MUST have a term with `b3 b2' b1`!",
        "solution_steps": [
            "Minterms: `0, 2, 4, 8, 10, 11, 12`.",
            "Quad `{0, 4, 8, 12}` = `b1' b0'`; Quad `{0, 2, 8, 10}` = `b2' b0'`; Pair `{10, 11}` = `b3 b2' b1`.",
            "Minimal SOP = `b1'b0' + b2'b0' + b3 b2' b1`. Correct: (A)."
        ]
    },
    "CS2_2025_Q43": {
        "qid": "CS2_2025_Q43", "pattern": "4-var K-map symmetry", "answer": ["A", "D"],
        "options": {"A": "w'x'y'z' + wx'y'z' + w'x'yz' + wx'yz' + xz", "B": "w'x'y'z' + w'x'yz' + wx'yz + xz", "C": "w'x'y'z' + wx'y'z' + wx'y'z + xz", "D": "x'z' + xz"},
        "trick": "Notice the K-map is `x'z' + xz` (XNOR of `x` and `z`!) — AND option (A) just splits `x'z'` into 4 explicit minterms!",
        "solution_steps": [
            "From the K-map, 1s appear in rows `00, 10` (`x'=1`) at cols `00, 10` (`z'=1`) -> quad `x'z'`.",
            "And in rows `01, 11` (`x=1`) at cols `01, 11` (`z=1`) -> quad `xz`.",
            "Option (D) is `x'z' + xz`. Option (A) expands `x'z'` into its 4 minterms + `xz`, which is also identically equal! Correct: (A), (D)."
        ]
    },
    "CS1_2026_Q21": {
        "qid": "CS1_2026_Q21", "pattern": "Boolean XOR/XNOR equivalence", "answer": ["A", "C"],
        "options": {"A": "(P XOR Q)'", "B": "P XOR Q", "C": "P' XOR Q", "D": "P' XOR Q'"},
        "trick": "Test all 4 truth-table rows `(P,Q) in {00, 01, 10, 11}`!",
        "solution_steps": [
            "For `(0,0)`: `(1+0) XOR (0) = 1 XOR 0 = 1`.",
            "For `(0,1)`: `(1+1) XOR (1) = 1 XOR 1 = 0`.",
            "For `(1,0)`: `(0+0) XOR (0) = 0 XOR 0 = 0`.",
            "For `(1,1)`: `(0+1) XOR (0) = 1 XOR 0 = 1`.",
            "This is `P XNOR Q`, which equals `(A) (P XOR Q)'` AND `(C) P' XOR Q`. Correct: (A), (C)."
        ]
    },
    "CS2_2026_Q40": {
        "qid": "CS2_2026_Q40", "pattern": "4-var K-map octet reduction", "answer": "B",
        "options": {"A": "A' + B' + C' + D'", "B": "B'", "C": "A'.B' + A.B", "D": "A'"},
        "trick": "8 minterms `{0,1,2,3,8,9,10,11}` = ALL binary numbers where bit `B = 0`!",
        "solution_steps": [
            "In `ABCD`, `0..3` have `A=0, B=0` and `8..11` have `A=1, B=0`, covering all combinations of `A, C, D` with `B=0`.",
            "Minimal SOP = `B'`. Correct: (B)."
        ]
    },
    "CS1_2024_Q64": {
        "qid": "CS1_2024_Q64", "pattern": "Cascaded 2:1 MUX circuit", "answer": "4", "options": None,
        "trick": "`X1=X2=1` fixes M1 output `Q1=1`; `X3=X4=0` fixes M2 output `Q2=0`!",
        "solution_steps": [
            "`Q1 = 1` regardless of `A`, and `Q2 = 0` regardless of `B`.",
            "M3 selects `Q1` when `C=0` and `Q2` when `C=1`, so `Y = C'`.",
            "Out of 8 `(A, B, C)` combos, `C=0` gives 4 combinations (`A in {0,1}, B in {0,1}`). Answer: `4`."
        ]
    },
    "CS1_2025_Q59": {
        "qid": "CS1_2025_Q59", "pattern": "FSM state minimization", "answer": "5", "options": None,
        "trick": "Group states by output pair `(f|0, f|1)` first, then split only if next states fall into different groups!",
        "solution_steps": [
            "0-equivalence (by outputs): `{A, B, C, E}` (0,0), `{D, H}` (1,0), `{F}` (1,1), `{G}` (0,1).",
            "Check `{A,B,C,E}` on `X=0`: `A->F(1,1), C->F(1,1)`, while `B->D(1,0), E->D(1,0)`. So `{A, C}` and `{B, E}` split!",
            "Check `A` vs `C`: on `X=0` both `->F`; on `X=1` `A->B, C->E` (same class `{B,E}`) -> `A ~ C`.",
            "Check `B` vs `E`: both `-> D` on 0 and `-> C` on 1 -> `B ~ E`. Check `D` vs `H`: both `-> G` on 0 and `-> A` on 1 -> `D ~ H`.",
            "Minimal equivalence classes: `{A,C}, {B,E}, {D,H}, {F}, {G}` -> `5` states."
        ]
    },
    "CS2_2025_Q34": {
        "qid": "CS2_2025_Q34", "pattern": "Ripple counter frequency division", "answer": "250", "options": None,
        "trick": "4-bit ripple counter divides clock frequency by `2^4 = 16`, so `f_clk = 16 / T_last`!",
        "solution_steps": [
            "Period at 4th flip-flop = `64 us` -> frequency at 4th FF = `1 / (64 * 10^-6) = 15.625 kHz`.",
            "Input ripple counter clock frequency = `16 * 15.625 kHz = 250 kHz`."
        ]
    },
    "CS1_2026_Q37": {
        "qid": "CS1_2026_Q37", "pattern": "Synchronous D-FF counter design", "answer": "B",
        "options": {"A": "D1 = P Q1 + P' Q0 + Q1 Q0, D0 = P Q0 + P' Q1 + Q1 Q0'", "B": "D1 = P' Q1 + P' Q0 + Q1 Q0, D0 = P' Q0' + P' Q1 + Q1 Q0'", "C": "D1 = P' Q1' + P' Q0 + Q1 Q0, D0 = P' Q0 + P' Q1 + Q1 Q0'", "D": "D1 = P Q1' + P' Q0 + Q1 Q0, D0 = P Q0' + P' Q1 + Q1 Q0'"},
        "trick": "Plug row `(P=0, Q1=1, Q0=1 -> Q1+=1, Q0+=1)` and `(P=1, Q1=0, Q0=1 -> Q1+=0, Q0+=0)` into options!",
        "solution_steps": [
            "Since D-FFs are used, `D1 = Q1+` and `D0 = Q0+`.",
            "K-map for `Q1+` (`minterms (P,Q1,Q0) = 1, 2, 3, 7`) gives `P'Q1 + P'Q0 + Q1Q0`.",
            "K-map for `Q0+` (`minterms 0, 2, 3, 6`) gives `P'Q0' + P'Q1 + Q1Q0'`. Correct: (B)."
        ]
    },
    "CS2_2026_Q59": {
        "qid": "CS2_2026_Q59", "pattern": "2:4 Decoder + 4:1 MUX counting", "answer": "6", "options": None,
        "trick": "Fix `(S1, S0)` case-by-case and count valid `(A, B)` pairs!",
        "solution_steps": [
            "`S1 S0 = 00`: `Y = D0 = A'B'` -> 1 combo (`00`).",
            "`S1 S0 = 01`: `Y = 0` -> 0 combos.",
            "`S1 S0 = 10`: `Y = 1` -> 4 combos (any A,B).",
            "`S1 S0 = 11`: `Y = D3 = AB` -> 1 combo (`11`).",
            "Total = `1 + 0 + 4 + 1 = 6`."
        ]
    },
    "CS1_2024_Q13": {
        "qid": "CS1_2024_Q13", "pattern": "5-bit 2's complement overflow", "answer": "B",
        "options": {"A": "A + B", "B": "A - B", "C": "B - A", "D": "2 * B"},
        "trick": "Convert to signed decimal immediately! 5-bit 2's complement range is `[-16, +15]`.",
        "solution_steps": [
            "`A = 01010_2 = +10`, `B = 11010_2 = -16 + 8 + 2 = -6`.",
            "`A + B = 4` (in range); `B - A = -16` (in range); `2 * B = -12` (in range).",
            "`A - B = 10 - (-6) = +16`, which exceeds `+15` -> OVERFLOW! Correct: (B)."
        ]
    },
    "CS2_2024_Q14": {
        "qid": "CS2_2024_Q14", "pattern": "Largest finite IEEE 754 float", "answer": "B",
        "options": {"A": "S=0, E=01111111, M=all 1s", "B": "S=0, E=11111110, M=all 1s", "C": "S=0, E=11111111, M=all 1s", "D": "S=0, E=01111111, M=all 0s"},
        "trick": "`E = 11111111` (255) is reserved for `Inf` / `NaN`, NOT a valid finite number!",
        "solution_steps": [
            "(C) has `E = 255` and `M != 0`, which encodes `NaN`.",
            "Largest valid finite floating-point number has `S=0`, `E=254 (11111110)`, `M = all 1s`. Correct: (B)."
        ]
    },
    "CS2_2024_Q49": {
        "qid": "CS2_2024_Q49", "pattern": "Cross-radix number equality", "answer": ["A", "B", "D"],
        "options": {"A": "64 in radix-10", "B": "100 in radix-8", "C": "50 in radix-16", "D": "121 in radix-7"},
        "trick": "Convert `224_5` to decimal (`64`), then convert 64 to bases 8, 16, 7.",
        "solution_steps": [
            "`224_5 = 2*25 + 2*5 + 4 = 50 + 10 + 4 = 64_10` -> (A) is TRUE.",
            "`100_8 = 8^2 = 64_10` -> (B) is TRUE.",
            "`50_16 = 5*16 = 80_10` -> (C) FALSE.",
            "`121_7 = 49 + 14 + 1 = 64_10` -> (D) is TRUE. Correct: (A), (B), (D)."
        ]
    },
    "CS1_2025_Q25": {
        "qid": "CS1_2025_Q25", "pattern": "2's complement sign extension", "answer": ["B", "D"],
        "options": {"A": "1000 1010 in 8-bits", "B": "1111 1010 in 8-bits", "C": "1000 0000 0000 1010 in 16-bits", "D": "1111 1111 1111 1010 in 16-bits"},
        "trick": "Sign-extension replicates the sign bit (`1`), NOT zeros!",
        "solution_steps": [
            "`-6` in 4-bit 2's complement is `1010`.",
            "Extending to 8 bits copies `1` -> `1111 1010` (B); extending to 16 bits -> `1111 1111 1111 1010` (D). Correct: (B), (D)."
        ]
    },
    "CS2_2025_Q49": {
        "qid": "CS2_2025_Q49", "pattern": "IEEE 754 hex decoding & relations", "answer": ["A", "B", "C"],
        "options": {"A": "4(X + Y) + Z = 0", "B": "2Y - Z = 0", "C": "4X + 3Z = 0", "D": "X + Y + Z = 0"},
        "trick": "Decode top 3 hex nibbles directly to `(S, E, top M)`!",
        "solution_steps": [
            "`RX = 0xC1100000`: `1 10000010 0010...` -> `S=1, E=130 (+3), 1.001_2 = 1.125` -> `X = -1.125 * 8 = -9`.",
            "`RY = 0x40C00000`: `0 10000001 1000...` -> `S=0, E=129 (+2), 1.1_2 = 1.5` -> `Y = +1.5 * 4 = 6`.",
            "`RZ = 0x41400000`: `0 10000010 1000...` -> `S=0, E=130 (+3), 1.1_2 = 1.5` -> `Z = +1.5 * 8 = 12`.",
            "Check: `4(-9+6)+12 = 0` (A), `2(6)-12 = 0` (B), `4(-9)+3(12) = 0` (C), `-9+6+12 = 9 != 0` (D). Correct: (A), (B), (C)."
        ]
    },
    "CS1_2026_Q36": {
        "qid": "CS1_2026_Q36", "pattern": "IEEE 754 single-precision addition", "answer": "C",
        "options": {"A": "35C80000", "B": "35CC0000", "C": "35E80000", "D": "35EC0000"},
        "trick": "Align smaller exponent to larger exponent (`exp_X - exp_Y = 2`), add mantissas!",
        "solution_steps": [
            "`X = 0x35C00000`: `E = 0x6B = 107`, mantissa `1.1_2` -> `1.1_2 * 2^(-20)`.",
            "`Y = 0x34A00000`: `E = 0x69 = 105`, mantissa `1.01_2` -> `1.01_2 * 2^(-22) = 0.0101_2 * 2^(-20)`.",
            "`Z = X + Y = (1.1000 + 0.0101)_2 * 2^(-20) = 1.1101_2 * 2^(-20)`.",
            "Sign=0, E=0x6B (`0110 1011`), Mantissa top nibble `1101 = D`? Wait: `0|01101011|110100...` grouped by 4 bits: `0011 0101 1110 1000 ...` = `0x35E80000`! Correct: (C)."
        ]
    },
    "CS2_2026_Q34": {
        "qid": "CS2_2026_Q34", "pattern": "IEEE 754 hex to decimal NAT", "answer": "-60.25", "options": None,
        "trick": "`0xC2710000` -> `1 10000100 11100010...` -> `E = 132 (exp +5)` -> shift binary point right 5 places!",
        "solution_steps": [
            "`C2710000` = `1100 0010 0111 0001 0000...`",
            "`S = 1` (negative), `E = 10000100_2 = 132`, exponent = `132 - 127 = 5`.",
            "Mantissa = `1.1110001_2`. Multiply by `2^5`: `111100.01_2` = `60 + 0.25 = 60.25`.",
            "With sign `1`: `-60.25`."
        ]
    }
}

os.makedirs("data/parts", exist_ok=True)
with open("data/parts/part1.json", "w", encoding="utf-8") as f:
    json.dump({"topics": TOPICS_PART1, "solved": SOLVED_PART1}, f, indent=2, ensure_ascii=False)
print("Part 1 saved:", len(TOPICS_PART1), "topics,", len(SOLVED_PART1), "solved PYQs")
