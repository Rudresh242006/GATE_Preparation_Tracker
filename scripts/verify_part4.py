import math, itertools

# === COA ===
# CS1_2024_Q55: T(k) = 10 + 90/k + 10*(k-1) -> minimize over integer k>=1
print("CS1_2024_Q55 min k:", min(range(1,20), key=lambda k: 10 + 90/k + 10*(k-1)))

# CS1_2024_Q56: 25% load/store, ideal CPI=2, I-cache miss=2%, D-cache miss=8%, penalty=100
cpi_actual = 2 + 0.02*100 + 0.25*0.08*100
print("CS1_2024_Q56 speedup =", round(cpi_actual / 2, 2))

# CS2_2024_Q11: 4 MHz, 8 B/cycle, 1% cycles -> 0.01 * 4e6 * 8 * 8 bps
print("CS2_2024_Q11 bps =", int(0.01 * 4_000_000 * 8 * 8))

# CS2_2024_Q57: 32-bit, 16 regs (4 bits each x 2 = 8), 8 addr modes (3 bits), 16-bit scalar -> opcode bits = 32 - 8 - 3 - 16 = 5 -> 2^5 = 32
print("CS2_2024_Q57 opcodes =", 2**(32 - 4 - 4 - 3 - 16))

# CS2_2024_Q58: non-pipe CPI=6 at 2GHz. Pipe: ideal=1, stalls = 0.2*2 + 0.2*3 = 1.0 -> CPI_pipe = 2.0 -> speedup = 6/2 = 3.0
print("CS2_2024_Q58 speedup =", round(6.0 / (1 + 0.2*2 + 0.2*3), 1))

# CS2_2024_Q61: 150 instrs (75 R, 75 I). 1 bit type + 7 bits op = 8 bits OPCODE (Y=8).
# 50 regs -> 6 bits per reg field.
# R-type: 8 + X + 3*6 = 32 -> X = 6. I-type: 8 + 2*6 + Z = 32 -> Z = 12.
# X + 2Y + Z = 6 + 16 + 12 = 34!
print("CS2_2024_Q61 X+2Y+Z =", 6 + 2*8 + 12)

# CS1_2025_Q36: 1MB MM (20-bit addr), 16KB cache (2^14), block 16B (2^4) -> 1024 blocks, index=10 bits, offset=4 bits, tag=20-14=6 bits -> 6 * 1024 = 6 * 2^10
print("CS1_2025_Q36 tag bits =", 6 * 1024)

# CS1_2025_Q53: L1(0.95, 10ns), L2(0.85, 20ns incl L1 penalty), MM(200ns incl L1+L2 penalty)
amat53 = 0.95*10 + 0.05*(0.85*20 + 0.15*200)
print("CS1_2025_Q53 AMAT =", round(amat53, 2))

# CS2_2025_Q32: Booth's Q = 1010 0100 1010 1010, append Q_-1 = 0 -> count transitions!
Q_str = "1010010010101010" + "0"
trans = sum(1 for i in range(16) if Q_str[i] != Q_str[i+1])
print("CS2_2025_Q32 Booth ops =", trans)

# CS2_2025_Q55: L1=1ns (hit 90%), L2 hit 80% (miss penalty L2->L1 = 10ns), MM->L2 penalty = 100ns
# AMAT = 1 + 0.10*(10 + 0.20*100) = 1 + 0.10*30 = 4.0!
print("CS2_2025_Q55 AMAT =", round(1 + 0.1*(10 + 0.2*100), 1))

# CS2_2025_Q56: stages 180,250,150,170,250 + latch 10 -> T_clk = 250+10 = 260 ns.
# 1000 instrs = (5 + 1000 - 1) * 260 ns = 1004 * 260 ns = 261040 ns = 261.04 us!
print("CS2_2025_Q56 us =", round((5 + 1000 - 1) * 260 / 1000, 2))

# CS1_2026_Q60: EX stage stalls when ceil(t_EX) - 1 > 0:
# LOAD(1.8->2, +1)*15 + IMUL(1.5->2,+1)*10 + IDIV(2.5->3,+2)*5 + FADD(1.7->2,+1)*10 + FSUB(1.7->2,+1)*5 + FMUL(2.8->3,+2)*15 + FDIV(3.2->4,+3)*5
stalls60 = 15*1 + 10*1 + 5*2 + 10*1 + 5*1 + 15*2 + 5*3
print("CS1_2026_Q60 stalls =", stalls60)

