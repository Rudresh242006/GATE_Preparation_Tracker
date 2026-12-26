import math, itertools
from fractions import Fraction

# 1. CS1_2024_Q63: 10 red, 15 blue. Given 1st is red, P(both red) = 9 / 24 = 0.375
print("CS1_2024_Q63 =", round(9/24, 3))

# 2. CS2_2024_Q18: 6 dice all distinct = 6! / 6^6
print("CS2_2024_Q18 =", Fraction(math.factorial(6), 6**6))

# 3. CS1_2025_Q32: 4 regular (pH=0.5), 1 fake (pH=1). Two heads -> P(fake | HH)
p_hh_reg = 0.25
p_hh_fake = 1.0
p_fake_given_hh = (0.2 * p_hh_fake) / (0.8 * p_hh_reg + 0.2 * p_hh_fake)
print("CS1_2025_Q32 =", round(p_fake_given_hh, 2))

# 4. CS1_2025_Q56: 5-bit error free, flip p=0.01
print("CS1_2025_Q56 =", round(0.99**5, 3))

# 5. CS1_2025_Q58: P(x) = C x^2 on [1,4]. int_1^4 x^2 dx = (64-1)/3 = 21 -> C = 1/21. P(2<=x<=3) = (27-8)/3 / 21 = 19/63
print("CS1_2025_Q58 =", round(19/63, 3))

# 6. CS1_2026_Q11: Urn 1R, 1B. Pick random, return + 1 same color. After 2 steps equal (2R, 2B):
# Step1 R(1/2)->(2R,1B)->Step2 B(1/3)->(2R,2B) = 1/6. Or B(1/2)->(1R,2B)->R(1/3)->(2R,2B) = 1/6. Total = 1/3.
print("CS1_2026_Q11 =", Fraction(1,6) + Fraction(1,6))

# 7. CS1_2026_Q58: E[X] = (1+2+5+7)*(1/6) + (3+4+6+8)*(1/12)
ex = (1+2+5+7)/6 + (3+4+6+8)/12
print("CS1_2026_Q58 =", round(ex, 2), Fraction(15,6)+Fraction(21,12))

# 8. CS2_2026_Q63: 6 coin tosses. E1: >=2H among {2,4,6}. E2: equal H/T (2H,2T) among {1,2,3,5}.
total = 0; e2 = 0; e12 = 0
for bits in itertools.product([0,1], repeat=6):
    # 1-indexed: b1=bits[0], b2=bits[1], b3=bits[2], b4=bits[3], b5=bits[4], b6=bits[5]
    cond_e2 = (bits[0]+bits[1]+bits[2]+bits[4] == 2)
    cond_e1 = (bits[1]+bits[3]+bits[5] >= 2)
    if cond_e2:
        e2 += 1
        if cond_e1: e12 += 1
print("CS2_2026_Q63 =", Fraction(e12, e2), float(Fraction(e12, e2)))

# 9. CS2_2025_Q65: U ~ Uniform(0,1). Subinterval containing 0.4:
# If U < 0.4: length is 1 - U. If U > 0.4: length is U.
# E[L] = int_0^0.4 (1-u) du + int_0.4^1 u du = [u - u^2/2]_0^0.4 + [u^2/2]_0.4^1 = (0.4 - 0.08) + (0.5 - 0.08) = 0.32 + 0.42 = 0.74!
print("CS2_2025_Q65 =", (0.4 - 0.4**2/2) + (0.5 - 0.4**2/2))

# 10. CS1_2025_Q41: A = [[1,1],[1,-1]] -> A^2 = [[2,0],[0,2]] = 2I. Eigenvalues of A are +-sqrt(2), of A^13 are +-(sqrt(2))^13 = +-64*sqrt(2)!
# 11. CS2_2025_Q11: A = [[1,2],[2,-1]] -> A^2 = 5I -> A^8 = 5^4 I = 625 I!
# 12. CS2_2026_Q31: ax + y = b, 16x + ay = 24. Multiple solutions -> a/16 = 1/a = b/24 -> a=+-4, b=+-6 -> a*b = 24!
# 13. CS2_2026_Q62: det(4x4 A)=3 -> det(2A) = 2^4 * 3 = 48!
print("CS2_2026_Q62 =", (2**4)*3)

# 14. CS1_2025_Q31: f(x)=ax+b (x<1), x^3+x^2+1 (x>=1). At x=1: f(1)=3, f'(1)=3+2=5=a -> a+b=3 -> b = -2.0!
# 15. CS1_2026_Q32: c1*e^x - c2*ln(1/x)? Wait check PNG of CS1_2026_Q32! Let's inspect it!
# 16. CS1_2026_Q57: matchings in path P8 (8 vertices): M(n) = M(n-1) + M(n-2), M(0)=1, M(1)=1, M(2)=2 -> M(8)
m = [1, 1]
for i in range(2, 9):
    m.append(m[-1] + m[-2])
print("CS1_2026_Q57 (P8 matchings) =", m[8])

# 17. CS1_2024_Q34: Cayley's formula n^(n-2) = 4^2 = 16!
# 18. CS2_2024_Q34: total orders containing P={(1,2),(3,2),(3,4)} on {1,2,3,4}
perms = list(itertools.permutations([1,2,3,4]))
cnt_po = sum(1 for p in perms if p.index(1)<p.index(2) and p.index(3)<p.index(2) and p.index(3)<p.index(4))
print("CS2_2024_Q34 =", cnt_po)

# 19. CS2_2024_Q63: elements in Z2 x Z3 x Z4 that are own inverses (2x = 0 mod n):
# Z2: {0,1} (2), Z3: {0} (1), Z4: {0,2} (2) -> 2*1*2 = 4!
print("CS2_2024_Q63 =", 2*1*2)

# 20. CS1_2025_Q30: ternary strings len 5 with >=1 adjacent pair ("aa","bb","cc"):
# Total = 3^5 = 243. Without adjacent same = 3 * 2^4 = 48. Answer = 243 - 48 = 195!
print("CS1_2025_Q30 =", 3**5 - 3*(2**4))

# 21. CS1_2026_Q12: 4x4 binary matrices with even # of 1s in every row & col -> 3x3 top-left arbitrary, last row/col parity-determined! 2^9 = 512!
print("CS1_2026_Q12 =", 2**9)

# 22. GA checks: CS1_2024_Q04 (5*5 / (5*1+3*5+13*10) = 15/150 = 10%), CS1_2024_Q05 ((p^2+q^2)/(pq)=9 -> (p^2/q^2 + q^2/p^2) = 81-2=79),
# CS1_2024_Q08 (25% of 2000 = 500? Wait: 20+20+5 = 45% of 2000 = 900 kcal -> 900/9 = 100g!),
# CS1_2025_Q03 (N*(31.4-30.8) = 42-24=18 -> N=30), CS1_2025_Q10 (C(4+3-1, 3) = C(6,3) = 20)
print("GA CS1_2024_Q08 =", 0.45*2000/9, "CS1_2025_Q03 =", 18/0.6, "CS1_2025_Q10 =", math.comb(6,3))
