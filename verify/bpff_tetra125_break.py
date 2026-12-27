"""2026-12-27：テトラ OπO 125 で境界を破るまでの検算（logs/2026-12-27.md）。

確かめるのは数と幾何だけで、物理として起きているかどうかは確かめていない。
標準ライブラリだけで動く。
"""
import itertools
import math

ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


# ---------- 1. 段ごとの数 ----------
print("段 マス OOπO 境界で作る 境界の合計(1を含む)")
n, btotal = 2, 1
rows = {}
for stage in range(2, 8):
    made = n            # 境界で作る数 ＝ 前の段の OOπO の数
    n = n + 2 * n       # 元の 1 ＋ 発生 2
    btotal += made
    rows[stage] = (stage ** 3, n, made, btotal)
    print(stage, *rows[stage])
check("OOπO は 6, 18, 54, 162, 486, 1458", [rows[s][1] for s in range(2, 8)] == [6, 18, 54, 162, 486, 1458])
check("境界で作る数は 2, 6, 18, 54, 162", [rows[s][2] for s in range(2, 7)] == [2, 6, 18, 54, 162])
check("境界の合計は中の半分。486 の段で 243", all(r[3] * 2 == r[1] for r in rows.values()) and rows[6][3] == 243)
check("段2〜4 はマスに収まり、段5 で初めて数が超える", all(rows[s][1] < rows[s][0] for s in (2, 3, 4)) and rows[5][1] > 125)

# ---------- 2. 要素の数 ----------
check("OOπO 500 = 2000 要素 = テトラ125個の 1500 ＋ O 500", 500 * 4 == 2000 == 125 * 4 * 3 + 500)
check("486/4 = 121.5、(125-121.5)×4 = 14 = 500-486", (125 - 486 / 4) * 4 == 14 == 500 - 486)
born = 1458 - 486
check("7段目の発生 972 = 中へ 14 ＋ 外へ 958", born == 972 == 14 + 958)
check("外へ出る 958 は 3832 要素で 2000 を超える", 958 * 4 == 3832 > 2000)
check("12-26 の 329 は 1316 要素で 2000 を超えない", 329 * 4 == 1316 < 2000)
# 追記（12:49）：上の 972・958 は Claude の読み。本人の記述では発生数 343、外へ 329。
check("7段目の発生 343 = 7³ = 中へ 14 ＋ 外へ 329", 7 ** 3 == 343 == 14 + 329)
check("全体 486+343 = 829 個は 3316 要素で 2000 を超える", (486 + 343) * 4 == 3316 > 2000)
check("収縮で空くマス 125-1 = 124", 125 - 1 == 124)
check("箱は 1, 4, 16, 64 まで 125 に収まり 256 で超える", 4 ** 3 < 125 < 4 ** 4)

# ---------- 3. 1マスの中のテトラと内接球 ----------
V = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]   # 一辺2の立方体。球の半径は1


def norm(v):
    return math.sqrt(sum(x * x for x in v))


edge_mid = [tuple((a + b) / 2 for a, b in zip(p, q)) for p, q in itertools.combinations(V, 2)]
face_c = [tuple(sum(c) / 3 for c in zip(*t)) for t in itertools.combinations(V, 3)]
check("頂点4つは球の外（一辺1なら 0.866 > 0.5）", all(norm(v) / 2 > 0.5 for v in V))
check("格子線6本の中点は球にちょうど接する（0.5）", len(edge_mid) == 6 and all(abs(norm(m) / 2 - 0.5) < 1e-12 for m in edge_mid))
check("面4つの中心は球の内側（0.289）", all(abs(norm(f) / 2 - 0.288675) < 1e-6 for f in face_c))