# CS2_2026_Q44: 16-bit instr, 16 regs (4 bits/reg).
# M-type: 2 regs + 6-bit imm = 14 bits -> 2-bit opcode (max 4). Uses 2! (leaves 2 prefixes for 2-bit).
# R-type: 3 regs = 12 bits -> 4-bit opcode (expanding from remaining 2 prefixes: 2 * 2^2 = 8 total 4-bit slots). Uses 7! (leaves 1 prefix of 4-bit).
# C-type: 1 reg + 6-bit offset = 10 bits -> 6-bit opcode (expanding from remaining 1 4-bit prefix: 1 * 2^2 = 4!).
print("CS2_2026_Q44 max C-type =", ((4 - 2) * 4 - 7) * 4)

# CS2_2026_Q52: 4KB cache (2^12), 16B block (2^4) -> 256 blocks (index 8 bits, offset 4 bits).
# P=0x845B32, Q=0x845B26, R=0x845B36, S=0x846B32
for name, addr in [('P',0x845B32),('Q',0x845B26),('R',0x845B36),('S',0x846B32)]:
    print(f"  {name}: tag={hex(addr>>12)}, idx={(addr>>4)&0xFF}, off={addr&0xF}")

# CS2_2026_Q56: 1MB MM (20-bit), 0xA2C28 -> block 176 (0xB0).
# Wait: 0xA2C28 in binary: A=1010, 2=0010, C=1100, 2=0010, 8=1000 -> bits [19:0] = 1010 0010 1100 0010 1000.
# 176 in binary = 1011 0000 (8 bits)! Where does 10110000 appear in 0xA2C28?!
b20 = f"{0xA2C28:020b}"
print("CS2_2026_Q56 b20 =", b20, "176=", f"{176:08b}")
# Wait: 176 = 10110000 -> let's find ALL alignments of block_idx == 176 (padded with leading zeros!) in b20!
for offset_bits in range(0, 12):
    val = (0xA2C28 >> offset_bits)
    # check for what index_bits val & ((1<<idx_bits)-1) == 176
    for idx_bits in range(8, 21 - offset_bits):
        if (val & ((1 << idx_bits) - 1)) == 176:
            cache_kb = (1 << (offset_bits + idx_bits)) // 1024
            print(f"  match: off={offset_bits}, idx={idx_bits} -> cache={cache_kb} KB")

# CS2_2026_Q57: non-pipe 1.6 GHz, CPI=5 -> T_non = 5/1.6 = 3.125 ns.
# Pipe: 1.2 GHz, CPI = 1 + 0.3*2 = 1.6 -> T_pipe = 1.6/1.2 = 4/3 ns.
print("CS2_2026_Q57 speedup =", round((5/1.6) / (1.6/1.2), 2))

# === CN ===
# CS1_2024_Q58: LPM R2=10.1.1.128/25 (.128..255), R4=10.1.1.192/26 (.192..255)
# Hosts: .16(R1), .72(R3), .132(R2), .191(R2), .205(R4) -> 2 hosts -> 40 packets!
print("CS1_2024_Q58 R2 packets =", 2 * 20)

# CS1_2024_Q65: 1420B (1400 data). Link1 MTU=542 -> max data <=520 (div by 8: 520!).
# Fragments after Link1: [520, 520, 360] data (total sizes 540, 540, 380).
# Link2 MTU=360 -> max data <=340 -> div by 8: 336!
# Each 520 splits into [336, 184] (2 frags); 360 splits into [336, 24] (2 frags) -> 2+2+2 = 6!
print("CS1_2024_Q65 frags =", 2+2+2)

