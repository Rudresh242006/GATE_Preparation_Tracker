import json, os

TOPICS_PART4 = [
    {
        "id": "coa_memory",
        "section_id": "coa",
        "section_name": "Computer Organization & Architecture",
        "title": "Cache Memory Mapping, Tag Bits, Write Policies & AMAT",
        "tier": "Tier 1",
        "allocated_hours": 5.0,
        "deadline_day": 22,
        "deadline_date": "2027-01-14",
        "recommended_q_count": 7,
        "patterns_to_cover": [
            "Direct-mapped / K-way set-associative address bit split (Tag | Set | Offset)",
            "Total tag memory bits & inferring cache/MM sizes from Tag + Index bits",
            "Direct-mapped access trace (Hit/Miss/Conflict miss with hex addresses)",
            "2-level cache AMAT & CPI speedup with cache stalls",
            "Write-back (dirty bit) vs Write-through eviction behavior"
        ],
        "prerequisites": [
            {
                "title": "Address Bit Splitting",
                "explanation": "Physical Address = `Tag | Index (Set) | Block Offset`. `Offset = log2(Block_Size)`. `Sets = Cache_Size / (K * Block_Size)`, `Index = log2(Sets)`. `Tag = PA_bits - Index - Offset`."
            }
        ],
        "concepts": [
            {
                "heading": "Cache Formulas & Write Policies",
                "points": [
                    "Direct-mapped (`K = 1`) -> `K = 2^L`-way set associative: sets shrink by `2^L`, so Index loses `L` bits and Tag GAINS `L` bits (`N = M + L`)!",
                    "Write-Back (`WBC`): only writes to MM when a dirty block is evicted (even on a READ miss, if the victim block has `dirty = 1`, it must be written back!).",
                    "Write-Through (`WTC`): cache and MM are always consistent, so NO dirty bit and a read/write miss NEVER writes a victim block back to MM."
                ],
                "formulas": [
                    "AMAT (2-level, sequential) = t1 + (1 - h1) * [t2 + (1 - h2) * t_MM]",
                    "CPI_actual = CPI_ideal + (I_miss_rate + f_mem * D_miss_rate) * Miss_Penalty",
                    "Total tag bits = (# of blocks in cache) * (Tag_bits_per_block)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Hex Address Cache Conflict Shortcut",
                "trick": "For a 4KB direct-mapped cache with 16B blocks (`Offset = 4 bits = 1 hex digit`, `Index = 8 bits = 2 hex digits`, `Tag = upper hex digits`): literally split the hex address `0x845B32` into Tag=`0x845`, Index=`B3`, Offset=`2`! Look how `P=0x845B32` and `R=0x845B36` share BOTH Tag and Index (`0x845B3`), while `S=0x846B32` has the SAME Index (`B3`) and DIFFERENT Tag (`0x846`) — thrashing `P` and `R`!",
                "trap_warning": "TRAP: Read whether L2 access time ALREADY includes L1 miss penalty (`CS1_2025_Q53`) vs is an incremental miss penalty (`CS2_2025_Q55`)!"
            }
        ]
    },
    {
        "id": "coa_pipeline",
        "section_id": "coa",
        "section_name": "Computer Organization & Architecture",
        "title": "Instruction Pipelining, Speedup & Hazards",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 23,
        "deadline_date": "2027-01-15",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "Clock period with unequal stage delays + inter-stage latch",
            "Pipelined speedup with different frequencies & hazard stall percentages",
            "Data hazard classification (RAW, WAR, WAW) & Forwarding paths",
            "Structural hazards & Amdahl's Law parallel overhead optimization"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Pipeline Timing & Hazards",
                "points": [
                    "Pipeline clock cycle `T_clk = max(stage_delays) + latch_delay`.",
                    "Time to execute `N` instructions in a `k`-stage pipeline (no stalls) = `(k + N - 1) * T_clk`.",
                    "True data hazard = RAW (Read After Write). WAR and WAW are name dependencies (relevant in out-of-order / multi-cycle pipelines).",
                    "Forwarding passes EX/MEM or MEM/WB output to EX input, avoiding ALU-ALU stalls, but CANNOT eliminate the 1-cycle load-use stall (LOAD followed immediately by dependent ALU instruction)."
                ],
                "formulas": [
                    "Speedup = (CPI_non * T_clk_non) / ((1 + Avg_Stalls_per_instr) * T_clk_pipe)",
                    "Multicore Amdahl + overhead: T(k) = T_seq + T_par/k + overhead*(k-1)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Never Drop Frequency Difference in Speedup",
                "trick": "When non-pipelined is 1.6 GHz and pipelined is 1.2 GHz, compute `Time/instr = CPI / freq` for both before dividing!",
                "trap_warning": "TRAP: In `k`-stage pipeline execution time of `N` instructions, don't forget the `(k - 1)` fill cycles: `(1000 + 5 - 1) * 260 ns`, NOT `1000 * 260 ns`!"
            }
        ]
    },
    {
        "id": "coa_isa_alu",
        "section_id": "coa",
        "section_name": "Computer Organization & Architecture",
        "title": "ISA, Instruction Encoding, Addressing Modes, ALU & Booth's",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 24,
        "deadline_date": "2027-01-16",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "Fixed & Variable-length (expanding) opcode encoding",
            "Addressing modes matching (Immediate, Indirect, Base+Index, Base+Offset)",
            "Load-store architecture assembly translation",
            "Booth's multiplication add/sub count & CPI table clock-period calculation"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "ISA Encoding & Booth's Shortcut",
                "points": [
                    "For `R` registers, each register operand needs `ceil(log2 R)` bits.",
                    "Expanding Opcodes: Suppose shortest opcode has `b` bits (`2^b` codes). Using `u` codes leaves `(2^b - u)` prefixes, which expand into `(2^b - u) * 2^d` codes of length `b + d`!",
                    "Load-Store architecture: ONLY `LOAD` and `STORE` access memory; all arithmetic (`ADD`) operates solely on registers."
                ],
                "formulas": [
                    "Booth's algorithm add/sub operations = number of bit transitions in (Q appended with Q_{-1}=0)!",
                    "Avg CPI = sum(CPI_i * count_i) / total_count; T_clk = Total_Time / (sum(CPI_i * count_i))"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Booth's Bit-Transition Shortcut",
                "trick": "Append `0` to the right of multiplier `Q` (`Q_0 Q_{-1}`). Every `10` pair does `A = A - M`, every `01` pair does `A = A + M`, `00`/`11` do nothing! So total add+sub ops = number of adjacent `0<->1` flips in `Q + '0'`!",
                "trap_warning": "TRAP: In `CS2_2025_Q61` (clock duration), compute total clock cycles `sum(CPI_i * N_i)` carefully — don't mix up `10^8` exponents!"
            }
        ]
    },
    {
        "id": "coa_io_dma",
        "section_id": "coa",
        "section_name": "Computer Organization & Architecture",
        "title": "I/O Interface (Interrupts, Vectored/Daisy-Chain & DMA)",
        "tier": "Tier 2",
        "allocated_hours": 1.5,
        "deadline_day": 24,
        "deadline_date": "2027-01-16",
        "recommended_q_count": 3,
        "patterns_to_cover": [
            "DMA cycle-stealing transfer rate calculation",
            "Programmed I/O vs Interrupt-driven I/O vs DMA burst mode",
            "Vectored vs Non-vectored vs Daisy-chain interrupts"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "I/O & DMA Mechanics",
                "points": [
                    "Interrupt-driven I/O frees the CPU from busy-waiting (much better CPU utilization than Programmed I/O).",
                    "Vectored interrupt supplies ISR address directly -> faster than non-vectored (which polls). Daisy-chaining uses hardware priority wiring (not software polling!).",
                    "Asynchronous interrupt arrival sequence: (1) Finish current instruction, (2) Save PC/PSW, (3) Load ISR start address into PC."
                ],
                "formulas": [
                    "DMA Cycle-Stealing Rate = (% cycles stolen) * (CPU clock Hz) * (Bytes per transfer) * 8 bits/s"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Watch Bits vs Bytes in DMA Rate",
                "trick": "Convert `8 bytes` -> `64 bits` immediately when question asks for `bits per second`!",
                "trap_warning": "TRAP: Daisy-chain is hardware-vectored priority chaining, NOT CPU software polling!"
            }
        ]
    },
    {
        "id": "cn_ip_routing",
        "section_id": "cn",
        "section_name": "Computer Networks",
        "title": "IPv4 Addressing, CIDR, Fragmentation, NAT & Routing",
        "tier": "Tier 1",
        "allocated_hours": 5.0,
        "deadline_day": 25,
        "deadline_date": "2027-01-17",
        "recommended_q_count": 7,
        "patterns_to_cover": [
            "Longest Prefix Match (LPM) forwarding tables",
            "CIDR supernetting block alignment & subnet usable hosts",
            "IPv4 multi-router fragmentation (MTU, 8-byte alignment!)",
            "NAT & router header modifications (TTL, Checksum, Src IP)"
        ],
        "prerequisites": [
            {
                "title": "CIDR Alignment & 8-Byte Fragment Rule",
                "explanation": "A `/N` block has `2^(32-N)` addresses and its starting IP MUST be divisible by `2^(32-N)`. For IPv4 fragmentation, every non-last fragment's PAYLOAD (excluding 20B IP header) MUST be a multiple of `8` bytes!"
            }
        ],
        "concepts": [
            {
                "heading": "IPv4 & Routing Essentials",
                "points": [
                    "Every router ALWAYS decrements `TTL` by 1 and recomputes `Header Checksum` (Source/Dest IP stay untouched unless NAT is performed!).",
                    "NAT outbound packet modifies `Source IP` (and TCP/UDP source port + Header/TCP Checksums), NOT Destination IP or Total Length.",
                    "IPv4 fragmentation can happen at source or ANY router; reassembly happens ONLY at destination.",
                    "Distance Vector uses Bellman-Ford; Link State (OSPF) uses Dijkstra. RIP runs over UDP (not directly over IP protocol field), whereas ICMP, IGMP, and OSPF sit directly inside IPv4 (protocol numbers 1, 2, 89)."
                ],
                "formulas": [
                    "Usable host IPs in /N subnet = 2^(32 - N) - 2",
                    "Max data per IP fragment = floor((MTU - 20) / 8) * 8"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Floor-to-Multiple-of-8 Every Hop!",
                "trick": "At `MTU = 542`: `542 - 20 = 522 -> floor(522/8)*8 = 520` bytes payload! Never forget `floor(.../8)*8`, AND remember when a fragment enters a smaller-MTU second link, each incoming fragment splits independently!",
                "trap_warning": "TRAP: In CIDR block assignment (`202.17.24.0/19` vs `202.17.64.0/19`), `/19` means 3rd octet step = `2^(24-19) = 32`! `24` is NOT a multiple of `32`, so `202.17.24.0/19` is an INVALID CIDR block!"
            }
        ]
    },
    {
        "id": "cn_layer_mac",
        "section_id": "cn",
        "section_name": "Computer Networks",
        "title": "Switching, Performance Metrics, CRC, Stop-and-Wait & Sliding Window",
        "tier": "Tier 1",
        "allocated_hours": 4.5,
        "deadline_day": 26,
        "deadline_date": "2027-01-18",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "Pipelined chunk transmission delay across routers",
            "Stop-and-Wait & Sliding Window utilization / minimum window W",
            "CSMA/CD Ethernet minimum frame size (`L_min >= 2 * Tp * R`)",
            "CRC polynomial remainder modulo-2 XOR division",
            "Sequence number bits from wrap-around & BDP requirements"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Transmission, Propagation & Flow Control",
                "points": [
                    "Transmission time `T_t = L / R`. Propagation time `T_p = d / v`. Ratio `a = T_p / T_t`.",
                    "Stop-and-Wait efficiency = `1 / (1 + 2a) = T_t / (T_t + 2*T_p)`.",
                    "Sliding Window for 100% link utilization: `W >= 1 + 2a` (round up to integer frames if fractional!).",
                    "CSMA/CD collision detection condition: `T_t >= 2 * T_p => L_min = 2 * T_p * R`.",
                    "In a multi-link store-and-forward path without propagation delay, bottleneck link (`min R_i`) determines transfer time of a large file."
                ],
                "formulas": [
                    "CRC with k-bit generator appends (k - 1) zeros to data and divides via XOR",
                    "L_min (CSMA/CD) = 2 * (d / v) * R",
                    "W_min (100% utilization) = ceil(1 + 2 * Tp / Tt)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Pipelined Packet-Switching Formula",
                "trick": "For `N` equal-size packets over `K` identical links (`T_t` per packet per link): Total time = `(N + K - 1) * T_t + K * T_p`! For `1000` packets over 2 links (`T_t = 0.008 s`), `(1000 + 2 - 1) * 0.008 = 8.008 s`!",
                "trap_warning": "TRAP: In `100 kbps` vs `1000 bits`, `1k = 10^3` in networking bandwidth (`1000 / 100000 = 10 ms`), whereas memory/file sizes often say `1K = 2^10` — check the Note!"
            }
        ]
    },
    {
        "id": "cn_tcp_app",
        "section_id": "cn",
        "section_name": "Computer Networks",
        "title": "TCP (Handshake, Congestion Control), DNS & HTTP",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 26,
        "deadline_date": "2027-01-18",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "TCP 3-way handshake SYN/ACK sequence numbers & flags",
            "TCP Slow Start exponential growth & Congestion Avoidance AIMD",
            "HTTP 1.1 persistent + pipelined connections & DNS ordering",
            "TCP full-duplex teardown & piggybacking"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "TCP Handshake & Congestion Control",
                "points": [
                    "3-way handshake: P1 `SYN=1, seq=N_P`; P2 `SYN=1, ACK=1, seq=N_S, ack=N_P+1`; P3 `SYN=0, ACK=1, ack=N_S+1`.",
                    "On TIMEOUT (packet loss): `ssthresh = max(cwnd / 2, 2*MSS)` and `cwnd = 1 MSS` (enters Slow Start!).",
                    "During Slow Start: `cwnd` DOUBLES every RTT (`1, 2, 4, 8, ...` MSS) until reaching `ssthresh`. Above `ssthresh`: Congestion Avoidance (`+1 MSS` per RTT).",
                    "HTTP 1.1 supports persistent connections (multiple objects & webpages on SAME server over ONE TCP connection) and pipelining (send multiple requests without waiting)."
                ],
                "formulas": [
                    "After Slow Start round k (0-indexed: cwnd = 2^k), cumulative segments sent = 2^(k+1) - 1"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Slow Start Cumulative Sum = 2^(k+1) - 1",
                "trick": "Round 0 (`t=0`) sends 1 seg (`cum=1`); Round 1 (`t=1`) sends 2 (`cum=3`); ... Round 9 (`t=9`) ends at `cum=1023`; Round 10 (`t=10 ms`) sends segs `1024..2047` -> seg `2000` starts at `t = 10 ms`!",
                "trap_warning": "TRAP: Read whether a TCP question asks for `cwnd` DURING the 3rd RTT vs AFTER the 3rd RTT, or rounds to REACH Congestion Avoidance (`1 -> 2 -> 4 -> 8 MSS = 16KB` reaches `ssthresh` after `3` RTTs of slow start)!"
            }
        ]
    },
    {
        "id": "toc_reg_fa",
        "section_id": "toc",
        "section_name": "Theory of Computation",
        "title": "Finite Automata (DFA/NFA), Regex & Regular Language Properties",
        "tier": "Tier 1",
        "allocated_hours": 5.5,
        "deadline_day": 27,
        "deadline_date": "2027-01-19",
        "recommended_q_count": 7,
        "patterns_to_cover": [
            "DFA <-> Regex equivalence & substring/modulo-n DFA construction",
            "Minimal DFA state count (Myhill-Nerode / modulo residues)",
            "NFA to minimal DFA state bounds (1 .. 2^n)",
            "Regular vs Non-Regular classification & closure traps (non-regular complement!)"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Regular Languages & Automata Bounds",
                "points": [
                    "Regular languages are closed under union, intersection, complement, concatenation, Kleene star, reversal.",
                    "Wait: Non-regular `L3` -> `L3'` is also non-regular (if `L3'` were regular, `L3 = (L3')'` would be regular!). HOWEVER `L1 U L3` CAN be regular (e.g. `L1 = Sigma*`)!",
                    "If `L1 cap L2` and `L2` are regular, `L1` does NOT have to be regular (take `L2 = empty`, `L1` = any non-regular language!).",
                    "An NFA with `n` states can have a minimal DFA with at most `2^n` states (NEVER `> 2^n`, so for `n = 6`, `65` is impossible? Wait: `2^6 = 64`, so `65` and `128` are BOTH `> 64`! Let's check `CS1_2026_Q26`!)."
                ],
                "formulas": [
                    "Minimal DFA states from n-state NFA <= 2^n",
                    "Myhill-Nerode: minimal DFA states = number of equivalence classes of R_L"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Test Shortest Strings on DFA Diagrams!",
                "trick": "Instead of doing Arden's Theorem algebra on a DFA/NFA diagram, test 4–5 short strings (`eps, 0, 1, 01, 10, bab, abab`) to eliminate wrong regexes or language descriptions in 20 seconds!",
                "trap_warning": "TRAP: In `L1 = {alpha beta alpha | alpha in {a,b}+, beta in {a,b}+}`: `alpha` can just be a single letter `a` or `b`! Wait: `w in L1` iff `w` has length `>= 3` AND its first and last symbols (wait: if `alpha = x` of length 1, `x beta x` matches ANY string starting & ending with same char? What if `w = abba` -> `alpha=a, beta=bb`! What if `w = ab`? No; `aba`: `alpha=a, beta=b`! Thus `L1` IS REGULAR!! Whereas `L2 = {a^k beta a^k}` has unbounded matching `a`'s on both ends -> NOT regular!!)."
            }
        ]
    },
    {
        "id": "toc_cfg_pda",
        "section_id": "toc",
        "section_name": "Theory of Computation",
        "title": "Context-Free Grammars, CNF, PDA & CFL Properties",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 28,
        "deadline_date": "2027-01-20",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "CNF derivation step count (`2|w| - 1`)",
            "Reading symbol-count invariants directly from CFG productions",
            "CFL vs Non-CFL (`a^m b^n c^(m+n)` vs `a^m b^m c^(m+n)`)",
            "DPDA vs NPDA acceptance power (DCFL subset CFL, Reg subset DCFL)"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "CFG, CNF & PDA Facts",
                "points": [
                    "In Chomsky Normal Form (CNF), deriving any string `w` (`|w| >= 1`) takes `|w| - 1` binary rules (`A -> BC`) + `|w|` terminal rules (`A -> a`) = `2|w| - 1` steps ALWAYS!",
                    "Stack matching (`PDA`): `{a^m b^n c^(m+n)}` IS context-free (push `a`'s, push `b`'s, pop one per `c`), whereas `{a^m b^m c^(m+n)}` requires matching 3 counts simultaneously (`a=b` and `c >= a+b`? Wait: `a^m b^m` pushes `a`, pops for `b`, then needs `m+n` `c`'s — impossible after `a`'s were popped! So NOT CFL!).",
                    "Every Regular language is accepted by a DPDA (`REG subset DCFL subset CFL`)."
                ],
                "formulas": [
                    "CNF derivation length for string w (|w|>=1) = 2|w| - 1",
                    "Token invariants from CFG: check change in (na, nb, nc) per production!"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Production Delta Invariant Trick",
                "trick": "For questions like `CS2_2024_Q52` (`S -> aS | aSbS | c`) or `CS1_2026_Q52`, track `(na - nb)` or `(nc - nb)` per rule! Rule `S -> c` gives `nc=1, nb=0`; `S -> aSbS` adds 1 `b` and 1 extra `S` (which eventually produces 1 extra `c`!), keeping `nc = nb + 1`!",
                "trap_warning": "TRAP: In `{a^i b^j c^k d^l}`: `i=k and j=l` (crossing dependencies!) is NOT CFL, whereas `i=l and j=k` (nested dependencies!) IS CFL!"
            }
        ]
    },
    {
        "id": "toc_tm_undec",
        "section_id": "toc",
        "section_name": "Theory of Computation",
        "title": "Turing Machines, Decidability & Closure Matrix",
        "tier": "Tier 2",
        "allocated_hours": 2.0,
        "deadline_day": 28,
        "deadline_date": "2027-01-20",
        "recommended_q_count": 3,
        "patterns_to_cover": [
            "Decidability table for Regular, CFG & TM problems",
            "Closure properties table (REG, DCFL, CFL, REC, RE)",
            "TM decides vs TM recognizes (halts on all inputs)"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Decidability & Closure Cheat-Sheet",
                "points": [
                    "CFG Emptiness (`L(G) = empty`) and Membership (`w in L(G)`) are DECIDABLE. CFG Equivalence (`L(G1)=L(G2)`), Intersection Emptiness (`L(G1) cap L(G2) = empty`), and `L(G) = L(R)` are UNDECIDABLE!",
                    "CFL: closed under Union, Concatenation, Star; NOT closed under Intersection or Complementation.",
                    "Recursive (Decidable) languages: closed under ALL (Union, Intersection, Complement, Concatenation, Star).",
                    "TM `M` decides `L` iff `M` halts on ALL inputs in `Sigma*` (accepting `L` and rejecting `Sigma* - L`)."
                ],
                "formulas": []
            }
        ],
        "tricks": [
            {
                "title": "Memorize Only the 4 Decidable CFG Problems",
                "trick": "For CFGs, ONLY Emptiness, Finiteness, Infiniteness, and Membership are decidable. Almost everything else (equivalence, ambiguity, `L(G)=Sigma*`, `L(G)=L(R)`, disjointness) is UNDECIDABLE!",
                "trap_warning": "TRAP: `L(G) = L(R)` (comparing a CFG to a Regular expression) is UNDECIDABLE (even though `L(R1) = L(R2)` is decidable!)."
            }
        ]
    },
    {
        "id": "cd_lex_parse",
        "section_id": "cd",
        "section_name": "Compiler Design",
        "title": "Lexical Analysis, Ambiguity, FIRST/FOLLOW, LL(1) & LR Parsers",
        "tier": "Tier 1",
        "allocated_hours": 5.0,
        "deadline_day": 30,
        "deadline_date": "2027-01-22",
        "recommended_q_count": 7,
        "patterns_to_cover": [
            "Maximal munch lexical tokenization count",
            "FIRST & FOLLOW set computation & LL(1) parsing table fill",
            "LR(0) / SLR(1) / LALR(1) / CLR(1) GOTO items & Shift-Reduce conflicts",
            "Ambiguous grammar & parser hierarchy (LL(1) < LR(0) < SLR(1) < LALR(1) < CLR(1))"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Parsing & Lexical Rules",
                "points": [
                    "Longest-match (Maximal Munch): `x1` is 1 `id`; `23mm` splits into `23` (`number`) and `mm` (`id`) because `id` cannot start with a digit!",
                    "LL(1) table: Place `A -> alpha` in `M[A, a]` for `a in FIRST(alpha)`. If `eps in FIRST(alpha)`, ALSO place `A -> alpha` in `M[A, b]` for every `b in FOLLOW(A)`!",
                    "LR(0) Shift-Reduce conflict occurs in a state containing BOTH a complete item `B -> gamma .` AND a shift item `C -> u . t v` (with terminal `t` next), putting a conflict in cell `[state, t]`.",
                    "Parser hierarchy: `LL(1)` cannot handle left recursion or ambiguity, has NO backtracking, and is strictly weaker than `SLR(1)` (Wait: actually some non-SLR(1) grammars are LL(1), e.g., `S->AaAb|BbBa, A->eps, B->eps`, wait: `SLR` vs `LL(1)` are incomparable in general, though `LL(1) subset CLR(1)`! Look at `CS1_2026_Q28`: 'LL(1) is more powerful than SLR' is FALSE!)."
                ],
                "formulas": [
                    "Number of LR(0) items in GOTO(I0, S) = kernel + closure of non-terminals after dot"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Dangling-Else Grammar Check (G1 vs G2)",
                "trick": "`G1: S -> if E then S | if E then S else S | a` is AMBIGUOUS (thus neither LL(1) nor LR), whereas `G2` (split matched `M` vs unmatched `S`) is unambiguous — wait: `G2` in `CS2_2025_Q51` has `S -> if E then S | M` where BOTH start with `if` (`FIRST` overlap!), so `G2` is ALSO NOT LL(1)!",
                "trap_warning": "TRAP: Never forget `$` is ONLY in `FOLLOW(S)`, NEVER in `FIRST(S)`! And `eps` is NEVER in any `FOLLOW` set!"
            }
        ]
    },
    {
        "id": "cd_sdt_icg",
        "section_id": "cd",
        "section_name": "Compiler Design",
        "title": "Syntax-Directed Translation (SDT), S/L-Attributed & 3-Address Code",
        "tier": "Tier 2",
        "allocated_hours": 3.0,
        "deadline_day": 31,
        "deadline_date": "2027-01-23",
        "recommended_q_count": 4,
        "patterns_to_cover": [
            "Evaluating SDD parse-tree attribute values",
            "Classifying S-attributed vs L-attributed rules",
            "Triples / Quadruples / 3-Address Code reconstruction",
            "Backpatching & Symbol Table lifetime across compiler phases"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "S-Attributed vs L-Attributed & Triples",
                "points": [
                    "S-attributed SDD: ONLY synthesized attributes (LHS attribute depends only on RHS children attributes).",
                    "L-attributed SDD: synthesized OR inherited attributes where each RHS symbol `X_j`'s inherited attribute depends ONLY on LHS's inherited attributes or attributes of symbols `X_1..X_{j-1}` to its LEFT! (Every S-attributed is L-attributed!).",
                    "Triples `(op, arg1, arg2)`: use `=[] arr idx` for array read `arr[idx]`, and `[]= arr idx val` (or `[]= target idx`) for array write `arr[idx] = val`. Wait: check `(6) []= x i` then `(7) = (6) (5)` vs `(6) []= x (5)`!"
                ],
                "formulas": []
            }
        ],
        "tricks": [
            {
                "title": "Check Right-to-Left Dependency to Kill L-Attributed",
                "trick": "In `R -> A B { B.i = R.i - 1; A.i = B.i; ... }`, `A.i` depends on `B.i` (to its RIGHT!), immediately violating L-attributed AND using inherited attributes (not S-attributed)!",
                "trap_warning": "TRAP: Symbol table is used across ALL phases (Lexical, Syntax, Semantic, ICG, Optimization, Code Gen) — NOT discarded after parsing!"
            }
        ]
    },
    {
        "id": "cd_opt_dfa",
        "section_id": "cd",
        "section_name": "Compiler Design",
        "title": "Basic Blocks, Control Flow Graphs & Data-Flow Analysis",
        "tier": "Tier 2",
        "allocated_hours": 3.0,
        "deadline_day": 31,
        "deadline_date": "2027-01-23",
        "recommended_q_count": 4,
        "patterns_to_cover": [
            "Identifying Leaders & counting Basic Blocks in 3-Address Code",
            "Available Expressions / Common Subexpression Elimination across CFG",
            "Live Variable Analysis (backward data flow: In/Out sets)",
            "Optimization-to-analysis matching (Live vars -> Register allocation)"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Leaders, Available Expressions & Liveness",
                "points": [
                    "Leader Rules: (1) First instruction is a leader; (2) Target of any conditional/unconditional `goto` is a leader; (3) Instruction immediately FOLLOWING any `goto` is a leader!",
                    "Available Expressions (Forward, MUST / Intersection): an expression `x + y` is available at entry of `B` iff it is computed on EVERY path to `B` and neither `x` nor `y` is redefined after its last evaluation.",
                    "Live Variables (Backward, MAY / Union): `Out[B] = Union_{S in succ(B)} In[S]`, `In[B] = use[B] U (Out[B] - def[B])`."
                ],
                "formulas": [
                    "# of Basic Blocks = # of Leaders"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Leader Rule #3 Never Fails",
                "trick": "Mark every `L_target` of a `goto` AND the very next line AFTER every `if/goto` + line 1. Number of marked lines = exact number of basic blocks!",
                "trap_warning": "TRAP: Available expressions use INTERSECTION at join points (must hold on ALL incoming paths!), while Live variables use UNION at branch points (may be used on ANY outgoing path!)."
            }
        ]
    }
]

