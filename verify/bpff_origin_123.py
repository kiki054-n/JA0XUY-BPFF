"""2026-12-27：10⁻¹²³ の 123 はどこから来るか（logs/2026-12-27-origin-of-123.md）。

L は観測した宇宙の年齢から入れている。123 を理論だけで出す計算ではない。
標準ライブラリだけで動く。
"""
import math

ok = True
l10 = math.log10


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


# ---------- 定数（Planck 2018、CODATA） ----------
t_P = 5.391247e-44                       # s
year = 365.25 * 86400
t0 = 13.797e9 * year                     # s
H0 = 67.4e3 / 3.0856775814913673e22      # 1/s
OL, OL_err = 0.6847, 0.0073
obs = 3 * OL / (8 * math.pi) * (H0 * t_P) ** 2   # ρ_Λ/ρ_P

# ---------- 1. 123 は L² の大きさ ----------
L = t0 / t_P
print(f"L = {L:.3e}（年齢 ÷ プランク時間）、L² の指数 {2 * l10(L):.2f}、6L² の指数 {l10(6 * L * L):.2f}")
print(f"観測の指数 {l10(obs):.2f}")
rows = {"1/(6L²)": 1 / (6 * L * L), "34/(6L²)": 34 / (6 * L * L), "500/(6L²)": 500 / (6 * L * L),
        "1/(500L²)": 1 / (500 * L * L), "1/(125L²)": 1 / (125 * L * L), "1/(14L²)": 1 / (14 * L * L)}
for k, v in rows.items():
    print(f"  {k:10s} 指数 {l10(v):8.2f}  観測の {v / obs:.3g} 倍")
check("1/(6L²) は観測と桁が合う（2〜3倍）", 2 < rows["1/(6L²)"] / obs < 3)
check("1/(14L²) は観測と 4% 以内", abs(rows["1/(14L²)"] / obs - 1) < 0.04)
check("34・500・125 を使う式は合わない（5倍以上ずれる）",
      all(abs(l10(rows[k] / obs)) > l10(5) for k in ("34/(6L²)", "500/(6L²)", "1/(500L²)", "1/(125L²)")))

# ---------- 2. 1/(14L²) を割合 Ω_Λ に直す ----------


def H0t0(o):
    """平坦・物質＋Λ の H0×年齢"""
    return 2 / (3 * math.sqrt(o)) * math.asinh(math.sqrt(o / (1 - o)))


def omega(ht, k=14):
    return 8 * math.pi / (3 * k * ht * ht)


a, b = 0.5, 0.9
for _ in range(80):
    m = (a + b) / 2
    a, b = (m, b) if m < omega(H0t0(m)) else (a, m)
print(f"Ω_Λ = {a:.3f}、Planck {OL}±{OL_err}、差は誤差の {(OL - a) / OL_err:.1f} 倍")
check("今の Ω_Λ とは誤差の 2 倍以内", abs(OL - a) < 2 * OL_err)

# ---------- 3. 昔も同じ式だったとすると ----------
mat, rad = omega(2 / 3), omega(1 / 2)
print(f"昔も 1/(14L²) なら：物質の時代の割合 {mat:.2f}、放射の時代 {rad:.2f}")
check("どちらも 1 を超えるので、昔から同じ式だったとは言えない", mat > 1 and rad > 1)

# ---------- 4. 小さな数の比の偶然 ----------
S = [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 14, 17, 18, 27, 34, 37, 54, 64, 125]
need = 1 / (obs * 6 * L * L)
tol = abs(14 / 6 / need - 1)
near = sorted({round(p / q, 4) for p in S for q in S if abs(p / q / need - 1) <= tol + 1e-12})
print(f"要る倍率 {need:.3f}、14/6 と同じかそれ以上に近い比：{near}")
check("14/6 のほかにも同じくらい近い比がある", len(near) > 1)

# ---------- 5. 境界へ行く数 ----------
check("親 54：中 162 ＋ 境界 54 ＝ 216、親 500：中 1500 ＋ 境界 500 ＝ 2000",
      54 * 3 + 54 == 216 and 500 * 3 + 500 == 2000)
check("2×3ⁿ は 4 で割るといつも 2 余る。500 で初めて余りが消える",
      all(2 * 3 ** n % 4 == 2 for n in range(1, 40)) and 500 % 4 == 0)
check("不足の 14：OOπO で 56 要素 ＝ テトラへ 42 ＋ 境界の O へ 14", 14 * 4 == 14 * 3 + 14 == 56)
boxes = 6 * L * L / 500
print(f"500 ずつで境界 6L² を覆うのに要る箱 {boxes:.1e} 個（観測できる陽子・中性子は約 1e80 個）")
check("粒子になった箱の 500 だけでは境界を覆えない", boxes > 1e100)

print("\n全項目 PASS" if ok else "\nFAIL あり")
raise SystemExit(0 if ok else 1)
