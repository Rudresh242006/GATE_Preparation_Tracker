# CS1_2024_Q64: M1(A: X1,X2)->S1, M2(B: X3,X4)->S2, M3(C: Q1,Q2)->Y?
# Wait let's check the PNG of CS1_2024_Q64 or trace carefully: X1=1, X2=1 -> M1 output is always 1! X3=0, X4=0 -> M2 output is always 0!
# So M3 inputs are 1 (at 0) and 0 (at 1) (or vice versa), controlled by C! Regardless of A, B (4 combos), one value of C selects the 1-input! So 4 * 1 = 4 combinations!

# CS1_2025_Q59 FSM minimization:
# Transitions (next_0, next_1, out_0, out_1)
fsm = {
    'A': ('F','B',0,0),
    'B': ('D','C',0,0),
    'C': ('F','E',0,0),
    'D': ('G','A',1,0),
    'E': ('D','C',0,0),
    'F': ('F','B',1,1),
    'G': ('G','H',0,1),
    'H': ('G','A',1,0),
}
# 0-equiv: by output (out0, out1):
# (0,0): A, B, C, E
# (1,0): D, H
# (1,1): F
# (0,1): G
part = {s: (v[2], v[3]) for s, v in fsm.items()}
while True:
    new_part = {}
    for s, v in fsm.items():
        new_part[s] = (part[s], part[v[0]], part[v[1]])
    # normalize ids
    uniq = {val: idx for idx, val in enumerate(sorted(set(new_part.values()), key=str))}
    norm = {s: uniq[val] for s, val in new_part.items()}
    if len(set(norm.values())) == len(set(part.values())):
        break
    part = norm
print("CS1_2025_Q59 min states =", len(set(part.values())), part)

# CS1_2026_Q21: F(P,Q) = (P' + Q) XOR (P' Q)
for p in [0,1]:
    for q in [0,1]:
        f = ((not p) or q) != ((not p) and q)
        a = not (p != q)
        b = (p != q)
        c = ((not p) != q)
        d = ((not p) != (not q))
print("CS1_2026_Q21 matches:", {
    opt: all((((not p) or q) != ((not p) and q)) == fn(p,q) for p in [0,1] for q in [0,1])
    for opt, fn in [('A', lambda p,q: not(p!=q)), ('B', lambda p,q: p!=q), ('C', lambda p,q: (not p)!=q), ('D', lambda p,q: (not p)!=(not q))]
})

# CS1_2026_Q37: 2-bit saturating counter
rows = [
    (0,0,0, 0,1),
    (0,0,1, 1,0),
    (0,1,0, 1,1),
    (0,1,1, 1,1),
    (1,0,0, 0,0),
    (1,0,1, 0,0),
    (1,1,0, 0,1),
    (1,1,1, 1,0),
]
def check_37(d1_fn, d0_fn):
    return all(d1_fn(p,q1,q0)==n1 and d0_fn(p,q1,q0)==n0 for p,q1,q0,n1,n0 in rows)
print("CS1_2026_Q37 B matches?", check_37(
    lambda p,q1,q0: int((not p and q1) or (not p and q0) or (q1 and q0)),
    lambda p,q1,q0: int((not p and not q0) or (not p and q1) or (q1 and not q0))
))

# CS2_2026_Q50: 1,2,3,4,5 -> Stack S then Queue Q -> output 4 3 1 2 5
def sim_50(assign):
    S, Q = [], []
    for x, target in zip([1,2,3,4,5], assign):
        if target == 'S': S.append(x)
        else: Q.append(x)
    out = []
    while S: out.append(S.pop())
    while Q: out.append(Q.pop(0))
    return out
for opt, a in [('A','SQSSQ'),('B','QQSSQ'),('C','QQQSS'),('D','SSSQQ')]:
    print(f"CS2_2026_Q50 {opt}: {sim_50(a)}")

# CS1_2025_Q63: gate(14362)
def gate(n):
    newnum = turn = 0
    t = 1
    while n >= t: t *= 10
    t //= 10
    while t > 0:
        d = n // t
        n = n % t
        t //= 10
        if turn: newnum = 10*newnum + d
        turn = (turn + 1) % 2
    return newnum
print("CS1_2025_Q63 =", gate(14362))

# CS2_2025_Q62: arr=[30,50,10,0,0], ptr=&arr[1], a=*ptr(50), (*ptr)++ (arr[1]=51), ptr++ (ptr=&arr[2]=10), print a + *ptr + arr[1]
print("CS2_2025_Q62 =", 50 + 10 + 51)

# CS2_2026_Q61: max possible value of func(start, end) -> wait let's check full text of CS2_2026_Q61!
def func26(start, end):
    length = end + 1 - start
    if length < 1 or start < 0 or end < 0: return 0
    if length % 3 == 0: return func26(start+1, end)
    elif length % 3 == 1: return 1 + func26(start, end-1)
    else: return func26(start+2, end)
print("CS2_2026_Q61 sample (0,20):", func26(0, 20), "(0,21):", func26(0, 21), "(0,1):", func26(0,1))
# Wait: for length%3==1 -> returns 1 + func(start, end-1) -> new length is %3==0 -> returns func(start+1, end-1) -> new length %3==2 -> returns func(start+3, end-1) -> length %3==0 ...Wait! Every 3 reduction only adds 1 ONCE?! Let's check for range(0, 100)!
print("CS2_2026_Q61 max for end<=50:", max(func26(s,e) for s in range(20) for e in range(s, 50)))

# CS2_2024_Q35: distance of [2, 5, 3, 1, 4, 2, 6] = n - LIS (non-decreasing)
arr35 = [2, 5, 3, 1, 4, 2, 6]
dp = [1]*len(arr35)
for i in range(len(arr35)):
    for j in range(i):
        if arr35[j] <= arr35[i]:
            dp[i] = max(dp[i], dp[j]+1)
print("CS2_2024_Q35 =", len(arr35) - max(dp), "LIS len =", max(dp))
