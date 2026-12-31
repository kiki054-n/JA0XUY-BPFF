"""「エネルギー・空間・バリオンの創生理論」（2026-12-30）の数と形の検算（標準ライブラリのみ）。

確かめるのは計算と幾何だけで、物理として起きたかどうかは確かめていない。
"""
from itertools import combinations
from math import dist, isclose, sqrt


def check(name, ok, note=""):
    print(("真 " if ok else "偽 ") + name + (f"  … {note}" if note else ""))
    assert ok, name


# 1. 4 点を結ぶ 6 本の線
T = [(.5, .5, .5), (.5, -.5, -.5), (-.5, .5, -.5), (-.5, -.5, .5)]
E = list(combinations(range(4), 2))
vec = lambda e: tuple(b-a for a, b in zip(T[e[0]], T[e[1]]))
dot = lambda u, v: sum(a*b for a, b in zip(u, v))
check("4 点を結ぶ線は 6 本", len(E) == 6)
check("1 点から出る線は 3 本、残り 3 点どうしの線も 3 本",
      sum(0 in e for e in E) == 3 and sum(0 not in e for e in E) == 3)
pairs = [(e, f) for e, f in combinations(E, 2) if not set(e) & set(f)]
check("向かい合う線は 3 組で、組の 2 本は直角", len(pairs) == 3 and all(isclose(dot(vec(e), vec(f)), 0) for e, f in pairs))
mid = lambda e, P: tuple((a+b)/2 for a, b in zip(P[e[0]], P[e[1]]))
M = {mid(e, T) for e in E}
check("6 本の中点は ±X・±Y・±Z の 6 点（正八面体の頂点）",
      M == {tuple(s*.5 if i == k else 0. for i in range(3)) for k in range(3) for s in (1, -1)})
check("中点は半径 0.5 の球に接し、4 点は球の外", all(isclose(dist(m, (0, 0, 0)), .5) for m in M)
      and all(dist(t, (0, 0, 0)) > .5 for t in T), f"頂点 {sqrt(3)/2:.3f}")

# 2. 反転
R = [tuple(-x for x in t) for t in T]
check("反転の前も後も 4 点の和は 0", all(sum(p[i] for p in P) == 0 for P in (T, R) for i in range(3)))
check("反転で 4 点は 1 つも重ならず、合わせて立方体の 8 頂点", len(set(T) | set(R)) == 8)
check("反転しても 6 つの中点の組は変わらない", {mid(e, R) for e in E} == M)
one = [R[0]] + T[1:]
check("1 点だけ反転すると和は 0 でなくなる", any(sum(p[i] for p in one) != 0 for i in range(3)))

# 3. 二枚の膜：向きはそれぞれ反転、大きさは互いに逆数
check("N_U=-a, N_M=-1/a なら、a によらず積は 1", all(isclose((-a)*(-1/a), 1) for a in (.1, .5, 1, 2, 7)))

# 4. 段ごとの数（1 つの粒子から、粒子 2 と境界 1）
p, b = 6, 3
print("段  粒子  境界  合計   発生")
print(f" 2 {p:5d} {b:5d} {p+b:5d}")
for n in range(3, 7):
    born = 2*p + p
    p, b = p + 2*p, b + p
    print(f" {n} {p:5d} {b:5d} {p+b:5d} {born:6d}")
    assert p == 2*b and p+b == 3**n and born == p
check("粒子:境界 = 2:1、合計は 3 の段乗、発生は粒子の合計と同じ", True)
check("すきまが 1 マスずつ取るなら段 4 で入らない（81 > 64）", 54+27 > 4**3)

# 5. 125 が満ちる時と、収縮の後
check("段 6 の 486 は 500 に 14 足りない", 500-486 == 14)
check("OOπO 500 = 要素 2000 = 1500 + 500", 500*4 == 1500+500)
check("7 段目 343 = 中へ 14 + 外へ 329", 14+329 == 343)
check("7 段目が 3 倍の決まりのままなら発生粒子は 972 で、343 とは合わない", 2*486 == 972 != 343)
check("収縮の後 125 = 1 + 124、124 を満たす OπO は要素 372", 124*3 == 372)
print(f"   比べる相手：バリオンの割合 {0.02237/0.6736**2:.2%}（Planck 2018）、箱 1/125 = {1/125:.2%}")

# 6. 追記（2026-12-30 11:55〜12:12）
from fractions import Fraction
from itertools import product

p, b = 2, 1                        # 段 1：光速になるまでの境界 1 と、2 粒子
check("段 1 から同じ決まりで段 2 の 6・3 が出る", (3*p, b+p) == (6, 3) and p+b == 3)

q = Fraction(2, 3)*Fraction(3, 4)**5
check("F が等しく 4 つに分かれるなら、段 1 から 5 回で粒子の側は 15.8%", round(float(q), 3) == .158, f"{float(q):.2%}")
print(f"   もう 1 回数えると {float(q*Fraction(3, 4)):.1%}、343 の分だけ数えると {float(q*(1-Fraction(343, 972)/4)):.1%}")
print(f"   比べる相手：物質のうちバリオン {0.02237/(0.02237+0.1200):.1%}（Planck 2018）")
check("段 6 の F 1 本は、初めの 1/1024", Fraction(1, 4)**5 == Fraction(1, 1024))

check("27 + 64 + 125 = 216", 3**3+4**3+5**3 == 6**3)
hits = [n for n in range(1, 100000) if n**3+(n+1)**3+(n+2)**3 == (n+3)**3]
check("続く 3 つの立方体の和が次の立方体になるのは 3,4,5,6 だけ（10 万まで。式は (n-3)(n^2+3n+3)=0）", hits == [3])
check("段 5 は 26 足りず、段 7 は 62 余る", 125-(8+27+64) == 26 and 64+125+216-343 == 62)
check("125 を隅に置いた残りは厚さ 1 の 3 面で 91 = 27 + 64", 36+30+25 == 91 == 27+64)

kind = [sum(abs(c) for c in v) for v in product((-1, 0, 1), repeat=3)]
count = [kind.count(k) for k in range(4)]
check("27 = 中心 1 + 面 6 + 辺 12 + 角 8", count == [1, 6, 12, 8])
check("面 6 + 辺 12 = 段 3 の粒子 18、中心 1 + 角 8 = 段 3 の境界 9", 6+12 == 18 and 1+8 == 9)
check("1 + 8 を別に足すと 216 より 9 多い", sum(n**3 for n in range(1, 6))-216 == 9)