# CS1_2025_Q57: 15000B message (Wait: 15000B payload or IP datagram? Look at phrasing: "message of size 15000 bytes", MTU=5000, MTU2=3000!)
# Router-1 MTU=5000 (max data 4980 -> div by 8: 4976!). Wait: if 15000 includes 20B header -> 14980 data; if message is 15000 data -> 15000 data:
# 15000 / 4976 -> 3 of 4976 + 1 of 72 (or 52) -> 4 frags after R1!
# R2 MTU=3000 (max data 2980 -> div by 8: 2976!): each 4976 splits into 2 frags (2976 + 2000), plus last 72 (or 52) -> 2+2+2+1 = 7!
print("CS1_2025_Q57 frags =", 2+2+2+1)

# CS2_2025_Q36: Stop&Wait frame=3000b, R=2000bps -> Tt=1.5s, Tp=0.1s -> eff = 1.5 / (1.5 + 0.2) = 1.5/1.7 = 88.235%
print("CS2_2025_Q36 eff =", round(1.5 / 1.7 * 100, 2))

# CS1_2026_Q44: slow start threshold=10000, RTT=1ms.
# t=0 (round 0): sends 1 (seg 1).
# t=1 (round 1): sends 2 (segs 2..3).
# t=k (round k): sends 2^k, cumulative = 2^(k+1)-1!
# k=9: cum = 1023. k=10 (t=10ms): sends 1024..2047 -> seg 2000 starts at t=10 (assuming negligible Tt -> 10 <= t < 11)!
print("CS1_2026_Q44 round for 2000:", next(k for k in range(15) if 2**(k+1)-1 >= 2000))

# CS1_2026_Q45: 1000b, 100kbps -> Tt=10ms. Tp=100ms -> 2Tp = 200ms -> a = Tp/Tt = 10 -> W >= 1 + 2a = 21!
print("CS1_2026_Q45 W =", 1 + 2 * (100 / 10))

# CS2_2026_Q33: 255.255.240.0 -> /20 -> 12 host bits -> 2^12 - 2 = 4094!
print("CS2_2026_Q33 =", 2**12 - 2)

# CS2_2026_Q43: CRC data=110001011, gen=1001
data = int("110001011000", 2)
gen = int("1001", 2)
rem = data
for shift in range(8, -1, -1):
    if rem & (1 << (shift + 3)):
        rem ^= (gen << shift)
print("CS2_2026_Q43 CRC rem =", f"{rem:03b}")

# CS2_2026_Q58: recv_win=48KB, MSS=2KB -> 24 MSS. ssthresh=16KB -> 8 MSS.
# Round 1: cwnd=1 MSS (2KB). Round 2: 2 MSS (4KB). Round 3: 4 MSS (8KB). Round 4: 8 MSS (16KB == ssthresh)!
# Wait: does it say "rounds required to reach congestion avoidance"?
# Round 1 sends 1 -> Round 2 sends 2 -> Round 3 sends 4 -> after Round 3 ACKs (so Round 4 starts AT cwnd=8 MSS = 16KB, entering CA!), or 3 rounds of slow start! Let's check wording carefully!

