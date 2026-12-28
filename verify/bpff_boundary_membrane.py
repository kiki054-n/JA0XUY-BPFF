"""2026-12-28：境界 NN を「U の N」と「M の N」の二枚の膜として計算する（H8 の追記）。

波が、点の質量をもつ膜を通る時の反射 r と透過 t。x＝膜の動きにくさ（角振動数×質量÷媒質の抵抗）。
確かめるのは計算だけで、TTT の N がこの膜にあたるかどうかは確かめていない。標準ライブラリだけで動く。
"""
from cmath import cos, sin
from math import acos, degrees, isclose, pi, sqrt

ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


def mul(a, b):
    return (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3],
            a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3])


def membrane(x):
    return (1, 0, 1j * x, 1)


def space(k):
    return (cos(k), 1j * sin(k), 1j * sin(k), cos(k))


def scatter(layers):
    m = (1, 0, 0, 1)
    for q in layers:
        m = mul(q, m)
    a, b, c, d = m
    r = ((a + b) - (c + d)) / ((c - d) - (a - b))
    return r, (a - b) * r + (a + b)


def nn(xu, xm, gap=0.0):
    """U から見た (r, t) と M から見た (r, t)"""
    f = [membrane(xu), space(gap), membrane(xm)]
    return scatter(f), scatter(f[::-1])


def best(xu, xm):
    """間の開き方を変えた時に通る最大の割合"""
    f = lambda g: abs(nn(xu, xm, g)[0][1]) ** 2
    lo, w, n = 0.0, pi, 2000
    for _ in range(4):
        m = max((lo + w * i / n for i in range(n + 1)), key=f)
        lo, w = m - 2 * w / n, 4 * w / n
    return f(m)


for xu, xm, g in ((.5, .5, 0), (.2, .8, 0), (5, 1, 0), (2, 1, .7), (10, .1, 1.3)):
    (ru, tu), (rm, tm) = nn(xu, xm, g)
    check(f"N_U={xu} N_M={xm} 開き={g}：反射＋透過＝1、U→M と M→U が同じ、|反射の積−透過の積|＝1",
          isclose(abs(ru) ** 2 + abs(tu) ** 2, 1) and isclose(abs(tu), abs(tm)) and isclose(abs(ru * rm - tu * tm), 1))
r, t = scatter([membrane(.7)])
check("一枚の膜は両側へ同じ大きさの波を出す（1＋r＝t）", abs(1 + r - t) < 1e-12)
check("動かない膜は r＝−1、t＝0", abs(scatter([membrane(1e9)])[0] + 1) < 1e-6)
check("閉じた二枚は合計の動きにくさだけで決まる（.5＋.5 と .2＋.8 が同じ）", abs(nn(.5, .5)[0][0] - nn(.2, .8)[0][0]) < 1e-12)
for xu, xm in ((5, 5), (5, 4), (5, 1), (10, .1)):
    r1, r2 = xu ** 2 / (4 + xu ** 2), xm ** 2 / (4 + xm ** 2)
    th = (1 - r1) * (1 - r2) / (1 - sqrt(r1 * r2)) ** 2
    b, c = best(xu, xm), abs(nn(xu, xm)[0][1]) ** 2
    check(f"N_U={xu} N_M={xm}：閉じて {c:.1%}、開いて最大 {b:.1%}", isclose(b, th, rel_tol=1e-4))
rows = [(2 * 3 ** (s - 1), s ** 3) for s in range(1, 7)]
check("粒子 2×3^(段−1) を段1に戻すと、1 マスに 2 粒子", rows[0] == (2, 1))

# 4つの F を正四面体の4方向に置く
F = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
add = lambda *v: tuple(map(sum, zip(*v)))
dot = lambda p, q: sum(a * b for a, b in zip(p, q))
neg = lambda p: tuple(-a for a in p)
check("4本の総和は 0", add(*F) == (0, 0, 0))
check("1＋3：1本は残り3本の和と逆", all(add(*(g for g in F if g != f)) == neg(f) for f in F))
axes = [add(F[0], F[i]) for i in (1, 2, 3)]
check("2＋2：2本の和は残り2本の和と逆（3通り）",
      all(add(*(F[j] for j in (1, 2, 3) if j != i)) == neg(axes[i - 1]) for i in (1, 2, 3)))
check(f"2＋2 の3方向 {axes} は互いに直角", all(dot(axes[i], axes[j]) == 0 for i in range(3) for j in range(i)))
check(f"F どうしの角度は {degrees(acos(-1 / 3)):.1f} 度で、直角ではない",
      all(isclose(dot(F[i], F[j]) / 3, -1 / 3) for i in range(4) for j in range(i)))
check("立方体の8頂点は F と −F の正四面体2つ", len(set(F) | {neg(f) for f in F}) == 8)
print("すべて PASS" if ok else "FAIL あり")
raise SystemExit(not ok)
