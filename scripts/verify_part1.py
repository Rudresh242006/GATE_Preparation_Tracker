import struct, math

# Verify CS1_2024_Q33: + Highest Left, - High Right, * Medium Right, / Low Right
# Expression: 3 + 1 + 5 * 2 / 7 + 2 - 4 - 7 - 6 / 2
# Grouping by + (Left): (3+1+5)=9, (7+2)=9 => 9 * 2 / 9 - 4 - 7 - 6 / 2
# Grouping by - (High, Right): 9 - (4 - (7 - 6))? Wait: 9 * 2 / (9 - (4 - (7 - 6))) / 2 !
# Let's carefully evaluate step by step:
# + first (Highest, Left): 3+1+5 = 9; 7+2 = 9 -> 9 * 2 / 9 - 4 - 7 - 6 / 2
# - second (High, Right): 9 - (4 - (7 - 6)) = 9 - (4 - 1) = 9 - 3 = 6 -> 9 * 2 / 6 / 2
# * third (Medium, Right): 9 * 2 = 18 -> 18 / 6 / 2
# / fourth (Low, Right): 18 / (6 / 2) = 18 / 3 = 6!
print("CS1_2024_Q33 =", 18 // (6 // 2))

# Verify CS1_2024_Q48
def f_q48(x, y):
    for _ in range(y):
        x = x + x + y
    return x
print("CS1_2024_Q48 (20,10) > 2^20?", f_q48(20, 10), f_q48(20, 10) > 2**20)
print("CS1_2024_Q48 (20,20) > 2^20?", f_q48(20, 20) > 2**20)
print("CS1_2024_Q48 (10,20) > 2^20?", f_q48(10, 20) > 2**20)

# Verify CS1_2025_Q61
def foo_25(S):
    if len(S) == 0: return 0
    if len(S) == 1: return 1
    if S[0] != S[1]: return 1 + foo_25(S[1:])
    return foo_25(S[1:])
print("CS1_2025_Q61 =", foo_25([0,1,2,2,2,0,0,1,1]))

# Verify CS1_2026_Q61
def bar_26(n):
    return 0 if n == 1 else 1 + bar_26(n // 2)
def foo_26(n):
    return 1 if n == 1 else 1 + foo_26(bar_26(n))
for n in range(1, 200):
    if foo_26(n) == 5:
        print("CS1_2026_Q61 =", n)
        break

# Verify CS2_2026_Q60
a, b, c = 5, 11, 20
a = c # *ptr = c
a = b # a = *(&b)
c = c - a
print("CS2_2026_Q60 =", c)

# Verify CS1_2024_Q41 (max-heap build)
arr = [82, 101, 90, 11, 111, 75, 33, 131, 44, 93]
def max_heapify(a, i, n):
    largest = i
    l, r = 2*i+1, 2*i+2
    if l < n and a[l] > a[largest]: largest = l
    if r < n and a[r] > a[largest]: largest = r
    if largest != i:
        a[i], a[largest] = a[largest], a[i]
        max_heapify(a, largest, n)
for i in range(len(arr)//2 - 1, -1, -1):
    max_heapify(arr, i, len(arr))
print("CS1_2024_Q41 max-heap top 3 =", arr[:3])

# Verify CS1_2026_Q62 BST preorder -> postorder
pre = [50, 25, 13, 40, 30, 47, 75, 60, 70, 80, 77]
def pre_to_post(arr):
    if not arr: return []
    root = arr[0]
    left = [x for x in arr[1:] if x < root]
    right = [x for x in arr[1:] if x > root]
    return pre_to_post(left) + pre_to_post(right) + [root]
post = pre_to_post(pre)
print("CS1_2026_Q62 post =", post, "pos(60) =", post.index(60) + 1)

# Verify CS1_2025_Q65 Double hashing
h = [None]*11
for k in [63, 50, 25, 79, 67, 24]:
    h1 = k % 11
    h2 = 1 + (k % 7)
    for i in range(11):
        slot = (h1 + i*h2) % 11
        if h[slot] is None:
            h[slot] = k
            if k == 24:
                print("CS1_2025_Q65 slot of 24 =", slot)
            break

# Verify CS1_2026_Q24 Linear probing
P = [None]*11
for x in [1, 13, 22, 15, 11, 24]:
    idx = (x + 7) % 11
    while P[idx] is not None:
        idx = (idx + 1) % 11
    P[idx] = x
print("CS1_2026_Q24 empty slots =", [i for i,v in enumerate(P) if v is None])

# Verify CS2_2026_Q30 Chaining
buckets = [[] for _ in range(9)]
for k in [5, 28, 19, 15, 26, 33, 12, 17, 10]:
    buckets[k % 9].append(k)
print("CS2_2026_Q30 longest chain =", max(len(b) for b in buckets))

# Verify CS2_2026_Q32 Merge sort void merges
A = [10, 7, 8, 19, 41, 35, 25, 31]
void_cnt = 0
def ms(arr):
    global void_cnt
    if len(arr) <= 1: return arr
    mid = len(arr)//2
    L = ms(arr[:mid])
    R = ms(arr[mid:])
    if L[-1] <= R[0]:
        void_cnt += 1
    return sorted(L + R)
ms(A)
print("CS2_2026_Q32 void merges =", void_cnt)

# Verify CS2_2024_Q59 MST count
# Vertices: a,b,c,d,e,f,g
# Weights 1: ab(1), af(1), cd(1), de(1) -> must be in every MST (4 edges)
# Remaining components after weight 1: {a,b,f}, {c,d,e}, {g}
# Weight 2 edges connecting components:
# Left-to-g: ag(2), bg(2), fg(2) -> 3 edges connecting {a,b,f} to {g}
# Right-to-g: cg(2), dg(2), eg(2) -> 3 edges connecting {c,d,e} to {g}
# Weight 3 edges: bc(3), fe(3) -> never needed if we pick 1 from left-to-g and 1 from right-to-g (cost 4+2+2=8!)
print("CS2_2024_Q59 MST count =", 3 * 3)

# Verify IEEE 754 CS2_2025_Q49, CS1_2026_Q36, CS2_2026_Q34
def hex_to_f32(hx):
    return struct.unpack('>f', bytes.fromhex(hx))[0]
X, Y, Z = hex_to_f32('C1100000'), hex_to_f32('40C00000'), hex_to_f32('41400000')
print("CS2_2025_Q49 X,Y,Z =", X, Y, Z, "4(X+Y)+Z=", 4*(X+Y)+Z, "2Y-Z=", 2*Y-Z, "4X+3Z=", 4*X+3*Z, "X+Y+Z=", X+Y+Z)
X26, Y26 = hex_to_f32('35C00000'), hex_to_f32('34A00000')
Z26_hex = struct.pack('>f', X26 + Y26).hex().upper()
print("CS1_2026_Q36 Z_hex =", Z26_hex)
print("CS2_2026_Q34 =", hex_to_f32('C2710000'))

# Verify CS1_2025_Q42 & CS1_2026_Q48 K-maps
# CS1_2025_Q42: F(b3,b2,b1,b0) = sum(0,2,4,8,10,11,12)
mins_42 = {0,2,4,8,10,11,12}
def eval_A(b3,b2,b1,b0): return (not b1 and not b0) or (not b2 and not b0) or (b1 and not b2 and b3)
print("CS1_2025_Q42 opt A matches?", {i for i in range(16) if eval_A((i>>3)&1,(i>>2)&1,(i>>1)&1,i&1)} == mins_42)

# CS1_2026_Q48: sum(1,2,3,4,5,7,10,12,13,14)
mins_48 = {1,2,3,4,5,7,10,12,13,14}
def f48_A(p,q,r,s): return (not p and s) or (q and not r) or (not p and not q and r) or (not q and r and not s)
def f48_B(p,q,r,s): return (not p and s) or (q and not r) or (not p and not q and r) or (p and r and not s)
def f48_C(p,q,r,s): return (not p and s) or (q and not r) or (p and q and not s) or (p and r and not s)
def f48_D(p,q,r,s): return (not p and s) or (q and not r) or (p and q and not s) or (not q and r and not s)
for name, fn in [('A',f48_A),('B',f48_B),('C',f48_C),('D',f48_D)]:
    got = {i for i in range(16) if fn((i>>3)&1,(i>>2)&1,(i>>1)&1,i&1)}
    print(f"CS1_2026_Q48 {name} matches?", got == mins_48, "diff=", got ^ mins_48)
