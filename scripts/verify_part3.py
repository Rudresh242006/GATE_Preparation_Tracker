import math

# 1. CS1_2024_Q54: 512 GB disk, 32 surfaces, 4096 sectors/track, 1024 B/sector
cylinders = (512 * 2**30) // (32 * 4096 * 1024)
print("CS1_2024_Q54 cylinders =", cylinders)

# 2. CS1_2024_Q62: 2KB page size (2048 B). Pages 0..3 -> frames 1, 3, 2, 0. VA = 2500
p = 2500 // 2048; off = 2500 % 2048
frames = [1, 3, 2, 0]
print("CS1_2024_Q62 PA =", frames[p]*2048 + off)

# 3. CS2_2024_Q37: A(0,10), B(2,6), C(4,3), D(6,7)
# SRTF:
# t=0..2: A(rem 8). t=2: B(6) < A(8) -> B runs.
# t=2..4: B(rem 4). t=4: C(3) < B(4) -> C runs.
# t=4..7: C finishes at 7! (D arrived at 6 with 7).
# t=7: B(4), D(7), A(8) -> B finishes at 11; D finishes at 18; A finishes at 26.
# TAT: A=26-0=26, B=11-2=9, C=7-4=3, D=18-6=12. Wait = TAT - burst: A=16, B=3, C=0, D=5 -> sum=24 -> avg=6.0!
# NP-SJF: A runs 0..10 (finishes 10). At 10, B(6), C(3), D(7) ready -> C(10..13), B(13..19), D(19..26).
# Wait: A=0, C=10-4=6, B=13-2=11, D=19-6=13 -> sum=30 -> avg=7.5!
print("CS2_2024_Q37 SRTF=", 24/4, "NP-SJF=", 30/4)

# 4. CS2_2024_Q53: 6000 RPM -> 1 rot = 10 ms -> avg rot = 5 ms. Seek = 5 ms.
# 500 sectors/track -> transfer 1 sector = 10ms/500 = 0.02 ms.
# Total per random sector = 5 + 5 + 0.02 = 10.02 ms. For 3000 sectors = 30060 ms = 30.06 s!
print("CS2_2024_Q53 =", round(3000 * (5 + 5 + 10/500) / 1000, 2))

# 5. CS2_2024_Q64: 32-bit, 4KB page, 4B PTE -> 1024 PTEs/page.
# 2000 unique pages. Outer PD = 1 page always.
# Min inner PT pages: ceil(2000/1024) = 2 -> X = 1 + 2 = 3.
# Max inner PT pages: each of 1024 inner PT pages gets >=1 PTE (since 2000 >= 1024, all 1024 inner pages can be touched!) -> Y = 1 + 1024 = 1025.
# X + Y = 3 + 1025 = 1028!
print("CS2_2024_Q64 X+Y =", (1 + math.ceil(2000/1024)) + (1 + 1024))

# 6. CS1_2025_Q51: 1M file, 64K blocks, 4B pointer reserved -> usable per block = 65536 - 4 = 65532 B.
usable = 65536 - 4
num_blocks = math.ceil((2**20) / usable)
last_used = (2**20) % usable
waste = usable - last_used # note last block reserves 4B for NULL pointer, so internal fragmentation is unused data space!
print("CS1_2025_Q51 blocks=", num_blocks, "waste=", waste)

# 7. CS1_2025_Q54: 3 frames, ref = [1,3,2,4,2,3,1,2,4,3,1,4], lookahead window = 4 (current + next 3)
refs = [1,3,2,4,2,3,1,2,4,3,1,4]
frames = []
faults = 0
for i, r in enumerate(refs):
    if r in frames: continue
    faults += 1
    if len(frames) < 3:
        frames.append(r)
    else:
        win = refs[i+1:i+4] # next 3 pages (since window of 4 includes current!)
        # Wait: check if tie breaking matters! Let's print state at each step!
        victim = max(frames, key=lambda f: win.index(f) if f in win else 999)
        print(f"  step {i} ref={r}, frames={frames}, next3={win}, evict={victim}")
        frames[frames.index(victim)] = r
print("CS1_2025_Q54 faults =", faults)