# ---------- 4. 総和0と、1本の反転 ----------
u = [tuple(x / math.sqrt(3) for x in v) for v in V]
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
check("4本の総和は0", all(abs(sum(c)) < 1e-12 for c in zip(*u)))
flip = tuple(-x for x in u[0])
check("1本だけ反転すると総和は0でない", norm([sum(c) for c in zip(flip, *u[1:])]) > 1)
need = tuple(-(a + b) for a, b in zip(flip, u[1]))
check("総和0だけなら、2本を変えて戻す解もある（すべては変わらなくてよい）", 0 < norm(need) <= 2)
check("4本の角度（内積 -1/3）も保つなら、残り3本はどれも元のままではいられない",
      all(abs(dot(flip, w) + 1 / 3) > 0.1 for w in u[1:]))

# ---------- 5. 5×5×5 で F の相手を数える ----------
# 置き方：どのマスも、座標の和が偶数の角を4つ使う。F は中心から頂点へ向き、
# 同じ頂点を挟んだ向かいのマスの F と対になる。
L = 5
cells = set(itertools.product(range(L), repeat=3))


def partners(cell):
    """その F の先にある向かいのマス（箱の外なら None ＝ M）"""
    out = []
    for d in itertools.product((0, 1), repeat=3):
        if (sum(cell) + sum(d)) % 2 == 0:
            q = tuple(c + (1 if e else -1) for c, e in zip(cell, d))
            out.append(q if q in cells else None)
    return out


allp = [p for c in cells for p in partners(c)]
inside = sum(p is not None for p in allp)
print(f"F {len(allp)} 本：隣が相手 {inside}、M が相手 {len(allp) - inside}")
check("F は 500 本", len(allp) == 500)
check("相手の関係は互いに同じ", all(c in partners(p) for c in cells for p in partners(c) if p))
lost = {c: sum(p is not None for p in partners(c)) for c in cells}
hist = {k: sum(v == k for v in lost.values()) for k in sorted(set(lost.values()))}
print("496 個で1マス空いた時、相手を失う F の数 → そうなる空きマスの数：", hist)
check("相手を失う F が1本もない空き方がある（『閉じるのは 500 だけ』は F の相手だけでは言えない）", hist.get(0, 0) > 0)

# つながり（1本の反転が届く範囲）
seen, groups = set(), []
for c in cells:
    if c in seen:
        continue
    stack, g, to_m = [c], 0, False
    seen.add(c)
    while stack:
        x = stack.pop()
        g += 1
        to_m |= None in partners(x)
        for p in partners(x):
            if p and p not in seen:
                seen.add(p)
                stack.append(p)
    groups.append((g, to_m))
print("F の対でつながるまとまりの大きさ：", sorted((g for g, _ in groups), reverse=True))
check("F の対だけでは 125 は一つにつながらず、12 のまとまりに分かれる", len(groups) == 12)
check("ただし、どのまとまりにも M が相手の F がある", all(m for _, m in groups))


def corners(cell):
    return [tuple(c + e for c, e in zip(cell, d)) for d in itertools.product((0, 1), repeat=3)
            if (sum(cell) + sum(d)) % 2 == 0]


at = {}
for c in cells:
    for k in corners(c):
        at.setdefault(k, []).append(c)
start = (0, 0, 0)
reach, stack = {start}, [start]
while stack:
    for k in corners(stack.pop()):
        for c in at[k]:
            if c not in reach:
                reach.add(c)
                stack.append(c)
check("同じ頂点を使うテトラどうしがつながるなら、125 すべてが一つになる", len(reach) == 125)

# ---------- 6. 添付の文書の 123 ----------
check("8+27+64+24 = 123、3×9×4+15 = 123（足し算としては正しい）", 8 + 27 + 64 + 24 == 123 == 3 * 9 * 4 + 15)
obs = 1.13e-123    # references/equations.md
print(f"観測の指数 {math.log10(obs):.2f}、換算プランク密度では {math.log10(obs * (8 * math.pi) ** 2):.2f}")
print(f"99マスで届く倍率 1/{(1 / obs) ** (1 / 99):.2f}、17^99 = 10^{99 * math.log10(17):.1f}")
check("段2〜4 の3回で境界へ行く割合は 1/64", (1 / 4) ** 3 == 1 / 64)

print("\n全項目 PASS" if ok else "\nFAIL あり")
raise SystemExit(0 if ok else 1)
