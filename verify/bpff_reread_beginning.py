"""2026-12-28：logs/2026-12-28.md と genesis/index.html の数の検算。

確かめるのは計算だけで、物理として起きているかどうかは確かめていない。
標準ライブラリだけで動く。原子質量は AME2020（u、丸めた値）。
"""
import itertools
import math

ok = True
U = 931.494  # MeV/u


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


# 1. 箱の中の数（段6まで。次の発生 343 は本人の記述 2026-12-27）
print("段 粒子 マス 密度 要素")
rows = {s: (2 * 3 ** (s - 1), s ** 3) for s in range(2, 7)}
for s, (n, v) in rows.items():
    print(s, n, v, f"{n / v:.2f}", 4 * n)
check("粒子 6,18,54,162,486", [r[0] for r in rows.values()] == [6, 18, 54, 162, 486])
check("段5 で初めて密度が 1 を超える", rows[4][0] < rows[4][1] and rows[5][0] > rows[5][1])
check("次の発生 343 を足すと 829（3倍の 1458 にはならない）", 486 + 343 == 829 != 486 * 3)
check("箱の一辺は段2から段4で 2 倍（e^60 倍には届かない）", 4 / 2 == 2)

# 2. マスごとの核融合の収支（原子の質量）
H, D, HE4 = 1.00782503, 2.01410178, 4.00260325
e42, e21 = (4 * H - 2 * D) * U, (2 * D - HE4) * U
check(f"4マス→2マス {e42:.2f}、2マス→1マス {e21:.2f}、計 {e42 + e21:.2f} MeV",
      abs(e42 - 2.88) < .01 and abs(e21 - 23.85) < .01)
q_u = (235.04393 + 1.00866 - 140.91441 - 91.92616 - 3 * 1.00866) * U
q_fe = (55.93494 - 2 * 27.98191) * U
check(f"U235＋n→Ba141＋Kr92＋3n {q_u:.0f} MeV、Fe56→2 Al28 {q_fe:.0f} MeV", 172 < q_u < 175 and -28 < q_fe < -26)

# 3. つなぐ格子線1本あたりの結合エネルギー
for name, lines, be in (("重水素", 1, 2.224), ("三重水素", 3, 8.482), ("ヘリウム4", 6, 28.296)):
    print(f"  {name} {be / lines:.2f} MeV/本")
check("1本あたりは一定ではない", 28.296 / 6 > 2 * 2.224)

# 4. 7立体の格子線（どの線も強さ 1）
g = (1 + 5 ** .5) / 2


def cyc(l):
    return [v[k:] + v[:k] for v in l for k in range(3)]


def bipyramid(n):
    r = 1 / (2 * math.sin(math.pi / n))
    h = math.sqrt(1 - r * r)
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0) for k in range(n)] + [(0, 0, h), (0, 0, -h)]


cube = list(itertools.product((1, -1), repeat=3))
pm = list(itertools.product((1, -1), repeat=2))
solids = {
    "正四面体": ([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], 6),
    "三角双錐": (bipyramid(3), 9), "正八面体": (bipyramid(4), 12), "五角双錐": (bipyramid(5), 15),
    "立方体": (cube, 12),
    "正二十面体": (cyc([(0, a, b * g) for a, b in pm]), 30),
    "正十二面体": (cube + cyc([(0, a / g, b * g) for a, b in pm]), 30),
}
for name, (v, edges) in solids.items():
    e = min(math.dist(p, q) for p, q in itertools.combinations(v, 2))
    F = [[sum((q[k] - p[k]) / e for q in v if p != q and abs(math.dist(p, q) - e) < 1e-6) for k in range(3)] for p in v]
    n = sum(abs(math.dist(p, q) - e) < 1e-6 for p, q in itertools.combinations(v, 2))
    inward = sorted({round(math.hypot(*f), 3) for f in F})
    check(f"{name} 格子線 {n}、総和 0、頂点に集まる力 {inward}", n == edges and all(abs(sum(f[k] for f in F)) < 1e-9 for k in range(3)))

# 5. 反転：球面 → 平面 → 球面（NN = 1）
def inv(p):
    d = sum(x * x for x in p)
    return tuple(x / d for x in p)


pts = [(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a) + 1) for a in (.4, 1.1, 2.0) for b in (0, 1, 4)]
check("球面は反転で平面 z=1/2 になり、二度で戻る",
      all(abs(inv(p)[2] - .5) < 1e-12 for p in pts) and all(math.dist(inv(inv(p)), p) < 1e-12 for p in pts))

# 6. 親のブラックホールと宇宙の核子の数
n_star = 2.78e30 / 1.6749e-27
check(f"1.4 太陽質量の核子 {n_star:.2e}、宇宙 約1e80 と {80 - math.log10(n_star):.0f} 桁の差", 22 < 80 - math.log10(n_star) < 24)

print("すべて PASS" if ok else "FAIL あり")
raise SystemExit(not ok)
