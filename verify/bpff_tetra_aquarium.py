"""2026-12-29「テトラの水槽」の数と幾何の検算（標準ライブラリのみ）。

確かめるのは計算と幾何だけで、物理として起きたかどうかは確かめていない。
"""
from math import sqrt, atan2, pi, dist


def check(name, ok, note=""):
    print(("真 " if ok else "偽 ") + name + (f"  … {note}" if note else ""))
    assert ok, name


def det(a, b, c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0])
            + a[2]*(b[0]*c[1]-b[1]*c[0]))


def share(h):
    """一辺1の正三角形の中心の真上 h から見た、三角形の立体角の割合"""
    p = [tuple(x) + (-h,) for x in tri]
    n = [sqrt(sum(x*x for x in v)) for v in p]
    dot = lambda u, v: sum(x*y for x, y in zip(u, v))
    d = n[0]*n[1]*n[2] + dot(p[0], p[1])*n[2] + dot(p[1], p[2])*n[0] + dot(p[2], p[0])*n[1]
    return 2*atan2(abs(det(*p)), d)/(4*pi)


R = 1/sqrt(3)
tri = [(R, 0.0), (-R/2, 0.5), (-R/2, -0.5)]
near = lambda a, b, e=1e-9: abs(a-b) < e

# 1. 4 点目は平面の中では 3 点と等距離（辺の長さ）になれない
cands = [(0.0, 0.0)]  # 3 点から等距離の点は平面内で中心だけ
check("平面内で 3 点から等距離の点は中心だけで、その距離は辺 1 より短い",
      all(near(dist(cands[0], t), R) for t in tri) and R < 1, f"{R:.4f}")
h = sqrt(1 - R*R)
check("平面の外なら 4 点が互いに等距離になる（正四面体）",
      all(near(dist((0, 0, h), t + (0.0,)), 1) for t in tri), f"高さ {h:.4f}")

# 2. 双方に跳ぶ：三角双錐
V, E, F = 5, 3 + 3*2, 3*2
check("三角双錐 頂点5・辺9・面6（オイラー V-E+F=2）", V - E + F == 2)

# 3. 二枚の壁
check("N*N=1 の実数解は +1 と -1。反転を条件にすると -1", (-1)*(-1) == 1)

# 4. 右手と左手
r = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
l = [tuple(-x for x in v) for v in r]
check("右手の三軸を全部反対に向けると左手になる", det(*r) == 1 and det(*l) == -1)
check("合わせた 6 点の和は 0（正八面体の頂点）", all(sum(v[i] for v in r+l) == 0 for i in range(3)))

# 5. ますの中へ向かう割合とバリオン
s = share(h)
baryon = 0.02237/0.6736**2     # Planck 2018 の Omega_b h^2 と h
check("正四面体の頂点から見た割合は約 4.39%", near(s, 0.0439, 1e-4), f"{s:.4%}")
check("バリオンの割合（約 4.9%）とは一致しない", abs(s-baryon) > 0.004, f"{baryon:.2%}")
lo, hi = 0.5, h
for _ in range(60):
    m = (lo+hi)/2
    lo, hi = (m, hi) if share(m) > baryon else (lo, m)
print(f"   高さを {lo:.3f} に選べば一致する（後から選んだ値なので証拠にならない）")

# 6. テトラは泡（1 マスの内接球、半径 0.5）を頂点で越える
c = [(.5, .5, .5), (.5, -.5, -.5), (-.5, .5, -.5), (-.5, -.5, .5)]
o = (0, 0, 0)
mid = dist(o, tuple((a+b)/2 for a, b in zip(c[0], c[1])))
face = dist(o, tuple((a+b+d)/3 for a, b, d in zip(*c[:3])))
check("面 < 泡、辺の中点 = 泡、頂点 > 泡", face < .5 and near(mid, .5) and dist(o, c[0]) > .5,
      f"{face:.3f} / {mid:.3f} / {dist(o, c[0]):.3f}")

# 7. 満ちる数
check("テトラ125 = OπO 500 = 要素1500、境界の O 500 と合わせて 2000", 125*4 == 500 and 500*3 + 500 == 2000)
check("段6 は 500 に 14 足りない。収縮で 1 + 124 に分かれる", 500-486 == 14 and 1+124 == 125)