# 8. CS2_2025_Q26: P1(0,10), P2(1,13), P3(2,6), P4(8,9) SRTF
# t=0..1: P1(rem 9). t=1..2: P1(rem 8, P2=13). t=2..8: P3(6) finishes at 8!
# At t=8: P1(8), P4(9), P2(13) -> P1 finishes 16; P4 finishes 25; P2 finishes 38.
# TAT: P1=16-0=16, P3=8-2=6, P4=25-8=17, P2=38-1=37 -> sum=76 -> avg = 19!
print("CS2_2025_Q26 avg TAT =", (16+6+17+37)/4)

# 9. CS2_2025_Q58: 2^32 VAS, 4096B (2^12) page -> 20 bits VPN. Inner PTE = 8B -> 4096/8 = 512 = 2^9 entries/inner PT -> 9 bits inner index -> b = 20 - 9 = 11!
print("CS2_2025_Q58 b =", 20 - 9)

# 10. CS1_2026_Q59: 15000 rpm -> 1 rot = 4 ms -> avg rot = 2 ms, 1 sector = 4/400 = 0.01 ms.
# Track 0 -> 5 (5 ms) + 10*(2 + 0.01) -> 12 (7 ms) + 10*(2 + 0.01) -> 7 (5 ms) + 10*(2 + 0.01)
seek = (5 + 7 + 5) * 1.0
rw = 30 * (2.0 + 4.0/400)
print("CS1_2026_Q59 =", round(seek + rw, 1))

# 11. CS1_2026_Q64: Actuators(6s) at 10,20,30,40,50; Controllers(8s) at 11,22,33,44,55. FCFS!
arr = sorted([(10,'A',6),(20,'A',6),(30,'A',6),(40,'A',6),(50,'A',6),
              (11,'C',8),(22,'C',8),(33,'C',8),(44,'C',8),(55,'C',8)])
t = 0; waits = []
for a, typ, b in arr:
    start = max(t, a)
    waits.append(start - a)
    t = start + b
print("CS1_2026_Q64 avg wait =", sum(waits)/len(waits), waits)

# 12. CS2_2026_Q53: 16 GB disk, 2 KB block -> total blocks = 16*2^30 / 2048 = 2^23 = 8,388,608.
# Each block holds 2048 B: 4B next ptr + 2044 B for 4-byte block numbers -> 511 block numbers/block!
# Wait: does the list store ALL free blocks INCLUDING the blocks used by the list itself, or 2^23 / 511?
# Let's check exact wording: "number of blocks required to hold the free disk block numbers" -> ceil(2^23 / 511) = 16417 (or if list blocks aren't free: N_list * 511 >= 2^23 - N_list -> N_list * 512 >= 2^23 -> 2^23 / 512 = 16384!!).
print("CS2_2026_Q53 ceil(2^23/511)=", math.ceil(2**23 / 511), "2^23/512=", 2**23 // 512)

# 13. CS2_2026_Q54: TLB reach 1MB, page 4KB -> 256 TLB entries.
# VAS 64GB = 2^36 -> VPN = 24 bits. PAS 1GB = 2^30 -> PFN = 18 bits.
# Entry = 4 (pid) + 24 (VPN) + 18 (PFN) + 2 (ctrl) = 48 bits = 6 bytes.
# Size = 256 * 6 = 1536 bytes!
print("CS2_2026_Q54 TLB bytes =", 256 * (4 + 24 + 18 + 2) // 8)

# 14. CS2_2026_Q55: holes [20, 4, 25, 18, 7, 9, 15, 12]. Best-fit P1=16 -> 18 (leaves 2). P2=9 -> 9 (leaves 0).
holes = [20, 4, 25, 18, 7, 9, 15, 12]
for sz in [16, 9]:
    idx = min((i for i,h in enumerate(holes) if h >= sz), key=lambda i: holes[i])
    holes[idx] -= sz
print("CS2_2026_Q55 holes < 8KB =", sum(1 for h in holes if 0 < h < 8), "final holes=", holes)

# 15. DBMS checks:
# CS2_2024_Q56: 4 attrs, X!=0, Y!=0, X cap Y = 0: for each attr, 3 choices (in X, in Y, in neither) -> 3^4 - (both 0? no, X=0 is 2^4, Y=0 is 2^4, both 0 is 1) -> 3^4 - 2*2^4 + 1 = 81 - 32 + 1 = 50!
print("CS2_2024_Q56 useful FDs =", 3**4 - 2*(2**4) + 1)
# CS1_2026_Q65: R(A,B,C,D), CKs = {AB, AC} -> superkeys containing AB (4) + containing AC (4) - containing ABC (2) = 6!
print("CS1_2026_Q65 superkeys =", 4 + 4 - 2)
