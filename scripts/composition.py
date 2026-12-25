"""노동범죄를 뺀 경우와 포함한 경우의 인구 10만 명당 발생 건수를 비교한다."""
from matplotlib.figure import Figure
from maps import aggregate, ALL, ROOT, INK, SUB, TEAL, GRAY, korean_fonts


def components(table):
    row = table.sum()
    out = table.loc[["통영시", "고성군"]].copy()
    out.loc["경남 전체"] = row
    rates = out.div(out.인구, axis=0) * 100_000
    rates["노동범죄 제외"] = rates[ALL] - rates.노동범죄
    assert out.노동범죄.iloc[:2].sum() == 1379 and row.노동범죄 == 1404
    return rates


def draw(table):
    rates = components(table)
    fig = Figure(figsize=(12, 4.65), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(465, 0))
    ax.set_axis_off()
    fonts = korean_fonts()

    def text(x, y, label, size=20, color=INK, bold=False, align="left"):
        ax.text(x, y, label, color=color, fontproperties=fonts[int(bold)],
                fontsize=.72*size, va="center", ha=align)

    text(38, 46, "노동범죄 포함 여부에 따른 발생률 차이", 32, bold=True)
    text(1162, 49, "2023년  ·  인구 10만 명당 건수", 19, GRAY, True, "right")
    for x, heading in [(942, "노동범죄 제외"), (1150, "전체 범죄")]:
        text(x, 114, heading, 20, SUB, True, "right")
    ax.hlines(136, 38, 1162, color="#C0CCD3", lw=.9)
    for i, (name, row) in enumerate(rates.iterrows()):
        y = 186+76*i
        x = 183 + row["노동범죄 제외"] / 6000 * 575
        x2 = 183 + row[ALL] / 6000 * 575
        text(38, y, name, 23, bold=True)
        ax.barh(y, x-183, left=183, height=28, color="#CCE4E2", ec="#658F92", lw=.6)
        ax.barh(y, x2-x, left=x, height=28, color=TEAL, ec="white", lw=.34, hatch="////")
        text(942, y, f"{row['노동범죄 제외']:,.1f}", 24, SUB, False, "right")
        text(1150, y, f"{row[ALL]:,.1f}", 24, TEAL, True, "right")
    for x, v in [(183, 0), (470.5, 3000), (758, 6000)]:
        ax.vlines(x, 155, 370, color="#D0DBE1", lw=.72, ls="--", zorder=0)
        text(x, 114, f"{v:,}", 17.5, GRAY, align="center")
    ax.hlines(387, 38, 1162, color="#C0CCD3", lw=.9)
    text(38, 426, "빗금은 노동범죄에 해당한다. 두 값 모두 같은 지역의 연말 주민등록인구를 기준으로 계산했다.", 18, GRAY)
    return fig


if __name__ == "__main__":
    draw(aggregate()["gn"]).savefig(ROOT / "figures/labor_comparison.png", dpi=180)
