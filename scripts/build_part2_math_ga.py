import json, os

TOPICS_PART2 = [
    {
        "id": "math_prob",
        "section_id": "math",
        "section_name": "Engineering Mathematics",
        "title": "Probability & Statistics",
        "tier": "Tier 1",
        "allocated_hours": 5.5,
        "deadline_day": 13,
        "deadline_date": "2027-01-05",
        "recommended_q_count": 8,
        "patterns_to_cover": [
            "Conditional probability & Bayes' theorem (coin/urn/disease)",
            "Expectation E[X], PDF normalization, Uniform/Normal/Exponential/Binomial",
            "Independence of events (P(A cap B) = P(A)P(B)) & symmetry arguments",
            "Continuous interval expectation & uniform splitting"
        ],
        "prerequisites": [
            {
                "title": "Set Probability Identities",
                "explanation": "`P(A U B) = P(A) + P(B) - P(A cap B)`, `P(A cap B^c) = P(A) - P(A cap B)`, and `P(A^c cap B^c) = 1 - P(A U B)`. Independence means `P(A cap B) = P(A)P(B)` (different from mutually exclusive!)."
            }
        ],
        "concepts": [
            {
                "heading": "Distributions & Bayes",
                "points": [
                    "Bayes' Theorem: `P(H_i | E) = P(E | H_i) P(H_i) / sum_j P(E | H_j) P(H_j)`.",
                    "PDF normalization: `integral_{-inf}^{+inf} f(x) dx = 1`, `E[X] = integral x f(x) dx`.",
                    "Normal PDF: `f(x) = (1 / (sigma * sqrt(2*pi))) * exp(-(x - mu)^2 / (2*sigma^2))`. Notice `exp(-x^2 / 18)` has `2*sigma^2 = 18 => sigma = 3`, matching `1/(3*sqrt(2*pi))`!",
                    "Binomial `B(n, p)`: `P(X = k) = C(n, k) p^k (1-p)^(n-k)`, `E[X] = np`, `Var(X) = np(1-p)`."
                ],
                "formulas": [
                    "E[aX + bY] = aE[X] + bE[Y] ALWAYS (even if X, Y are dependent!)",
                    "E[XY] = E[X]E[Y] ONLY when X, Y are uncorrelated/independent"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Disjoint-Index Independence Trick",
                "trick": "In `CS2_2026_Q63`, `E2` depends ONLY on tosses `{1,2,3,5}` and `E1` on `{2,4,6}` — only toss #2 overlaps! Check symmetry: in `E2`, toss #2 is symmetric with `{1,3,5}`, so `P(toss 2 is H | E2) = 2/4 = 1/2`!",
                "trap_warning": "TRAP: Never assume `E[XY] = E[X]E[Y]` when variables are dependent (see `CS2_2024_Q44`: `X=Y in [0,1]` gives `E[X^2] > E[X]^2`, whereas `Y=1-X` gives `E[XY] < E[X]E[Y]`)."
            }
        ]
    },
    {
        "id": "math_linalg",
        "section_id": "math",
        "section_name": "Engineering Mathematics",
        "title": "Linear Algebra (Matrices, Systems, Eigenvalues, LU)",
        "tier": "Tier 1",
        "allocated_hours": 5.0,
        "deadline_day": 7,
        "deadline_date": "2026-12-30",
        "recommended_q_count": 7,
        "patterns_to_cover": [
            "Eigenvalues/eigenvectors & matrix powers A^k",
            "Rank-Nullity Theorem & homogeneous system Ax = 0",
            "Consistency of Ax = b (unique, infinite, no solution)",
            "Determinant scaling det(cA) = c^n det(A) & row-swap properties",
            "LU decomposition properties"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Core Matrix & Eigenvalue Theorems",
                "points": [
                    "Sum of eigenvalues = `trace(A)`; Product of eigenvalues = `det(A)`.",
                    "If `lambda` is an eigenvalue of `A`, then `lambda^k` is an eigenvalue of `A^k`.",
                    "Rank-Nullity: `rank(A) + nullity(A) = m` (number of columns of `n x m` matrix `A`). Since `rank(A) <= min(n, m)`, for `m > n`, `nullity(A) >= m - n`!",
                    "For `n x n` matrix: `det(cA) = c^n det(A)`. Swapping two rows negates `det(A)` and preserves invertibility (but can break symmetry!)."
                ],
                "formulas": [
                    "det(cA) = c^n * det(A) for n x n matrix",
                    "Consistent Ax=b: rank(A) == rank([A|b]); Unique iff rank == n; Infinite iff rank < n"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Compute A^2 First for Matrix Powers!",
                "trick": "Whenever GATE asks for `A^8` or `A^13` of a `2x2` matrix, compute `A^2` immediately — it almost always simplifies to `c * I`! E.g. `[[1,1],[1,-1]]^2 = 2I`, `[[1,2],[2,-1]]^2 = 5I`!",
                "trap_warning": "TRAP: For `det(2A)` on a `4x4` matrix, multiply `det(A)` by `2^4 = 16`, NOT by `2`!"
            }
        ]
    },
    {
        "id": "math_calc",
        "section_id": "math",
        "section_name": "Engineering Mathematics",
        "title": "Calculus (Limits, Continuity, Differentiability, Integrals)",
        "tier": "Tier 1",
        "allocated_hours": 3.5,
        "deadline_day": 14,
        "deadline_date": "2027-01-06",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Piecewise continuity & differentiability at boundary points",
            "Definite integral symmetry f(a+b-x) & odd/even functions",
            "Counting discontinuities of piecewise / digit-based functions",
            "Maxima/minima & differentiability of |x| expressions"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Calculus Shortcuts",
                "points": [
                    "Differentiability at `x = c` requires BOTH Continuity (`LHL = RHL = f(c)`) AND equal finite derivatives (`LHD = RHD`).",
                    "King's Property of Definite Integrals: `int_a^b f(x) dx = int_a^b f(a + b - x) dx`.",
                    "On symmetric interval `[-a, a]`: integral of any odd function (`-ax`) is `0`, and integral of even function (`3x^2 + 1`) is `2 * int_0^a`."
                ],
                "formulas": [
                    "Integration by parts: int t ln(t) dt = (t^2 / 2) ln(t) - t^2 / 4",
                    "int_{-1}^{1} (3x^2 - ax + 1) dx = 2*(1 + 1) - 0 = 4 (independent of a!)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "King's Property Instant Cancel",
                "trick": "When given `f(x) = 1 - f(2 - x)` for `int_0^2 f(x) dx`, apply `I = int_0^2 f(2-x) dx` and add: `2I = int_0^2 1 dx = 2 => I = 1` in 5 seconds!",
                "trap_warning": "TRAP: In `lim_{x->0+} c1 e^x - c2 ln(1/x)`, `ln(1/x) -> +inf`, so `c2` MUST be `0` for a finite limit!"
            }
        ]
    },
    {
        "id": "math_graphs",
        "section_id": "math",
        "section_name": "Engineering Mathematics",
        "title": "Graph Theory (Coloring, Matching, Spanning Trees, Vertex Cover)",
        "tier": "Tier 1",
        "allocated_hours": 4.0,
        "deadline_day": 32,
        "deadline_date": "2027-01-24",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Chromatic number & 2-colorability (bipartite <=> no odd cycles)",
            "Chromatic bounds: independent set >= n/k, edges >= k(k-1)/2",
            "Cayley's formula (n^(n-2)) & spanning tree intersection / Jaccard",
            "Counting matchings in paths/trees & vertex cover bounds"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Graph Coloring, Trees & Matchings",
                "points": [
                    "A graph is 2-colorable (bipartite) IFF it has NO odd-length cycles; tested via BFS/DFS in `Theta(|V| + |E|)`.",
                    "If chromatic number `chi(G) = k`: at least 1 edge must exist between every pair of the `k` color classes (else you could merge two colors!), so `|E| >= k(k-1)/2`; by Pigeonhole Principle, the largest color class (an independent set) has size `>= ceil(n/k)`.",
                    "Every spanning tree of `K_n` has `n - 1` edges. For `n >= 4`, `K_n` has two edge-disjoint spanning trees (so min intersection = 0!)."
                ],
                "formulas": [
                    "Cayley's formula: labeled spanning trees of K_n = n^(n-2)",
                    "Matchings in path P_n (n vertices): M(n) = M(n-1) + M(n-2) with M(0)=1, M(1)=1 (Fibonacci!)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Degree >= k + 1 Forces Vertex into Min Vertex Cover",
                "trick": "If `deg(v) >= k + 1` and `v` is NOT in a vertex cover `S`, then ALL `>= k + 1` neighbors of `v` MUST be in `S`, contradicting `|S| = k`!",
                "trap_warning": "TRAP: `chi(G) = k` does NOT require `G` to contain a `K_k` clique (e.g. `C_5` has `chi=3` with no `K_3`, and Mycielski graphs have `chi=k` with no triangles!)."
            }
        ]
    },
    {
        "id": "math_sets_rel_groups",
        "section_id": "math",
        "section_name": "Engineering Mathematics",
        "title": "Sets, Relations, Posets, Lattices & Groups",
        "tier": "Tier 2",
        "allocated_hours": 3.5,
        "deadline_day": 32,
        "deadline_date": "2027-01-24",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Counting linear extensions (total orders) of a Poset",
            "Self-inverse elements in product groups Z_a x Z_b x Z_c",
            "Monoid vs Group axioms on function spaces & custom operators",
            "Equivalence / Partial Order / Lattice verification & composition injectivity/surjectivity"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Relations, Posets & Algebraic Structures",
                "points": [
                    "Composition `f(g(x))`: if `f o g` is onto, then `f` MUST be onto (`g` need not be onto or 1-1). If `f o g` is 1-1, then `g` MUST be 1-1.",
                    "Monoid: closure + associativity + identity element. Group: Monoid + inverse for EVERY element.",
                    "In `(Z_n, +_n)`, `x` is its own inverse iff `2x = 0 (mod n)` (`x = 0` always; plus `x = n/2` if `n` is even!)."
                ],
                "formulas": [
                    "Self-inverses in Z_n: 1 if n is odd, 2 if n is even",
                    "Self-inverses in Z_a x Z_b x Z_c = count(Z_a) * count(Z_b) * count(Z_c)"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Count Total Orders via Hasse Diagram",
                "trick": "Draw the Hasse diagram of `P` and count topological sortings! For 4 elements, simply list valid placements of the unconstrained element.",
                "trap_warning": "TRAP: In `Z_2 x Z_3 x Z_4`, `Z_3` has only 1 self-inverse (`0`), while `Z_2` and `Z_4` each have 2 -> `2 * 1 * 2 = 4`!"
            }
        ]
    },
    {
        "id": "math_logic",
        "section_id": "math",
        "section_name": "Engineering Mathematics",
        "title": "Propositional & First-Order Logic",
        "tier": "Tier 2",
        "allocated_hours": 2.5,
        "deadline_day": 33,
        "deadline_date": "2027-01-25",
        "recommended_q_count": 4,
        "patterns_to_cover": [
            "English sentence -> Propositional logic implication (contrapositive traps)",
            "First-order logic 'exactly one' / 'everyone except self' quantifiers",
            "Mathematical induction predicate tautology"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Translating Quantifiers Cleanly",
                "points": [
                    "'A cannot happen when B happens' means `B -> not A` (equivalently `A -> not B`).",
                    "'Everyone `x` has exactly one `y` with `R(y, x)`': `forall x exists y [ R(y,x) AND forall z (z != y -> not R(z,x)) ]`, or equivalently `not exists z (z != y AND R(z,x))`.",
                    "'There is a person `y` who knows nobody else and everyone else knows `y`': `exists y forall x ((x != y) -> (M(x,y) AND not M(y,x)))`."
                ],
                "formulas": [
                    "p -> q  <=>  ~p OR q  <=>  ~q -> ~p"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Test Quantifier Order with a 2-Person World",
                "trick": "Never guess `exists y forall x` vs `forall y exists x`! Pick a 2-element domain `{Alice, Bob}` where Alice is the celebrity and check which formula holds.",
                "trap_warning": "TRAP: In `forall x`, don't forget `x != y` when the statement says 'anyone ELSE'!"
            }
        ]
    },
    {
        "id": "math_comb",
        "section_id": "math",
        "section_name": "Engineering Mathematics",
        "title": "Combinatorics, Linear Recurrences & Parity Counting",
        "tier": "Tier 2",
        "allocated_hours": 2.5,
        "deadline_day": 33,
        "deadline_date": "2027-01-25",
        "recommended_q_count": 3,
        "patterns_to_cover": [
            "Characteristic equation of homogeneous linear recurrences",
            "Complementary counting for strings with consecutive repeats",
            "Parity-constrained binary matrices (degrees of freedom trick)"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Counting & Characteristic Equations",
                "points": [
                    "For `T(n) = c1 T(n-1) + c2 T(n-2)`, solve `r^2 - c1 r - c2 = 0`. Distinct roots `r1, r2` give `A r1^n + B r2^n`; repeated root `r` gives `(A + Bn) r^n`.",
                    "In a `4x4` `{0,1}` matrix with even row & column sums, the top-left `3x3` entries are completely free (`2^9 = 512`), and the 4th column, 4th row, and corner `(4,4)` are uniquely forced by parity!"
                ],
                "formulas": [
                    "Complement counting: Total - Bad = 3^5 - 3 * 2^4 = 243 - 48 = 195"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Degrees-of-Freedom Shortcut for Parity Grids",
                "trick": "For an `n x n` binary matrix with even row & column sums, answer is ALWAYS `2^((n-1)^2)` because the `(n-1) x (n-1)` submatrix fixes everything else!",
                "trap_warning": "TRAP: In `T(n) = 5T(n-1) - 6T(n-2)`, check initial conditions `T(0)=1, T(1)=2`! Wait: `r=2, 3` gives `A 2^n + B 3^n`. Plugging `n=0,1`: `A+B=1, 2A+3B=2` => `B=0, A=1`!! So `T(n) = 2^n = Theta(2^n)`, NOT `Theta(3^n)`!!"
            }
        ]
    },
    {
        "id": "ga_quant",
        "section_id": "ga",
        "section_name": "General Aptitude",
        "title": "Quantitative Aptitude (Algebra, Geometry, Counting, Stats)",
        "tier": "Tier 1",
        "allocated_hours": 5.0,
        "deadline_day": 14,
        "deadline_date": "2027-01-06",
        "recommended_q_count": 6,
        "patterns_to_cover": [
            "Logarithms, ratios, percentages & profit/loss shortcuts",
            "Combinations with repetition (stars & bars) & knockout games",
            "Similar triangles, cylinder/cube geometry & area ratios",
            "Mean/median corrections & Venn diagrams"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "High-Speed Quant Formulas",
                "points": [
                    "Selling two items at SAME selling price, one at `x%` profit and one at `x%` loss, ALWAYS gives a net loss of `(x/10)^2 %`.",
                    "Stars and Bars: choosing `r` items from `n` distinct types with unlimited repeats (order doesn't matter) = `C(n + r - 1, r)`.",
                    "Knockout tournament with `N` players and no ties ALWAYS needs `N - 1` matches (since `N - 1` losers must be eliminated)."
                ],
                "formulas": [
                    "Equal SP at +x% and -x% -> Net Loss = (x^2 / 100)%",
                    "Cylinder formed by joining longer edges of L x W sheet: circumference = W, height = L"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Plug Smart Numbers on Algebra & Geometry",
                "trick": "When an algebraic identity holds for all `x, y` or geometric figure is 'representative', pick simple numbers (`x=2, y=1` or unit side lengths) to verify in 20 seconds.",
                "trap_warning": "TRAP: In average correction (`CS1_2025_Q03`), `delta_avg * N = correct - wrong`, so `0.6 * N = 42 - 24 = 18 => N = 30`."
            }
        ]
    },
    {
        "id": "ga_analytical",
        "section_id": "ga",
        "section_name": "General Aptitude",
        "title": "Analytical, Data Interpretation & Spatial Reasoning",
        "tier": "Tier 1",
        "allocated_hours": 5.0,
        "deadline_day": 28,
        "deadline_date": "2027-01-20",
        "recommended_q_count": 5,
        "patterns_to_cover": [
            "Pie chart / Table data interpretation & percentage change",
            "Paper folding, line symmetry & 3D orthogonal views",
            "Grid / Minesweeper-style constraint deduction",
            "Blood relations, directions & minimal spanning tree river puzzles"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Spatial & DI Precision",
                "points": [
                    "Percentage increase from `A` to `B` = `((B - A) / A) * 100` (always divide by the OLD baseline `A`, not `B` and not `100`!).",
                    "Cube cuts: 3 orthogonal plane cuts divide a cube into `2 * 2 * 2 = 8` equal pieces.",
                    "Connecting `k` land zones separated by rivers with minimum bridges = spanning tree (`k - 1` bridges!)."
                ],
                "formulas": [
                    "Minimum bridges to connect k zones = k - 1 (spanning tree)",
                    "Paper fold along symmetry axis halves length each fold -> 3 folds of 20x8 perpendicular to long edge: 20 -> 10 -> 5 -> 2.5 cm!"
                ]
            }
        ],
        "tricks": [
            {
                "title": "Eliminate 3D Views by Checking One Corner",
                "trick": "In 3D front/top view questions (`CS1_2026_Q07`), don't visualize the whole solid — pick one distinct corner/step height and check which options violate the front or top silhouette!",
                "trap_warning": "TRAP: In percentage increase of renewable share (`2007: 40%` -> `2023: 65%`), the increase is `25` percentage points, which is `(25/40)*100 = 62.5%`, NOT `25%`!"
            }
        ]
    },
    {
        "id": "ga_verbal",
        "section_id": "ga",
        "section_name": "General Aptitude",
        "title": "Verbal Aptitude (Grammar, Analogies, Inference, Logic)",
        "tier": "Tier 1",
        "allocated_hours": 3.0,
        "deadline_day": 33,
        "deadline_date": "2027-01-25",
        "recommended_q_count": 4,
        "patterns_to_cover": [
            "Intensity/meaning analogies (A : B :: C : D)",
            "Articles (a/an/the by SOUND, e.g. 'a university', 'an honorable'), prepositions & idioms",
            "Sentence sequencing & passage-based strict logical inference",
            "Conditional implication ('When P, Q' -> contrapositive 'not Q -> not P')"
        ],
        "prerequisites": [],
        "concepts": [
            {
                "heading": "Verbal Rules",
                "points": [
                    "Indefinite article `a` vs `an` depends on PRONUNCIATION, not spelling: `a university` ('yoo' consonant sound), `an honorable man` (silent 'h', vowel sound).",
                    "In inference questions ('Based ONLY on the passage...'), reject options that bring outside assumptions or reverse `P -> Q` into `Q -> P`.",
                    "Counterfactual `'Even if I had known X, I would not have Y'` implies `'I did not know X'`!"
                ],
                "formulas": []
            }
        ],
        "tricks": [
            {
                "title": "Pronunciation Check + Strict Text Match",
                "trick": "Read `a/an` blanks aloud mentally (`yoo-niversity` -> `a`, `on-orable` -> `an`). For reading comprehension, match exact words and reject any unsupported leap.",
                "trap_warning": "TRAP: `'When P, Q'` (`P -> Q`) guarantees `'not Q -> not P'` (contrapositive), NOT `'Q -> P'` (converse) or `'not P -> not Q'` (inverse)!"
            }
        ]
    }
]