# CS2_2026_Q65: 3000 km = 3e6 m, prop = 5 ns/m -> Tp = 15 ms. BW = 10^8 bps.
# Wrap-around >= 60s: 60s * 10^8 bps / 8 = 7.5e8 bytes -> log2(7.5e8) = 29.48 -> N >= 30 bits!
# Max utilization: window >= 2*Tp*BW/8 + ... <= 2*15ms*12.5MB/s = 375,000 bytes (only 19 bits, dominated by 60s wraparound!).
print("CS2_2026_Q65 bytes in 60s =", 60 * 10**8 // 8, "bits =", math.ceil(math.log2(60 * 10**8 // 8)))

# === TOC & CD ===
# CS1_2024_Q59: CNF derivation of len=90 string: ALWAYS 2*|w| - 1 = 179 steps!
print("CS1_2024_Q59 CNF steps =", 2*90 - 1)

# CS1_2024_Q61: r = 0* + 1*, s = 01* + 10*, strings over {0,1} len <= 5 neither in r nor s
in_rs = 0; total_le5 = 0
for L in range(0, 6):
    for bits in itertools.product('01', repeat=L):
        w = ''.join(bits)
        total_le5 += 1
        in_r = (set(w) <= {'0'}) or (set(w) <= {'1'})
        in_s = (len(w)>=1 and w[0]=='0' and set(w[1:]) <= {'1'}) or (len(w)>=1 and w[0]=='1' and set(w[1:]) <= {'0'})
        if in_r or in_s: in_rs += 1
print("CS1_2024_Q61 neither in r nor s =", total_le5 - in_rs)

# CS2_2024_Q62: L1 = b* a b* (a b* a b*)* (odd number of a's!), L2 = len <= 4
cnt62 = 0
for L in range(0, 5):
    for bits in itertools.product('ab', repeat=L):
        if bits.count('a') % 2 == 1:
            cnt62 += 1
print("CS2_2024_Q62 =", cnt62)

# CS2_2025_Q60: min DFA states for prod(x) mod 7 == 2 over {1,2,3,4}
# States are residues mod 7 reachable from 1 using {1,2,3,4} -> {1,2,3,4,5,6} (all 6 non-zero residues mod 7!).
# Check if all 6 states are pairwise distinguishable (wait: any x can transition to 2? Let's minimize DFA in Python!):
# Wait: for state r in {1..6}, on '1'->r, on '2'->2r, on '3'->3r, on '4'->4r. Accepting = {2}.
# For r1 != r2 in {1..6}, 2 * r1^(-1) mod 7 != 2 * r2^(-1) mod 7... wait: we only have alphabet {1,2,3,4}, not 5,6! Let's run Hopcroft/Moore minimization in Python!
trans60 = {r: {d: (r*d)%7 for d in [1,2,3,4]} for r in range(1,7)}
part60 = {r: (1 if r==2 else 0) for r in range(1,7)}
while True:
    np = {r: (part60[r], tuple(part60[trans60[r][d]] for d in [1,2,3,4])) for r in range(1,7)}
    u = {v:i for i,v in enumerate(set(np.values()))}
    norm = {r: u[v] for r,v in np.items()}
    if len(set(norm.values())) == len(set(part60.values())): break
    part60 = norm
print("CS2_2025_Q60 min DFA states =", len(set(part60.values())))

# CS1_2024_Q37: SDD MMLK
# D->"M"D1 -> "MM" -> D.val = 5 + 5 + (-5) = 5
# H->"L"H1 -> "L" -> H.val = 50 + (-10) = 40
# T->eps -> -5
# U->"K" -> 5
# S = 5 + 40 - 5 + 5 = 45!
print("CS1_2024_Q37 SDD =", (5+5-5) + (50-10) + (-5) + 5)

# CS2_2024_Q65: SLR GOTO(I0, S) for S'->S, S->SS | Aa | bAc | Bc | bBa, A->d#, B->@
# I0 = closure({S'->.S}) = {S'->.S, S->.SS, S->.Aa, S->.bAc, S->.Bc, S->.bBa, A->.d#, B->.@}
# GOTO(I0, S) kernel: {S'->S., S->S.S} -> closure adds all S, A, B items (7 items!) -> 2 + 6 = 8? Wait: S->.SS is ALREADY in closure -> let's count exact distinct items!
# Kernel: S'->S. (1), S->S.S (2). Closure of S->S.S adds: S->.SS (3), S->.Aa (4), S->.bAc (5), S->.Bc (6), S->.bBa (7), A->.d# (8), B->.@ (9) -> 9 items!
print("CS2_2024_Q65 GOTO(I0,S) items = 9")

# CS2_2026_Q35: x1 23mm 78 y 7z zz5 14A 8H AaYcD
# id = letter (letter|digit)*, number = digit+
# x1 -> id(x1) [1]
# 23mm -> number(23), id(mm) [2,3]
# 78 -> number(78) [4]
# y -> id(y) [5]
# 7z -> number(7), id(z) [6,7]
# zz5 -> id(zz5) [8]
# 14A -> number(14), id(A) [9,10]
# 8H -> number(8), id(H) [11,12]
# AaYcD -> id(AaYcD) [13]
import re
s35 = "x1 23mm 78 y 7z zz5 14A 8H AaYcD"
toks = re.findall(r'[A-Za-z][A-Za-z0-9]*|[0-9]+', s35)
print("CS2_2026_Q35 tokens =", len(toks), toks)