SOLVED_PART4 = {
    "CS1_2024_Q53": {
        "qid": "CS1_2024_Q53", "pattern": "Write-Back vs Write-Through cache policies", "answer": ["B", "C"],
        "options": {"A": "A read miss in WBC never evicts a dirty block", "B": "A read miss in WTC never triggers a write back operation of a cache block to main memory", "C": "A write hit in WBC can modify the value of the dirty bit of a cache block", "D": "A write miss in WTC always writes the victim cache block to main memory before loading the missed block to the cache"},
        "trick": "WTC has NO dirty blocks and NEVER writes back victims to MM; WBC sets `dirty=1` on write hit and can evict a dirty block on ANY miss (even a read miss)!",
        "solution_steps": [
            "(A) False: a read miss in a full set of WBC may evict a dirty LRU block, writing it back.",
            "(B) True: WTC updates MM on every write, so blocks are never dirty and never written back on eviction.",
            "(C) True: a write hit on a clean block in WBC sets its dirty bit from 0 to 1.",
            "(D) False: WTC never writes back victim blocks on miss. Correct: (B), (C)."
        ]
    },
    "CS1_2024_Q56": {
        "qid": "CS1_2024_Q56", "pattern": "CPI speedup with I-cache & D-cache misses", "answer": "3.0", "options": None,
        "trick": "`CPI_actual = CPI_ideal + I_miss*penalty + (load/store fraction)*D_miss*penalty`!",
        "solution_steps": [
            "`CPI_ideal = 2`. I-cache stall/instr = `0.02 * 100 = 2.0`. D-cache stall/instr = `0.25 * 0.08 * 100 = 2.0`.",
            "`CPI_actual = 2 + 2 + 2 = 6`.",
            "Speedup with perfect cache = `6 / 2 = 3.00`."
        ]
    },
    "CS1_2025_Q36": {
        "qid": "CS1_2025_Q36", "pattern": "Direct-mapped total tag bits", "answer": "A",
        "options": {"A": "6 * 2^10", "B": "8 * 2^10", "C": "2^12", "D": "2^14"},
        "trick": "`Blocks = 16KB / 16B = 2^10`, `Tag = 20 - 14 = 6` bits -> `6 * 2^10` bits!",
        "solution_steps": [
            "Number of cache blocks = `16 KB / 16 B = 2^14 / 2^4 = 2^10`.",
            "Address = `20` bits: Offset = `4` bits, Index = `10` bits, Tag = `20 - 14 = 6` bits.",
            "Total tag bits = `6 * 2^10`. Correct: (A)."
        ]
    },
    "CS1_2025_Q53": {
        "qid": "CS1_2025_Q53", "pattern": "2-level cache AMAT (inclusive penalties)", "answer": "11.85", "options": None,
        "trick": "Notice diagram says `20 ns (including L1 penalty)` and `200 ns (including L1 and L2 penalty)` -> just weight the 3 mutually exclusive hit cases!",
        "solution_steps": [
            "L1 hit (`0.95`): `10 ns`.",
            "L1 miss, L2 hit (`0.05 * 0.85 = 0.0425`): `20 ns`.",
            "L1 miss, L2 miss (`0.05 * 0.15 = 0.0075`): `200 ns`.",
            "AMAT = `0.95*10 + 0.0425*20 + 0.0075*200 = 9.5 + 0.85 + 1.5 = 11.85 ns`."
        ]
    },
    "CS1_2026_Q38": {
        "qid": "CS1_2026_Q38", "pattern": "Tag bit shift direct-mapped vs K-way", "answer": "A",
        "options": {"A": "N = M + L", "B": "N = M - L", "C": "N = M + K", "D": "N = M - K"},
        "trick": "Making cache `2^L`-way reduces number of sets by `2^L`, shrinking Index by `L` bits -> Tag GROWS by `L` bits!",
        "solution_steps": [
            "Direct-mapped sets = `2^23 / 128 = 2^16` -> Index = `16` bits, `M = 32 - 16 - 7 = 9` bits.",
            "`2^L`-way sets = `2^(16 - L)` -> Index = `16 - L` bits, `N = 32 - (16 - L) - 7 = 9 + L = M + L`. Correct: (A)."
        ]
    },
    "CS2_2026_Q52": {
        "qid": "CS2_2026_Q52", "pattern": "Hex address direct-mapped cache trace", "answer": ["A", "B"],
        "options": {"A": "Every access to P results in a cache miss", "B": "Every access to R results in a cache hit", "C": "Every access to Q results in a cache miss", "D": "Except the first access to S, all subsequent accesses to S result in cache hits"},
        "trick": "Split 24-bit hex address (`16 MB`): `[Tag: 12 bits | Index: 8 bits | Offset: 4 bits]` = `[3 hex | 2 hex | 1 hex]`!",
        "solution_steps": [
            "`P=0x845B32` (Tag `845`, Idx `B3`); `Q=0x845B26` (Tag `845`, Idx `B2`); `R=0x845B36` (Tag `845`, Idx `B3`); `S=0x846B32` (Tag `846`, Idx `B3`).",
            "Look at Index `B3`: sequence is `P(845), R(845), S(846), P(845), R(845), S(846)...`!",
            "`P` always finds `S(846)` in slot `B3` -> MISS every time (`A` true)! `R` immediately follows `P(845)` (same tag `845`!) -> HIT after first round (`B` false, since 1st access to R is a hit too!). Wait: `S` finds `845` every time -> MISS every time (`D` false).",
            "Wait: what about `Q` (`Idx B2`)?! Nobody else touches `Idx B2`! So `Q` misses ONLY the 1st time and hits 9 times (`C` is FALSE!).",
            "Check `(B)`: on 1st round `P(845)` loads block `B3` (which has 16 bytes `0x845B30..3F`), so EVEN the 1st access to `R(0x845B36)` is a CACHE HIT!! Thus EVERY access to `R` (all 10!) is a cache hit! Correct: (A), (B)!"
        ]
    },
    "CS2_2026_Q56": {
        "qid": "CS2_2026_Q56", "pattern": "Inferring max cache size from block number", "answer": "128", "options": None,
        "trick": "Convert `0xA2C28` and `176 = 0b10110000` to binary and slide `176` until leading zeros hit the first `1`!",
        "solution_steps": [
            "`0xA2C28` = `1010 0010 1100 0010 1000_2` (20 bits). `176_10` = `1011 0000_2`.",
            "Looking inside `0xA2C28`: `10110000` occurs starting at bit 6 (`offset = 6` bits, i.e. 64B block).",
            "Bits `[17:6]` are `1 00010110000` — bit 17 is `1` (while bits 16, 15, 14 are `0`), so the largest contiguous index window matching `176` is `11` bits (`bits [16:6] = 00010110000 = 176`).",
            "Max cache size = `2^(11 + 6) = 2^17` bytes = `128 KB`."
        ]
    },
    "CS1_2024_Q55": {
        "qid": "CS1_2024_Q55", "pattern": "Multicore Amdahl + overhead minimization", "answer": "3", "options": None,
        "trick": "`T(k) = 10 + 90/k + 10(k-1)`: minimize `90/k + 10k` (AM-GM gives `k = sqrt(9) = 3`)!",
        "solution_steps": [
            "`T(k) = 10 + 90/k + 10*(k - 1) = 90/k + 10k`.",
            "Check integers: `T(2) = 65`, `T(3) = 60`, `T(4) = 62.5`. Minimum at `k = 3` cores."
        ]
    },
    "CS2_2024_Q58": {
        "qid": "CS2_2024_Q58", "pattern": "Pipeline speedup with data & control stalls", "answer": "3.0", "options": None,
        "trick": "Same clock frequency (2 GHz), so `Speedup = CPI_non / (1 + stalls)`!",
        "solution_steps": [
            "`CPI_non = 6`. `CPI_pipe = 1 + 0.20*2 + 0.20*3 = 1 + 0.4 + 0.6 = 2.0`.",
            "`Speedup = 6 / 2.0 = 3.0`."
        ]
    },
    "CS2_2025_Q56": {
        "qid": "CS2_2025_Q56", "pattern": "Pipeline time for N instructions with latch delay", "answer": "261.04", "options": None,
        "trick": "`T_clk = max(stages) + latch = 260 ns`, Total = `(5 + 1000 - 1) * 260 ns`!",
        "solution_steps": [
            "`T_clk = max(180, 250, 150, 170, 250) + 10 = 260 ns`.",
            "Time for 1000 instructions = `(5 + 1000 - 1) * 260 ns = 1004 * 260 ns = 261040 ns = 261.04 us`."
        ]
    },
    "CS1_2026_Q60": {
        "qid": "CS1_2026_Q60", "pattern": "Structural stall cycles from EX latency", "answer": "95", "options": None,
        "trick": "An instruction taking `t_EX` ns occupies EX for `ceil(t_EX)` clock cycles, stalling for `ceil(t_EX) - 1` extra cycles!",
        "solution_steps": [
            "LOAD (1.8->2, +1 stall)*15 = 15; IMUL (1.5->2, +1)*10 = 10; IDIV (2.5->3, +2)*5 = 10.",
            "FADD (1.7->2, +1)*10 = 10; FSUB (1.7->2, +1)*5 = 5; FMUL (2.8->3, +2)*15 = 30; FDIV (3.2->4, +3)*5 = 15.",
            "Others (<1.0): 0 stalls. Total stall cycles = `15+10+10+10+5+30+15 = 95`."
        ]
    },
    "CS2_2026_Q57": {
        "qid": "CS2_2026_Q57", "pattern": "Pipeline speedup across different clock frequencies", "answer": "2.34", "options": None,
        "trick": "Divide `T_instr = CPI / f` for non-pipelined (`5 / 1.6`) by pipelined (`1.6 / 1.2`)!",
        "solution_steps": [
            "`T_non = 5 / 1.6 = 3.125 ns/instr`.",
            "`CPI_pipe = 1 + 0.30 * 2 = 1.6`, `T_pipe = 1.6 / 1.2 = 1.3333 ns/instr`.",
            "`Speedup = 3.125 / (4/3) = 9.375 / 4 = 2.34375 -> 2.34`."
        ]
    },
    "CS2_2024_Q61": {
        "qid": "CS2_2024_Q61", "pattern": "R-type / I-type instruction field bit math", "answer": "34", "options": None,
        "trick": "75 instructions per type needs `ceil(log2 75) = 7` bits + 1 type bit = 8-bit OPCODE (`Y=8`), and 50 regs needs `ceil(log2 50) = 6` bits!",
        "solution_steps": [
            "`150 / 2 = 75` instructions of each type -> `7` bits for operation + `1` type bit => `Y = 8`.",
            "`50` registers -> `6` bits per register field.",
            "R-type: `8 + X + 3*6 = 32 => X = 6`. I-type: `8 + 2*6 + Z = 32 => Z = 12`.",
            "`X + 2Y + Z = 6 + 16 + 12 = 34`."
        ]
    },
    "CS2_2025_Q32": {
        "qid": "CS2_2025_Q32", "pattern": "Booth's algorithm add/sub operation count", "answer": "13", "options": None,
        "trick": "Count adjacent bit transitions (`01` or `10`) in `Q + '0'`!",
        "solution_steps": [
            "`Q = 1010 0100 1010 1010`, append `Q_{-1} = 0`: `10100100101010100`.",
            "Count `0<->1` transitions across the 16 pairs: `1-0 (1), 0-1 (2), 1-0 (3), 0-0, 0-1 (4), 1-0 (5), 0-0, 0-1 (6), 1-0 (7), 0-1 (8), 1-0 (9), 0-1 (10), 1-0 (11), 0-1 (12), 1-0 (13), 0-0`.",
            "Total add + sub operations = `13`."
        ]
    },
    "CS2_2026_Q44": {
        "qid": "CS2_2026_Q44", "pattern": "Expanding (variable-length) opcode count", "answer": "B",
        "options": {"A": "8", "B": "4", "C": "64", "D": "16"},
        "trick": "Calculate remaining prefix slots tier-by-tier: M-type (2-bit opcode) -> R-type (4-bit) -> C-type (6-bit)!",
        "solution_steps": [
            "16-bit instruction, 4 bits/register.",
            "M-type uses `2*4 + 6 = 14` bits -> `2`-bit opcode (`4` slots). 2 used -> `2` prefixes left.",
            "R-type uses `3*4 = 12` bits -> `4`-bit opcode (`2 * 2^2 = 8` slots). 7 used -> `1` prefix left.",
            "C-type uses `1*4 + 6 = 10` bits -> `6`-bit opcode (`1 * 2^2 = 4` slots). Correct: (B)."
        ]
    },
    "CS2_2024_Q11": {
        "qid": "CS2_2024_Q11", "pattern": "DMA cycle-stealing transfer rate", "answer": "C",
        "options": {"A": "2,56,000", "B": "3,200", "C": "25,60,000", "D": "32,000"},
        "trick": "`1%` of `4 * 10^6` cycles/sec = `40,000` cycles/sec, each moving `8 * 8 = 64` bits!",
        "solution_steps": [
            "DMA cycles/sec = `0.01 * 4 * 10^6 = 40,000`.",
            "Rate = `40,000 * 8 bytes * 8 bits/byte = 2,560,000 bps`. Correct: (C)."
        ]
    },
    "CS2_2026_Q18": {
        "qid": "CS2_2026_Q18", "pattern": "Vectored vs Daisy-chain interrupts", "answer": "C",
        "options": {"A": "Both S1 and S2 are true", "B": "Both S1 and S2 are false", "C": "S1 is true and S2 is false", "D": "S1 is false and S2 is true"},
        "trick": "Daisy-chain uses hardware grant propagation + vector (NO CPU polling of every device!).",
        "solution_steps": [
            "S1 is TRUE: non-vectored interrupts must poll/check sources to find the ISR address, taking longer than vectored interrupts.",
            "S2 is FALSE: daisy-chaining passes the interrupt-ack signal through hardware in priority order without CPU polling all devices. Correct: (C)."
        ]
    },
    "CS1_2025_Q11": {
        "qid": "CS1_2025_Q11", "pattern": "Interrupt handling step order", "answer": "A",
        "options": {"A": "(iii), (i), (ii)", "B": "(i), (iii), (ii)"},
        "trick": "CPU NEVER aborts an instruction mid-execution for an external async interrupt — it finishes the current instruction first!",
        "solution_steps": [
            "(iii) Finish the current instruction cleanly -> (i) Save current PC onto stack -> (ii) Load ISR start address into PC. Correct: (A)."
        ]
    },
    "CS1_2024_Q58": {
        "qid": "CS1_2024_Q58", "pattern": "Longest Prefix Match forwarding table", "answer": "40", "options": None,
        "trick": "Watch `/25` (`128..255`) vs `/26` (`192..255`) overlap: `.205` matches `/25` AND `/26`, so `/26` (`R4`) wins!",
        "solution_steps": [
            "`.16` -> `R1 (/24)`; `.72` -> `R3 (/26: .64..127)`; `.132` -> `R2 (/25: .128..255)`; `.191` -> `R2 (/25)`; `.205` -> `R4 (/26: .192..255)`.",
            "2 hosts (`10.1.1.132` and `10.1.1.191`) route via `R2`, 20 packets each = `40` packets."
        ]
    },
    "CS1_2024_Q65": {
        "qid": "CS1_2024_Q65", "pattern": "Two-hop IPv4 fragmentation", "answer": "6", "options": None,
        "trick": "Remember `floor((MTU - 20) / 8) * 8` on EVERY link!",
        "solution_steps": [
            "Datagram payload = `1420 - 20 = 1400` bytes.",
            "Link 1 (`MTU = 542`): max payload = `floor(522/8)*8 = 520` -> 3 fragments of payloads `[520, 520, 360]`.",
            "Link 2 (`MTU = 360`): max payload = `floor(340/8)*8 = 336` -> `520` splits into `(336, 184)`, `520` into `(336, 184)`, `360` into `(336, 24)`.",
            "Total fragments arriving at receiver = `2 + 2 + 2 = 6`."
        ]
    },
    "CS2_2024_Q38": {
        "qid": "CS2_2024_Q38", "pattern": "CIDR range to prefix", "answer": "A",
        "options": {"A": "10.12.2.0/23", "B": "10.12.2.0/24", "C": "10.12.0.0/22", "D": "10.12.2.0/22"},
        "trick": "`10.12.2.0` to `10.12.3.255` spans 2 `/24` blocks (`512 = 2^9` IPs -> `/23`)!",
        "solution_steps": [
            "3rd octet `2 = 00000010`, `3 = 00000011` -> top 7 bits of 3rd octet match -> `8 + 8 + 7 = 23` network bits -> `10.12.2.0/23`. Correct: (A)."
        ]
    },
    "CS1_2026_Q56": {
        "qid": "CS1_2026_Q56", "pattern": "CIDR supernetting block alignment", "answer": ["A", "B", "C"],
        "options": {"A": "202.16.0.0/19", "B": "202.17.64.0/19", "C": "202.16.32.0/19", "D": "202.17.24.0/19"},
        "trick": "6000 IPs need `2^13 = 8192` -> `/19` (`3rd octet step = 32`). Every `/19` inside `202.16.0.0/15` (`202.16.0.0..202.17.255.255`) whose 3rd octet is a multiple of 32 is valid!",
        "solution_steps": [
            "ISP owns `202.16.0.0/15` = `202.16.0.0` to `202.17.255.255`.",
            "Block of `>= 6000` IPs needs `13` host bits (`8192` IPs) -> `/19` mask (`255.255.224.0`, 3rd octet block size = `32`).",
            "(A) `202.16.0.0/19` (0 % 32 == 0, inside /15 -> VALID), (B) `202.17.64.0/19` (64 % 32 == 0, inside /15 -> VALID), (C) `202.16.32.0/19` (32 % 32 == 0, inside /15 -> VALID).",
            "(D) `202.17.24.0/19`: `24` is NOT divisible by `32` -> INVALID CIDR boundary! Correct: (A), (B), (C)."
        ]
    },
    "CS2_2026_Q33": {
        "qid": "CS2_2026_Q33", "pattern": "Usable IP addresses from subnet mask", "answer": "4094", "options": None,
        "trick": "`255.255.240.0` = `/20` (`240 = 11110000_2`), leaving `12` host bits (`2^12 - 2`)!",
        "solution_steps": [
            "Subnet mask `/20` has `32 - 20 = 12` host bits.",
            "Assignable interface IPs (excluding network & broadcast) = `2^12 - 2 = 4096 - 2 = 4094`."
        ]
    },
    "CS1_2024_Q36": {
        "qid": "CS1_2024_Q36", "pattern": "Pipelined chunk transmission over 2 links", "answer": "B",
        "options": {"A": "8.000", "B": "8.008", "C": "15.992", "D": "16.000"},
        "trick": "`(N + K - 1) * T_t`: `1000` chunks over `2` links = `1001 * 0.008 s = 8.008 s`!",
        "solution_steps": [
            "Number of chunks `N = 10^6 / 10^3 = 1000`. Chunk size = `8000` bits.",
            "`T_t` per chunk per link = `8000 / 10^6 = 0.008 s`.",
            "Total time = `1000 * 0.008 (P->Q) + 1 * 0.008 (last chunk Q->R) = 8.008 s`. Correct: (B)."
        ]
    },
    "CS2_2025_Q36": {
        "qid": "CS2_2025_Q36", "pattern": "Stop-and-Wait channel utilization", "answer": "A",
        "options": {"A": "88.23", "B": "93.75", "C": "85.44", "D": "66.67"},
        "trick": "`U = T_t / (T_t + 2 * T_p)`!",
        "solution_steps": [
            "`T_t = 3000 / 2000 = 1.5 s`. `T_p = 100 ms = 0.1 s`.",
            "`U = 1.5 / (1.5 + 2*0.1) = 1.5 / 1.7 = 88.235% -> 88.23%`. Correct: (A)."
        ]
    },
    "CS1_2026_Q45": {
        "qid": "CS1_2026_Q45", "pattern": "Sliding window minimum W for 100% utilization", "answer": "B",
        "options": {"A": "10", "B": "21", "C": "20", "D": "11"},
        "trick": "`W_min = ceil(1 + 2 * T_p / T_t)`!",
        "solution_steps": [
            "`T_t = 1000 / 100000 = 10 ms`. `T_p = 100 ms` -> `a = T_p / T_t = 10`.",
            "`W_min = 1 + 2(10) = 21` frames. Correct: (B)."
        ]
    },
    "CS2_2026_Q43": {
        "qid": "CS2_2026_Q43", "pattern": "CRC remainder calculation", "answer": "D",
        "options": {"A": "011", "B": "101", "C": "000", "D": "100"},
        "trick": "Append 3 zeros (`len(1001)-1`) to `110001011` -> XOR divide by `1001`!",
        "solution_steps": [
            "Dividend = `110001011000`, Generator = `1001`.",
            "Step-by-step XOR division yields 3-bit remainder `100`. Correct: (D)."
        ]
    },
    "CS2_2026_Q65": {
        "qid": "CS2_2026_Q65", "pattern": "Sequence number bits for wrap-around + link util", "answer": "30", "options": None,
        "trick": "Check bytes transmitted in `60s` (`7.5 * 10^8` bytes -> `ceil(log2) = 30` bits) vs `BDP` (`3.75 * 10^5` bytes -> 19 bits); `30` dominates!",
        "solution_steps": [
            "Bytes sent in 60s = `(10^8 bps / 8) * 60 s = 7.5 * 10^8` bytes.",
            "Need `2^N >= 7.5 * 10^8` (`2^29 = 5.368*10^8`, `2^30 = 1.073*10^9`) => `N >= 30`.",
            "2*BDP for full utilization is `2 * 0.015s * 12.5 MB/s = 375,000` bytes (< 2^19), so `N = 30`."
        ]
    },
    "CS1_2024_Q29": {
        "qid": "CS1_2024_Q29", "pattern": "TCP 3-way handshake SYN & ACK numbers", "answer": ["A", "D"],
        "options": {"A": "NP is chosen randomly by P", "B": "NP is always 0", "C": "NQ = NP", "D": "NQ = NP + 1"},
        "trick": "Initial sequence numbers are randomized for security, and SYN consumes 1 sequence number (`ack = NP + 1`)!",
        "solution_steps": [
            "TCP chooses initial sequence number `NP` pseudo-randomly (A true, B false).",
            "SYN flag consumes 1 sequence number, so server Q acknowledges with `NQ = NP + 1` (D true, C false). Correct: (A), (D)."
        ]
    },
    "CS1_2026_Q44": {
        "qid": "CS1_2026_Q44", "pattern": "TCP slow start segment transmission time", "answer": "B",
        "options": {"A": "9 <= t < 10", "B": "10 <= t < 11", "C": "11 <= t < 12", "D": "12 <= t < 13"},
        "trick": "Cumulative segments by end of round `k` (at `t = k ms`) = `2^(k+1) - 1`!",
        "solution_steps": [
            "Round 0 (`t=0 ms`): sends seg 1 (cum=1). ... Round 9 (`t=9 ms`): sends 512 segs (cum=1023).",
            "Round 10 (`t=10 ms`): sends segs `1024..2047` -> segment 2000 starts in `10 <= t < 11` ms. Correct: (B)."
        ]
    },
    "CS2_2026_Q58": {
        "qid": "CS2_2026_Q58", "pattern": "TCP rounds to reach congestion avoidance", "answer": "3", "options": None,
        "trick": "Start `cwnd = 2 KB` (1 MSS), doubles per round: `2 KB -> 4 KB -> 8 KB -> 16 KB (= ssthresh)`!",
        "solution_steps": [
            "Round 1 sends `2 KB` (1 MSS); ACKs raise `cwnd` to `4 KB`.",
            "Round 2 sends `4 KB` (2 MSS); ACKs raise `cwnd` to `8 KB`.",
            "Round 3 sends `8 KB` (4 MSS); ACKs raise `cwnd` to `16 KB = ssthresh`, reaching Congestion Avoidance after `3` rounds of transmission."
        ]
    },
    "CS1_2024_Q61": {
        "qid": "CS1_2024_Q61", "pattern": "Counting strings in neither regex (len <= 5)", "answer": "44", "options": None,
        "trick": "Total strings len `<= 5` = `63`. Count `r = 0*+1*` (`11`) and `s = 01*+10*` (`20`, overlap `0, 1` of size 2? Wait: `0, 1, 00, 11`? Check!), subtract!",
        "solution_steps": [
            "Total strings of length `0..5` = `1 + 2 + 4 + 8 + 16 + 32 = 63`.",
            "Strings in `r U s`: len 0 (`eps`, 1); len 1 (`0, 1`, 2); for each len `L = 2..5`: `r` gives 2 (`0^L, 1^L`) and `s` gives 2 (`01^{L-1}, 10^{L-1}`), all disjoint -> `4` per length `2..5` (`16`).",
            "Total in `r U s` = `1 + 2 + 16 = 19`. Neither = `63 - 19 = 44`."
        ]
    },
    "CS2_2024_Q22": {
        "qid": "CS2_2024_Q22", "pattern": "DFA to Regular Expression", "answer": "A",
        "options": {"A": "0*1(0 + 10*1)*", "B": "0*(10*11)*0*", "C": "0*1(010*1)*0*", "D": "0(1 + 0*10*1)*0*"},
        "trick": "The 2-state DFA toggles on `1` and loops on `0` -> accepts strings with an ODD number of `1`s!",
        "solution_steps": [
            "Start state (even 1s) loops on `0` and goes to final state on `1`. Final state (odd 1s) loops on `0` and returns on `1`.",
            "Only `(A) 0*1(0 + 10*1)*` generates all strings with an odd number of `1`s. Correct: (A)."
        ]
    },
    "CS2_2025_Q60": {
        "qid": "CS2_2025_Q60", "pattern": "Minimal DFA states for product mod 7", "answer": "6", "options": None,
        "trick": "Non-zero residues mod 7 (`{1,2,3,4,5,6}`) are all reachable from 1 using `{1,2,3,4}` and are pairwise distinguishable!",
        "solution_steps": [
            "Track `prod(x) mod 7`: start at `1`, accepting state is `2`.",
            "Since `gcd(d, 7) = 1`, `0` is never reached; all 6 residues `{1,2,3,4,5,6}` are reachable (e.g., `3->3`, `3*3=2`, `4->4`, `2*3=6`, `3*4=5`) and pairwise distinguishable.",
            "Minimum DFA states = `6`."
        ]
    },
    "CS1_2026_Q26": {
        "qid": "CS1_2026_Q26", "pattern": "NFA to minimal DFA state count bounds", "answer": ["B", "D"],
        "options": {"A": "32", "B": "65", "C": "1", "D": "128"},
        "trick": "An `n = 6` state NFA has an equivalent DFA with AT MOST `2^6 = 64` states — NEVER `65` or `128`!",
        "solution_steps": [
            "Subset construction from a 6-state NFA yields at most `2^6 = 64` states.",
            "Both `65` (B) and `128` (D) exceed 64, so neither can be the minimal DFA state count. Correct: (B), (D)."
        ]
    },
    "CS1_2024_Q59": {
        "qid": "CS1_2024_Q59", "pattern": "CNF derivation step count", "answer": "179", "options": None,
        "trick": "Any CNF derivation of string `w` (`|w| >= 1`) takes EXACTLY `2|w| - 1` steps!",
        "solution_steps": [
            "Length `|w| = |a^30 b^30 c^30| = 90`.",
            "Steps = `2 * 90 - 1 = 179`."
        ]
    },
    "CS1_2025_Q45": {
        "qid": "CS1_2025_Q45", "pattern": "CFL vs Non-CFL stack matching", "answer": "C",
        "options": {"A": "Both L1 and L2 are CFL", "B": "L1 is CFL, L2 not CFL", "C": "L1 is not CFL, L2 is CFL", "D": "Neither L1 nor L2 is CFL"},
        "trick": "`a^m b^n c^(m+n)` pushes `a` & `b` and pops for `c` (CFL!), whereas `a^m b^m c^(m+n)` requires 3-way coordination (NOT CFL by Pumping Lemma)!",
        "solution_steps": [
            "`L2 = {a^m b^n c^(m+n)}`: PDA pushes `a`s and `b`s, then pops one symbol per `c` -> CFL.",
            "`L1 = {a^m b^m c^(m+n)}`: fails CFL Pumping Lemma when pumping `a^p b^p` (`vxy` in `a,b` increases `a,b` while `c` stays `p+1` or drops `c < a+b`? Wait: take `a^p b^p c^(2p)`: pumping inside `a,b` violates `a=b` or keeps `a=b > 2p` while `c` stays `2p`!). Correct: (C)."
        ]
    },
    "CS2_2026_Q48": {
        "qid": "CS2_2026_Q48", "pattern": "4-symbol constraint CFL identification", "answer": ["A", "C", "D"],
        "options": {"A": "i + k = j + l", "B": "i = k and j = l", "C": "i = l and j = k", "D": "i + j = k + l"},
        "trick": "A single stack handles nested `(i=l, j=k)` OR linear balance equations like `i+j = k+l` (push on `a,b`, pop on `c,d`) AND `i+k = j+l` (push/pop balance of +1 on `a,c` and -1 on `b,d`!) — ONLY crossing equality `i=k and j=l` fails!",
        "solution_steps": [
            "(A) `i+k = j+l` -> stack tracks `(count(a)+count(c)) - (count(b)+count(d))` -> CFL!",
            "(B) `i=k and j=l` -> crossing dependencies (`a^i b^j c^i d^j`) -> NOT CFL!",
            "(C) `i=l and j=k` -> nested (`a^i b^j c^j d^i`) -> CFL!",
            "(D) `i+j = k+l` -> push `a,b`, pop `c,d` -> CFL! Correct: (A), (C), (D)."
        ]
    },
    "CS2_2025_Q25": {
        "qid": "CS2_2025_Q25", "pattern": "Decidable CFG problem check", "answer": "D",
        "options": {"A": "Is L(G1) = L(G2)?", "B": "Is L(G1) cap L(G2) = empty?", "C": "Is L(G1) = L(R)?", "D": "Is L(G1) = empty?"},
        "trick": "Emptiness `L(G) = empty` is the classic decidable CFG property (check if start symbol `S` is generating)! Equivalence & disjointness are undecidable.",
        "solution_steps": [
            "(A), (B), (C) are all undecidable for general CFGs. Only emptiness `L(G1) = empty` is decidable. Correct: (D)."
        ]
    },
    "CS2_2026_Q13": {
        "qid": "CS2_2026_Q13", "pattern": "TM deciding a language definition", "answer": "D",
        "options": {"A": "TM M halts on all input strings", "B": "TM M accepts all input strings in L", "C": "TM M rejects all input strings in complement(L)", "D": "TM M accepts all input strings in L and rejects all input strings in complement(L)"},
        "trick": "To DECIDE `L`, `M` must BOTH accept every `w in L` AND explicitly halt-and-reject every `w not in L`!",
        "solution_steps": [
            "(A) alone doesn't specify accepting `L` vs another language; (B) alone allows looping outside `L`; (D) gives exact decidability. Correct: (D)."
        ]
    },
    "CS2_2025_Q30": {
        "qid": "CS2_2025_Q30", "pattern": "Closure properties matching (CFL/REC/REG)", "answer": "B",
        "options": {"A": "(i)-(a), (ii)-(b), (iii)-(c)", "B": "(i)-(b), (ii)-(a), (iii)-(c)", "C": "(i)-(b), (ii)-(c), (iii)-(a)", "D": "(i)-(a), (ii)-(c), (iii)-(b)"},
        "trick": "ONLY Context-Free Languages `(i)` are NOT closed under complementation `(b)` — Recursive and Regular ARE closed under union, intersection, and complement!",
        "solution_steps": [
            "(i) CFLs are NOT closed under complementation -> `(i)-(b)`.",
            "(ii) Recursive languages are closed under union -> `(ii)-(a)`.",
            "(iii) Regular languages are closed under intersection -> `(iii)-(c)`. Correct: (B)."
        ]
    },
    "CS1_2024_Q37": {
        "qid": "CS1_2024_Q37", "pattern": "SDD attribute evaluation", "answer": "A",
        "options": {"A": "45", "B": "50", "C": "55", "D": "65"},
        "trick": "Parse `MMLK` into `D='MM', H='L', T=eps, U='K'` and sum each sub-tree!",
        "solution_steps": [
            "`D -> MM`: `5 + 5 + (-5) = 5`.",
            "`H -> L`: `50 + (-10) = 40`.",
            "`T -> eps`: `-5`. `U -> K`: `5`.",
            "`S.val = 5 + 40 - 5 + 5 = 45`. Correct: (A)."
        ]
    },
    "CS2_2025_Q21": {
        "qid": "CS2_2025_Q21", "pattern": "Backpatching in one-pass code generation", "answer": "C",
        "options": {"A": "Only (I) is correct", "B": "Only (II) is correct", "C": "Both (I) and (II) are correct", "D": "Neither (I) nor (II) is correct"},
        "trick": "Backpatching exists specifically to generate one-pass 3AC for BOTH Boolean expressions (`truelist`/`falselist`) AND control flow (`nextlist`)!",
        "solution_steps": [
            "Using `makelist`, `merge`, and `backpatch`, compilers fill target jump addresses in a single pass for both short-circuit Boolean logic (I) and `if/while` control flow (II). Correct: (C)."
        ]
    },
    "CS2_2025_Q22": {
        "qid": "CS2_2025_Q22", "pattern": "S-attributed vs L-attributed classification", "answer": "C",
        "options": {"A": "Rule 1: S & L; Rule 2: S & not L; Rule 3: neither", "B": "Rule 1: neither; Rule 2: S & L; Rule 3: S & L", "C": "Rule 1: neither; Rule 2: not S & L; Rule 3: S & L", "D": "Rule 1: S & not L; Rule 2: not S & L; Rule 3: S & L"},
        "trick": "Check Rule 1 `A.i = B.i` (right-to-left -> neither S nor L!), Rule 2 `D.i = C.i + 2` (left-to-right inherited -> L-attributed, not S!), Rule 3 `Q.i = E.i + F.i` (only synthesized -> both S & L)!",
        "solution_steps": [
            "Rule 1 uses inherited attributes (`B.i = R.i - 1`) and violates L-attributed via `A.i = B.i` (depends on right sibling `B`) -> neither S nor L.",
            "Rule 2 defines `D.i = C.i + 2` (inherited from left sibling `C`) -> L-attributed, NOT S-attributed.",
            "Rule 3 defines only `Q.i` from children `E.i, F.i` -> S-attributed, hence also L-attributed. Correct: (C)."
        ]
    },
    "CS2_2024_Q65": {
        "qid": "CS2_2024_Q65", "pattern": "SLR GOTO(I0, S) item count", "answer": "9", "options": None,
        "trick": "Kernel of `GOTO(I0, S)` is `{S'->S., S->S.S}` — since `.S` triggers closure of ALL `S, A, B` rules, add all 7 closure items!",
        "solution_steps": [
            "`I0 = closure({S'->.S})`: contains `S'->.S` and all 5 `S` rules + `A->.d#` + `B->.@`.",
            "`GOTO(I0, S)` kernel: `S'->S.` (1) and `S->S.S` (2).",
            "Closure of `S->S.S` adds 5 `S` items (`S->.SS, .Aa, .bAc, .Bc, .bBa`), `A->.d#`, `B->.@` (7 items).",
            "Total items in `GOTO(I0, S)` = `2 + 7 = 9`."
        ]
    },
    "CS2_2026_Q35": {
        "qid": "CS2_2026_Q35", "pattern": "Maximal-munch lexical token count", "answer": "13", "options": None,
        "trick": "Tokens starting with digits CANNOT be `id`, so `23mm` splits into `23` (`number`) + `mm` (`id`), while `zz5` is ONE `id`!",
        "solution_steps": [
            "`x1` (1: id), `23mm` -> `23` (2: num) + `mm` (3: id), `78` (4: num), `y` (5: id),",
            "`7z` -> `7` (6: num) + `z` (7: id), `zz5` (8: id), `14A` -> `14` (9: num) + `A` (10: id),",
            "`8H` -> `8` (11: num) + `H` (12: id), `AaYcD` (13: id). Total tokens = `13`."
        ]
    },
    "CS2_2026_Q41": {
        "qid": "CS2_2026_Q41", "pattern": "LR(0) ACTION shift-reduce conflicts", "answer": "D",
        "options": {"A": "2", "B": "3", "C": "4", "D": "5"},
        "trick": "In `S -> ACB` with nullable `A->aA|eps`, `C->cC|eps`, `B->bB|b`, EVERY state with `A->.eps`, `C->.eps`, or `B->b.` has a shift on `a`, `c`, or `b`!",
        "solution_steps": [
            "States with SR conflicts in LR(0) automaton:",
            "1) `I0` has `A->.eps` (reduce) & `A->.aA` (shift `a`) -> 1 conflict.",
            "2) `goto(I0, a)` has `A->.eps` & `A->.aA` (shift `a`) -> 1 conflict.",
            "3) `goto(I0, A)` has `C->.eps` & `C->.cC` (shift `c`) -> 1 conflict.",
            "4) `goto(goto(I0, A), c)` has `C->.eps` & `C->.cC` (shift `c`) -> 1 conflict.",
            "5) `goto(..., b)` has `B->b.` & `B->b.B` (shift `b`) -> 1 conflict. Total = `5`. Correct: (D)."
        ]
    },
    "CS1_2025_Q52": {
        "qid": "CS1_2025_Q52", "pattern": "Counting basic blocks via Leaders", "answer": "6", "options": None,
        "trick": "Mark leaders: line 1001, every jump target (`1003, 1002, 1013`), and every line right after a jump (`1010, 1012`)!",
        "solution_steps": [
            "Leaders: `1001` (first stmt), `1002` (target of 1011), `1003` (target of 1009), `1010` (after goto 1009), `1012` (after goto 1011), `1013` (target of 1017).",
            "Total basic blocks = `6`."
        ]
    },
    "CS1_2026_Q42": {
        "qid": "CS1_2026_Q42", "pattern": "Available expressions / common subexpressions", "answer": "D",
        "options": {"A": "B4: {b+i}, B5: {c+m}", "B": "B4: {g*k}, B5: {c+m}", "C": "B4: {g*k, b+i}, B5: {}", "D": "B4: {g*k}, B5: {}"},
        "trick": "Join point `B4` takes INTERSECTION of `B2` and `B3`! `B3` redefines `b` (killing `b+i`), and `B2` never computes `c+m`!",
        "solution_steps": [
            "Entering B4: `Avail(B2) cap Avail(B3) = {b+i, g*k, d-f, c*4} cap {g*k, c+m} = {g*k}`.",
            "In B4: `g*k` is redundant; `b+i` is NOT (killed in B3). In B5: `c+m` is NOT available along `B1->B2->B4->B5` -> `{}`. Correct: (D)."
        ]
    },
    "CS2_2026_Q45": {
        "qid": "CS2_2026_Q45", "pattern": "Live variable analysis at block exits", "answer": "A",
        "options": {"A": "B1:{a,b,c,e,f}, B2:{d,e}, B3:{b,c,e,f}, B4:empty", "B": "B1:empty, B2:{d,e}, B3:{a,c,f}, B4:empty", "C": "B1:{a,b,c,e,f}, B2:{d,e}, B3:{c,e,f}, B4:empty", "D": "B1:empty, B2:{d,e,f}, B3:{a,b,c,e,f}, B4:empty"},
        "trick": "`B3` loops back to `B1`, so `Out[B3] = In[B1]` MUST contain `{b, c, e, f}` (all variables live entering `B1`)!",
        "solution_steps": [
            "`Out[B4] = empty`, `In[B4] = {d, e}` -> `Out[B2] = {d, e}`, `In[B2] = {a, e}`.",
            "`In[B1]` needs `b, c` (used in `B1`), plus `e, f` (needed in `B2`/`B3` without redefinition in `B1`), while `a` is killed by `a = b + c` in `B1` -> `In[B1] = {b, c, e, f} = Out[B3]`.",
            "`In[B3] = {a, f} U ({b, c, e, f} - {e}) = {a, b, c, f}` -> `Out[B1] = In[B2] U In[B3] = {a, b, c, e, f}`. Correct: (A)."
        ]
    }
}

with open("data/parts/part4.json", "w", encoding="utf-8") as f:
    json.dump({"topics": TOPICS_PART4, "solved": SOLVED_PART4}, f, indent=2, ensure_ascii=False)
print("Part 4 saved:", len(TOPICS_PART4), "topics,", len(SOLVED_PART4), "solved PYQs")