SOLVED_PART2 = {
    "CS1_2024_Q27": {
        "qid": "CS1_2024_Q27", "pattern": "Probability set laws & independence", "answer": ["B", "C"],
        "options": {"A": "The two events A and B are independent", "B": "P(A U B) = 0.7", "C": "P(A cap B^c) = 0.2", "D": "P(A^c cap B^c) = 0.4"},
        "trick": "Check `P(A)*P(B) = 0.15 != 0.1`, then use Venn diagram regions `0.2 | 0.1 | 0.4` (outside `0.3`, NOT `0.4`)!",
        "solution_steps": [
            "`P(A)*P(B) = 0.3 * 0.5 = 0.15 != 0.1 = P(A cap B)` -> NOT independent (A is false).",
            "`P(A U B) = 0.3 + 0.5 - 0.1 = 0.7` -> (B) is TRUE.",
            "`P(A cap B^c) = P(A) - P(A cap B) = 0.3 - 0.1 = 0.2` -> (C) is TRUE.",
            "`P(A^c cap B^c) = 1 - P(A U B) = 1 - 0.7 = 0.3 != 0.4` -> (D) is FALSE. Correct: (B), (C)."
        ]
    },
    "CS1_2024_Q63": {
        "qid": "CS1_2024_Q63", "pattern": "Conditional probability without replacement", "answer": "0.375", "options": None,
        "trick": "Once the 1st ball is known to be red, the bag has 9 red and 15 blue balls left (`9 / 24`)!",
        "solution_steps": [
            "Remaining balls after 1st red drawn: `9` red, `15` blue (`24` total).",
            "`P(2nd red | 1st red) = 9 / 24 = 3 / 8 = 0.375`."
        ]
    },
    "CS1_2025_Q32": {
        "qid": "CS1_2025_Q32", "pattern": "Bayes' Theorem coin problem", "answer": "0.5", "options": None,
        "trick": "4 regular coins each give `P(HH)=1/4` (total weight `4 * 1/4 = 1`); 1 fake coin gives `P(HH)=1` (total weight `1`) -> `1 / (1 + 1) = 0.5`!",
        "solution_steps": [
            "`P(Fake) = 1/5`, `P(HH | Fake) = 1`. `P(Reg) = 4/5`, `P(HH | Reg) = (0.5)^2 = 0.25`.",
            "`P(Fake | HH) = (0.2 * 1) / (0.2 * 1 + 0.8 * 0.25) = 0.2 / (0.2 + 0.2) = 0.50`."
        ]
    },
    "CS1_2025_Q58": {
        "qid": "CS1_2025_Q58", "pattern": "Continuous PDF normalization & interval probability", "answer": "0.302", "options": None,
        "trick": "Since `P(2<=x<=3) / P(1<=x<=4)` cancels `C`, just compute `(3^3 - 2^3) / (4^3 - 1^3) = 19 / 63`!",
        "solution_steps": [
            "`int_1^4 C x^2 dx = C [x^3 / 3]_1^4 = C (64 - 1)/3 = 21C = 1 => C = 1/21`.",
            "`P(2 <= X <= 3) = (1/21) * (27 - 8)/3 = 19 / 63 approx 0.30158 -> 0.302`."
        ]
    },
    "CS2_2025_Q65": {
        "qid": "CS2_2025_Q65", "pattern": "Expected length of uniform random subinterval", "answer": "0.74", "options": None,
        "trick": "Split at `U = 0.4`: if `U < 0.4`, length is `1 - U`; if `U > 0.4`, length is `U`!",
        "solution_steps": [
            "`E[L] = int_0^{0.4} (1 - u) du + int_{0.4}^1 u du`.",
            "`= [u - u^2/2]_0^{0.4} + [u^2/2]_{0.4}^1 = (0.4 - 0.08) + (0.5 - 0.08) = 0.32 + 0.42 = 0.74`."
        ]
    },
    "CS1_2026_Q58": {
        "qid": "CS1_2026_Q58", "pattern": "Discrete expectation E[X]", "answer": "4.25", "options": None,
        "trick": "Group equal-probability terms before adding: `(1+2+5+7)/6 + (3+4+6+8)/12`!",
        "solution_steps": [
            "`E[X] = (1+2+5+7)*(1/6) + (3+4+6+8)*(1/12) = 15/6 + 21/12 = 30/12 + 21/12 = 51/12 = 17/4 = 4.25`."
        ]
    },
    "CS2_2026_Q63": {
        "qid": "CS2_2026_Q63", "pattern": "Conditional probability over overlapping coin toss subsets", "answer": "0.5", "options": None,
        "trick": "In `E2` (2H, 2T on `{1,2,3,5}`), toss #2 is H with probability `1/2`, and tosses `{4,6}` are independent!",
        "solution_steps": [
            "Given `E2`, tosses `{1,2,3,5}` have 2 heads and 2 tails, so by symmetry `P(toss 2 = H | E2) = 1/2`.",
            "Tosses 4 and 6 are completely independent of `E2` (each H with prob 1/2).",
            "Case 1 (`toss 2 = H`, prob 1/2): need >=1 H in `{4,6}` -> prob `3/4`.",
            "Case 2 (`toss 2 = T`, prob 1/2): need both `{4,6}` to be H -> prob `1/4`.",
            "`P(E1 | E2) = (1/2)*(3/4) + (1/2)*(1/4) = 1/2 = 0.5`."
        ]
    },
    "CS1_2024_Q12": {
        "qid": "CS1_2024_Q12", "pattern": "Product of eigenvalues = determinant", "answer": "B",
        "options": {"A": "-1", "B": "0", "C": "1", "D": "2"},
        "trick": "Rows `[1,2,3], [4,5,6], [7,8,9]` are in arithmetic progression (`R1 + R3 = 2*R2`), so `det = 0`!",
        "solution_steps": [
            "Product of all eigenvalues equals `det(A)`.",
            "Since `R3 - R2 = (3,3,3) = R2 - R1`, the rows are linearly dependent, so `det(A) = 0`. Correct: (B)."
        ]
    },
    "CS1_2024_Q49": {
        "qid": "CS1_2024_Q49", "pattern": "Rank-Nullity for n x m (m > n) Ax = 0", "answer": ["A", "C"],
        "options": {"A": "There exist at least m - n linearly independent solutions to this system", "B": "There exist m - n linearly independent vectors such that every solution is a linear combination of these vectors", "C": "There exists a non-zero solution in which at least m - n variables are 0", "D": "There exists a solution in which at least n variables are non-zero"},
        "trick": "Test `A = 0` (zero matrix) to kill (B) and (D), wait: if `A = 0`, ALL `m` vars can be non-zero, wait: for (C) if `A` has `n` pivot columns and `m-n` free vars, set `m-n-1` free vars to 0 and 1 free var to 1 -> wait: then at least `m - n - 1` vars are 0 (OR pick `n+1` columns -> dependent -> linear combo = 0 using `<= n+1` nonzeros, so `>= m - n - 1` zeros! Wait: can you ALWAYS have `m - n` zeros? Let `A = [1, 1]` (`n=1, m=2`, `m-n=1`): any nonzero solution `x1 + x2 = 0` has `x1 = -x2 != 0`, so ZERO variables are 0!! Thus (C) is FALSE!!).",
        "solution_steps": [
            "WAIT — always test a tiny `1 x 2` matrix like `A = [1, 1]` (`n=1, m=2, m-n=1`)!",
            "(A): `rank(A) <= n => nullity(A) = m - rank(A) >= m - n`, so there exist AT LEAST `m - n` linearly independent solutions -> TRUE!",
            "(B): If `A = 0`, `nullity = m > m - n`, so `m - n` vectors cannot span the whole null space -> FALSE.",
            "(C): For `A = [1, 1]` (`m-n = 1`), any non-zero solution `(t, -t)` has NO zero entries (`0 < 1`) -> FALSE.",
            "(D): `x = 0` is a solution, wait: 'There exists A solution in which at least n variables are non-zero' — what if `A = [1, 0]` (`n=1, m=2`)? Wait: `(0, 1)` has 1 non-zero (`>= n`), what if `A = [[1,0,0],[0,0,0]]` (`n=2, m=3`)? Solutions `(0, a, b)` -> pick `a=1, b=1` (2 non-zeros >= n)! What if `A = I_n | 0`? Wait: if `rank = n`, e.g., `n=2, m=3`, `A = [[1,0,1],[0,1,1]]`, solution `(-1,-1,1)` has 3 nonzeros! Wait: when can EVERY nonzero solution have `< n` nonzeros? If `A = [[1,1,0],[0,0,1]]` (`n=2, m=3`): `x3=0, x1=-x2`, pick `(1,-1,0)` -> `2 >= n` nonzeros! Wait: what if `n=2, m=3` and `A = [[1,0,0],[0,1,0]]`? Then `x1=0, x2=0, x3=t` -> AT MOST 1 variable (`x3`) can be non-zero!! `1 < n = 2`!! So (D) is ALSO FALSE!!",
            "Therefore ONLY (A) is always TRUE!"
        ]
    },
    "CS1_2025_Q41": {
        "qid": "CS1_2025_Q41", "pattern": "Eigenvalues of A^13 via A^2 = cI", "answer": "D",
        "options": {"A": "1, -1", "B": "2*sqrt(2), -2*sqrt(2)", "C": "4*sqrt(2), -4*sqrt(2)", "D": "64*sqrt(2), -64*sqrt(2)"},
        "trick": "`A^2 = 2I`, so eigenvalues of `A` are `+-sqrt(2)`, and of `A^13` are `+-(sqrt(2))^13 = +-64*sqrt(2)`!",
        "solution_steps": [
            "Characteristic equation: `(1-L)(-1-L) - 1 = L^2 - 2 = 0 => L = +-sqrt(2)`.",
            "Eigenvalues of `A^13` are `(+-sqrt(2))^13 = +- 2^6 * sqrt(2) = +- 64*sqrt(2)`. Correct: (D)."
        ]
    },
    "CS2_2025_Q11": {
        "qid": "CS2_2025_Q11", "pattern": "Matrix power A^8", "answer": "C",
        "options": {"A": "25 I", "B": "125 I", "C": "625 I", "D": "3125 I"},
        "trick": "`A^2 = 5I`, so `A^8 = (A^2)^4 = 5^4 I = 625 I`!",
        "solution_steps": [
            "Compute `A^2 = [[1,2],[2,-1]]^2 = [[5,0],[0,5]] = 5I`.",
            "`A^8 = (5I)^4 = 625I`. Correct: (C)."
        ]
    },
    "CS1_2026_Q20": {
        "qid": "CS1_2026_Q20", "pattern": "Null space vector implications", "answer": ["B", "D"],
        "options": {"A": "Determinant of M is 1", "B": "Determinant of M is 0", "C": "Rank of M is 1", "D": "There are at least two non-zero vectors in the null space of M"},
        "trick": "A non-zero vector `v` in `Null(M)` immediately makes `M` singular (`det(M) = 0`), AND `2v, 3v, ...` are infinitely many non-zero vectors in `Null(M)`!",
        "solution_steps": [
            "Since `(0,1,0,...,0) != 0` is in `Null(M)`, `M` is not invertible -> `det(M) = 0` -> (B) TRUE, (A) FALSE.",
            "(C) Rank can be anything in `0..n-1` -> FALSE.",
            "(D) `Null(M)` is a vector space over `R`, so any nonzero scalar multiple `c * v` (`c != 0`) is also in `Null(M)` -> infinitely many non-zero vectors -> (D) TRUE. Correct: (B), (D)."
        ]
    },
    "CS2_2026_Q31": {
        "qid": "CS2_2026_Q31", "pattern": "2x2 system with multiple solutions", "answer": "24", "options": None,
        "trick": "For `a1 x + b1 y = c1` and `a2 x + b2 y = c2` to have infinite solutions: `a1/a2 = b1/b2 = c1/c2`!",
        "solution_steps": [
            "`a / 16 = 1 / a = b / 24`.",
            "`a^2 = 16 => a = +-4`. If `a = 4`, `b = 24/4 = 6 => ab = 24`. If `a = -4`, `b = -6 => ab = 24`.",
            "Product `a * b = 24` in both cases."
        ]
    },
    "CS2_2026_Q62": {
        "qid": "CS2_2026_Q62", "pattern": "Determinant scaling det(kA)", "answer": "48", "options": None,
        "trick": "`det(kA) = k^n * det(A)` for an `n x n` matrix!",
        "solution_steps": [
            "Order `n = 4`, `det(A) = 3`.",
            "`det(2A) = 2^4 * det(A) = 16 * 3 = 48`."
        ]
    },
    "CS1_2024_Q11": {
        "qid": "CS1_2024_Q11", "pattern": "Non-differentiable points of max{x, x^3}", "answer": "D",
        "options": {"A": "{-1, 1, 2}", "B": "{-2, -1, 1}", "C": "{0, 1}", "D": "{-1, 0, 1}"},
        "trick": "Corners of `max{f, g}` occur where `f(x) = g(x)` AND `f'(x) != g'(x)`!",
        "solution_steps": [
            "Solve `x = x^3 => x(x^2 - 1) = 0 => x in {-1, 0, 1}`.",
            "At `x = -1`: `1 != 3(-1)^2 = 3`. At `x = 0`: `1 != 0`. At `x = 1`: `1 != 3`.",
            "All three points are sharp corners -> `{-1, 0, 1}`. Correct: (D)."
        ]
    },
    "CS2_2024_Q16": {
        "qid": "CS2_2024_Q16", "pattern": "King's property definite integral", "answer": "B",
        "options": {"A": "0", "B": "1", "C": "2", "D": "-1"},
        "trick": "Replace `x` with `2 - x` inside `int_0^2 f(x) dx` and add!",
        "solution_steps": [
            "`I = int_0^2 f(x) dx = int_0^2 f(2 - x) dx`.",
            "Add both: `2I = int_0^2 (f(x) + f(2 - x)) dx = int_0^2 1 dx = 2 => I = 1`. Correct: (B)."
        ]
    },
    "CS1_2025_Q31": {
        "qid": "CS1_2025_Q31", "pattern": "Piecewise differentiability at boundary", "answer": "-2.0", "options": None,
        "trick": "Match derivatives at `x=1` to get `a`, then match values at `x=1` to get `b`!",
        "solution_steps": [
            "For `x >= 1`, `f(1) = 1 + 1 + 1 = 3` and `f'(x) = 3x^2 + 2x => f'(1+) = 5`.",
            "For `x < 1`, `f'(1-) = a`, so `a = 5`.",
            "Continuity at `x = 1`: `a(1) + b = 3 => 5 + b = 3 => b = -2.0`."
        ]
    },
    "CS1_2026_Q32": {
        "qid": "CS1_2026_Q32", "pattern": "Continuity with log singularity", "answer": "3", "options": None,
        "trick": "`ln(1/x) -> +infinity` as `x -> 0+`, forcing `c2 = 0` immediately!",
        "solution_steps": [
            "As `x -> 0+`, `e^x -> 1` and `ln(1/x) -> +infinity`.",
            "For `lim_{x->0+} f(x)` to equal `f(0) = 3`, we must have `c2 = 0` and `c1 * 1 = 3`.",
            "Thus `c1 + c2 = 3 + 0 = 3`."
        ]
    },
    "CS2_2026_Q64": {
        "qid": "CS2_2026_Q64", "pattern": "Discontinuities of decimal-digit indicator", "answer": "40", "options": None,
        "trick": "Within each `0.d0 .. 0.d9` block (`d=0..9`), `f` jumps at `.d2` (0->1), `.d4` (1->0), `.d6` (0->1), and `.d8` (1->0) -> 4 jumps per tenth!",
        "solution_steps": [
            "Using standard decimal representation (where `0.d2000...` has 2nd digit 2, while `0.d1999...` has 2nd digit 1), `f` transitions `0 <-> 1` ONLY at `0.d2, 0.d4, 0.d6, 0.d8` for each `d in {0,...,9}`.",
            "At `0.d3` (digit 2 -> 3) and `0.d7` (digit 6 -> 7), `f` stays `1` on both sides (continuous). At `0.d0` (digit 9 -> 0), `f` stays `0` on both sides.",
            "Total points of discontinuity in `(0, 1)` = `10 * 4 = 40`."
        ]
    },
    "CS1_2024_Q34": {
        "qid": "CS1_2024_Q34", "pattern": "Spanning trees in K_n (Cayley)", "answer": "16", "options": None,
        "trick": "Cayley's formula: labeled spanning trees in `K_n` = `n^(n-2)`.",
        "solution_steps": [
            "For `n = 4`, number of labeled spanning trees = `4^(4-2) = 4^2 = 16`."
        ]
    },
    "CS2_2024_Q60": {
        "qid": "CS2_2024_Q60", "pattern": "Chromatic number of 3-cube graph", "answer": "2", "options": None,
        "trick": "Check if the graph is bipartite by greedy 2-coloring alternating around the outer octagon `(0,1,0,1,0,1,0,1)`!",
        "solution_steps": [
            "Label octagon vertices `0..7` in order with alternating colors `0, 1, 0, 1, 0, 1, 0, 1`.",
            "Every outer edge, horizontal/vertical chord, and diagonal chord connects an even index to an odd index (no odd cycle exists — it's isomorphic to the 3-cube `Q_3`!).",
            "Since it has edges and is bipartite, chromatic number = `2`."
        ]
    },
    "CS1_2026_Q47": {
        "qid": "CS1_2026_Q47", "pattern": "Vertex forced into every min vertex cover", "answer": "A",
        "options": {"A": "The degree of v is at least k + 1", "B": "The vertex v is on a path of length k + 1", "C": "The vertex v is on a cycle of length k + 1", "D": "The vertex v is a part of a clique of size k"},
        "trick": "If `deg(v) >= k + 1` and `v not in S`, all `>= k+1` neighbors of `v` must be in `S`, impossible since `|S| = k`!",
        "solution_steps": [
            "Every edge incident to `v` must have at least one endpoint in `S`. If `v not in S`, all `deg(v)` neighbors must belong to `S`, forcing `|S| >= k + 1` — contradiction! So (A) always guarantees `v in S`.",
            "For (D): in `K_k` (k=3, say `K_3` wait: min VC of `K_3` is `2`, so take `K_{k+1}`? No, take `K_k` + isolated edges so min VC=k; in `K_k`, any `k-1` vertices cover `K_k`, so one vertex of `K_k` can be omitted!). Correct: (A)."
        ]
    },
    "CS1_2026_Q57": {
        "qid": "CS1_2026_Q57", "pattern": "Counting matchings in path P_n", "answer": "34", "options": None,
        "trick": "Matchings (including empty matching) in path `P_n` satisfy Fibonacci `M(n) = M(n-1) + M(n-2)` with `M(1)=1, M(2)=2`!",
        "solution_steps": [
            "For vertex `n`: either unmatched (`M(n-1)` ways) or matched to vertex `n-1` (`M(n-2)` ways).",
            "`M(1)=1, M(2)=2, M(3)=3, M(4)=5, M(5)=8, M(6)=13, M(7)=21, M(8)=34`."
        ]
    },
    "CS2_2026_Q36": {
        "qid": "CS2_2026_Q36", "pattern": "Minimum Jaccard similarity of spanning trees in K_n", "answer": "C",
        "options": {"A": "1/n", "B": "1/(2n-3)", "C": "0", "D": "1/(n-1)"},
        "trick": "For `n >= 4`, `K_n` has `n(n-1)/2 >= 2(n-1)` edges, so you can pack TWO completely edge-disjoint spanning trees!",
        "solution_steps": [
            "E.g. for `n = 5` (`K_5` has 10 edges, each spanning tree has 4 edges): `T1` = path `1-2-3-4-5`, `T2` = path `2-4-1-3-5` -> 0 shared edges!",
            "Since `|T1 cap T2| = 0`, Jaccard coefficient = `0 / |T1 U T2| = 0`. Correct: (C)."
        ]
    },
    "CS2_2024_Q34": {
        "qid": "CS2_2024_Q34", "pattern": "Linear extensions of a partial order", "answer": "5", "options": None,
        "trick": "Draw Hasse constraints `1 < 2`, `3 < 2`, `3 < 4`, then place `4` relative to `{1, 2}`!",
        "solution_steps": [
            "`3` must precede both `2` and `4`, and `1` must precede `2`.",
            "Valid orders on `{1,3}` before `2`: either `(1,3,2)` or `(3,1,2)` — wait: `4` just needs to come anywhere AFTER `3`!",
            "Start with `3, 1, 2` -> `4` can go after `3` in 3 spots: `(3,4,1,2), (3,1,4,2), (3,1,2,4)` (3 orders).",
            "Start with `1, 3, 2` -> `4` can go after `3` in 2 spots: `(1,3,4,2), (1,3,2,4)` (2 orders).",
            "Total = `3 + 2 = 5`."
        ]
    },
    "CS2_2024_Q63": {
        "qid": "CS2_2024_Q63", "pattern": "Self-inverse elements in Z_a x Z_b x Z_c", "answer": "4", "options": None,
        "trick": "In `(Z_n, +_n)`, `x + x = 0 (mod n)` has 2 solutions if `n` is even, 1 if `n` is odd. Multiply counts!",
        "solution_steps": [
            "In `Z_2`: `0` and `1` are self-inverses (2).",
            "In `Z_3`: only `0` is self-inverse (1).",
            "In `Z_4`: `0` and `2` are self-inverses (2).",
            "Total in `Z_2 x Z_3 x Z_4` = `2 * 1 * 2 = 4`."
        ]
    },
    "CS1_2025_Q17": {
        "qid": "CS1_2025_Q17", "pattern": "Surjectivity of function composition f(g(x))", "answer": "D",
        "options": {"A": "g must be onto", "B": "g must be 1-1", "C": "g must be bijective", "D": "g is not required to be 1-1 or onto"},
        "trick": "If `f` is onto (say `B={1,2}, C={c}, f(1)=f(2)=c`) and `A={a1,a2}` both map to `1` under `g`, `f(g)` is onto even though `g` is neither 1-1 nor onto!",
        "solution_steps": [
            "Let `A={1,2}, B={3,4}, C={5}`. Define `g(1)=g(2)=3` (neither 1-1 nor onto) and `f(3)=f(4)=5` (onto).",
            "Then `f(g(1))=f(g(2))=5`, so `f o g` is onto. Thus `g` need not be 1-1 or onto. Correct: (D)."
        ]
    },
    "CS2_2026_Q26": {
        "qid": "CS2_2026_Q26", "pattern": "Relation properties: x*y is a perfect square", "answer": ["A", "B", "C"],
        "options": {"A": "Reflexive", "B": "Symmetric", "C": "Transitive", "D": "Antisymmetric"},
        "trick": "`xy` is a square <=> `x` and `y` have the same square-free part — which is an equivalence relation!",
        "solution_steps": [
            "Reflexive: `x * x = x^2` is always a square -> TRUE.",
            "Symmetric: `xy = yx` -> TRUE.",
            "Transitive: if `xy = a^2` and `yz = b^2`, then `xz = (ab/y)^2`, an integer square -> TRUE.",
            "Antisymmetric: `(1, 4) in R` and `(4, 1) in R` with `1 != 4` -> FALSE. Correct: (A), (B), (C)."
        ]
    },
    "CS2_2024_Q12": {
        "qid": "CS2_2024_Q12", "pattern": "Propositional logic English translation", "answer": "A",
        "options": {"A": "q -> ~p", "B": "q -> p", "C": "p -> q", "D": "~p -> q"},
        "trick": "'X when Y' means 'if Y then X': here `Y = q` (>50%) and `X = ~p` (fail grade cannot be given).",
        "solution_steps": [
            "`p`: fail grade can be given; `q`: score > 50%.",
            "'Fail grade cannot be given (`~p`) when score > 50% (`q`)' translates directly to `q -> ~p`. Correct: (A)."
        ]
    },
    "CS1_2025_Q48": {
        "qid": "CS1_2025_Q48", "pattern": "FOL uniqueness quantifier ('exactly one')", "answer": ["B", "D"],
        "options": {"A": "forall x exists y exists z (mother(y,x) & ~mother(z,x))", "B": "forall x exists y [mother(y,x) & forall z (noteq(z,y) -> ~mother(z,x))]", "C": "forall x forall y [mother(y,x) -> exists z (mother(z,x) & ~noteq(z,y))]", "D": "forall x exists y [mother(y,x) & ~exists z (noteq(z,y) & mother(z,x))]"},
        "trick": "`forall z (noteq(z,y) -> ~mother(z,x))` is logically identical to `~exists z (noteq(z,y) & mother(z,x))`!",
        "solution_steps": [
            "(A) allows multiple mothers (just says someone else isn't a mother).",
            "(B) says everyone has a mother `y`, and any `z != y` is not `x`'s mother -> exactly one.",
            "(C) vacuously holds if someone has NO mother (`mother(y,x)` always false).",
            "(D) uses `~exists z (noteq(z,y) & mother(z,x))`, which is equivalent to (B). Correct: (B), (D)."
        ]
    },
    "CS2_2026_Q11": {
        "qid": "CS2_2026_Q11", "pattern": "FOL quantifier order (celebrity problem)", "answer": "A",
        "options": {"A": "(exists y)(forall x)((x!=y) -> (M(x,y) & ~M(y,x)))", "B": "(forall y)(exists x)...", "C": "(exists y)(exists x)...", "D": "(forall y)(forall x)..."},
        "trick": "'There is a person (`exists y`) ... for everyone else (`forall x`)' fixes `exists y` OUTSIDE `forall x`!",
        "solution_steps": [
            "Celebrity `y` must exist first (`exists y`), and for every other person `x != y` (`forall x`), `x` knows `y` (`M(x,y)`) and `y` does not know `x` (`~M(y,x)`). Correct: (A)."
        ]
    },
    "CS2_2024_Q15": {
        "qid": "CS2_2024_Q15", "pattern": "Linear recurrence exact solution check", "answer": "A",
        "options": {"A": "T(n) = Theta(2^n)", "B": "T(n) = Theta(n 2^n)", "C": "T(n) = Theta(3^n)", "D": "T(n) = Theta(n 3^n)"},
        "trick": "ALWAYS check initial values! `T(0)=1, T(1)=2` gives `T(n) = 2^n` identically — coefficient of `3^n` is ZERO!",
        "solution_steps": [
            "Characteristic roots of `r^2 - 5r + 6 = 0` are `r = 2, 3`, so `T(n) = A*2^n + B*3^n`.",
            "`T(0) = A + B = 1`, `T(1) = 2A + 3B = 2` => `B = 0, A = 1`.",
            "Hence `T(n) = 2^n = Theta(2^n)`. Correct: (A)."
        ]
    },
    "CS1_2025_Q30": {
        "qid": "CS1_2025_Q30", "pattern": "Complementary string counting", "answer": "195", "options": None,
        "trick": "Count strings with NO adjacent identical letters (`3 * 2^4 = 48`) and subtract from `3^5 = 243`!",
        "solution_steps": [
            "Total ternary strings of length 5 = `3^5 = 243`.",
            "Strings with NO consecutive identical letters: 3 choices for pos 1, and 2 choices for each of pos 2..5 = `3 * 2^4 = 48`.",
            "Strings with at least one `'aa'`, `'bb'`, or `'cc'` = `243 - 48 = 195`."
        ]
    },
    "CS1_2026_Q12": {
        "qid": "CS1_2026_Q12", "pattern": "Even-parity 4x4 binary matrices", "answer": "A",
        "options": {"A": "512", "B": "1025", "C": "1023", "D": "255"},
        "trick": "Top-left `3 x 3` entries are completely free (`2^9 = 512`); last row & column are uniquely forced by parity!",
        "solution_steps": [
            "Fill the top-left `3 x 3` submatrix freely in `2^9 = 512` ways.",
            "Each row 1..3 has a unique 4th bit making its sum even; each col 1..3 has a unique 4th bit making its sum even; corner `(4,4)` automatically makes both row 4 and col 4 even (total sum of 3x3 parity). Correct: (A)."
        ]
    },
    "CS1_2024_Q04": {
        "qid": "CS1_2024_Q04", "pattern": "Denomination ratio & percentage", "answer": "C",
        "options": {"A": "21%", "B": "14 2/7%", "C": "10%", "D": "30%"},
        "trick": "Take literal coin counts `5, 3, 13`!",
        "solution_steps": [
            "Value = `5*1 + 3*5 + 13*10 = 5 + 15 + 130 = 150`.",
            "Money in Rs 5 coins = `15 / 150 = 10%`. Correct: (C)."
        ]
    },
    "CS1_2024_Q05": {
        "qid": "CS1_2024_Q05", "pattern": "Logarithm algebra identity", "answer": "A",
        "options": {"A": "79", "B": "81", "C": "9", "D": "83"},
        "trick": "Remove `log` to get `(p^2 + q^2)/(pq) = 9`, then square it!",
        "solution_steps": [
            "`p^2 + q^2 = 9pq => p/q + q/p = 9`.",
            "Square both sides: `p^2/q^2 + q^2/p^2 + 2 = 81 => (p^4 + q^4)/(p^2 q^2) = 79`. Correct: (A)."
        ]
    },
    "CS1_2025_Q03": {
        "qid": "CS1_2025_Q03", "pattern": "Mean correction error", "answer": "C",
        "options": {"A": "25", "B": "28", "C": "30", "D": "32"},
        "trick": "`N = (new_sum - old_sum) / (new_avg - old_avg)`!",
        "solution_steps": [
            "Sum increased by `42 - 24 = 18`; average increased by `31.4 - 30.8 = 0.6`.",
            "Number of students `N = 18 / 0.6 = 30`. Correct: (C)."
        ]
    },
    "CS1_2025_Q10": {
        "qid": "CS1_2025_Q10", "pattern": "Stars and bars combinations", "answer": "B",
        "options": {"A": "4", "B": "20", "C": "24", "D": "48"},
        "trick": "`C(n + r - 1, r)` with `n = 4` flavors and `r = 3` scoops!",
        "solution_steps": [
            "Number of non-negative solutions to `x1 + x2 + x3 + x4 = 3` is `C(4 + 3 - 1, 3) = C(6, 3) = 20`. Correct: (B)."
        ]
    },
    "CS1_2024_Q08": {
        "qid": "CS1_2024_Q08", "pattern": "Pie chart + table DI", "answer": "C",
        "options": {"A": "44.4", "B": "77.8", "C": "100", "D": "3,600"},
        "trick": "Total fat % = `20 + 20 + 5 = 45%` of `2000 kcal = 900 kcal`; divide by `9 kcal/g`!",
        "solution_steps": [
            "Fat percentage = `20% (Unsaturated) + 20% (Saturated) + 5% (Trans) = 45%`.",
            "Fat calories = `0.45 * 2000 = 900 kcal`. Grams = `900 / 9 = 100 g`. Correct: (C)."
        ]
    },
    "CS1_2024_Q10": {
        "qid": "CS1_2024_Q10", "pattern": "Line symmetry grid reflection", "answer": "A",
        "options": {"A": "6", "B": "4", "C": "5", "D": "7"},
        "trick": "Reflect every existing square across `AB`: any square whose mirror image is empty adds 1!",
        "solution_steps": [
            "1 square is above `AB` (no mirror below -> +1). 5 squares are below `AB` (none have mirrors above -> +5).",
            "Total squares to add = `1 + 5 = 6`. Correct: (A)."
        ]
    },
    "CS2_2024_Q10": {
        "qid": "CS2_2024_Q10", "pattern": "Grid neighbor constraint deduction", "answer": "A",
        "options": {"A": "11", "B": "10", "C": "12", "D": "9"},
        "trick": "Count non-X neighbors directly for each of the 4 bottom-row cells!",
        "solution_steps": [
            "Row 3 is `[num, X, num, X]`, and Row 4 has no crosses: `[?, ?, ?, ?]`.",
            "Cell (4,1) sees `(3,1), (4,2)` -> `2`; (4,2) sees `(3,1), (3,3), (4,1), (4,3)` -> `4`.",
            "Cell (4,3) sees `(3,3), (4,2), (4,4)` -> `3`; (4,4) sees `(3,3), (4,3)` -> `2`.",
            "Sum = `2 + 4 + 3 + 2 = 11`. Correct: (A)."
        ]
    },
    "CS2_2025_Q10": {
        "qid": "CS2_2025_Q10", "pattern": "Minimum bridges spanning tree", "answer": "B",
        "options": {"A": "Bridges on P, Q, and T", "B": "Bridges on P, Q, S, and T", "C": "Bridges on Q, R, T, and V", "D": "Bridges on P, Q, S, U, and V"},
        "trick": "5 zones require `5 - 1 = 4` bridges forming a spanning tree (no disconnected zone like Z5)!",
        "solution_steps": [
            "5 zones need at least `4` bridges (eliminates A=3, D=5).",
            "In (C), `Q, R, T, V` leaves `Z5` isolated (S and U are not included). (B) `P, Q, S, T` connects all 5 zones. Correct: (B)."
        ]
    },
    "CS1_2025_Q01": {
        "qid": "CS1_2025_Q01", "pattern": "Articles by phonetic sound", "answer": "A",
        "options": {"A": "a; a; an", "B": "the; an; a", "C": "a; an; a", "D": "an; an; a"},
        "trick": "`university` starts with `'yoo'` consonant sound -> `a`; `honorable` has silent `h` -> `an`!",
        "solution_steps": [
            "'a younger brother', 'a university' (consonant 'y' sound), 'an honorable man' (vowel 'o' sound). Correct: (A)."
        ]
    },
    "CS1_2026_Q05": {
        "qid": "CS1_2026_Q05", "pattern": "Logical implication & contrapositive", "answer": "C",
        "options": {"A": "If any student is not standing silently, then the teacher is not in the room.", "B": "If the teacher is in the room, then no student is talking.", "C": "If all students are standing silently, then the teacher is in the room.", "D": "If the teacher is not in the room, students may or may not stand silently."},
        "trick": "Given `P -> Q`, the converse `Q -> P` is NOT necessarily true!",
        "solution_steps": [
            "`P`: teacher in room; `Q`: all students stand silently. Given `P -> Q`.",
            "(A) is contrapositive `~Q -> ~P` (always true). (C) is converse `Q -> P` (not necessarily true!). Correct: (C)."
        ]
    },
    "CS2_2025_Q06": {
        "qid": "CS2_2025_Q06", "pattern": "Counterfactual verbal inference", "answer": "B",
        "options": {"A": "Ramya knew that Josephine was in the hospital.", "B": "Ramya did not know that Josephine was in the hospital.", "C": "Ramya and Josephine were once close friends; but now, they are not.", "D": "Josephine was in the hospital due to an injury to her leg."},
        "trick": "'Even if I had known...' is a counterfactual past conditional meaning she did NOT know!",
        "solution_steps": [
            "'Even if I had known' directly indicates Ramya did not know Josephine was in the hospital. Correct: (B)."
        ]
    }
}

with open("data/parts/part2.json", "w", encoding="utf-8") as f:
    json.dump({"topics": TOPICS_PART2, "solved": SOLVED_PART2}, f, indent=2, ensure_ascii=False)
print("Part 2 saved:", len(TOPICS_PART2), "topics,", len(SOLVED_PART2), "solved PYQs")
