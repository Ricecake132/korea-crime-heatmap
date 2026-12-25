"""2023년 경남의 범죄 발생 건수와 인구 10만 명당 발생 건수를 나란히 비교한다."""
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from maps import aggregate, ROOT, ALL
from regional_profile import korean_fonts


def draw():
    table = aggregate()["gn"]
    cases = table[ALL]
    rates = 100_000 * cases / table.인구
    fig = Figure(figsize=(12, 5.25), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(525, 0))
    ax.set_axis_off()
    ko = korean_fonts()
    num = FontProperties(family="DejaVu Sans", weight="bold")
    navy, teal, ink, muted = "#213E63", "#176C70", "#142D46", "#405B70"

    def label(x, y, s, size, color=ink, bold=False, align="left", value=False):
        ax.text(x, y, s, fontsize=size*.72, ha=align, va="center", color=color,
                fontproperties=num if value else ko[int(bold)], zorder=4)

    label(30, 41, "경남 범죄 발생 건수와 발생률 상위 5개 시·군", 35, bold=True)
    label(1170, 42, "2023년", 22, muted, True, "right")
    ax.hlines(83, 30, 1170, color=ink, lw=1.5)
    ax.vlines(600, 106, 440, color="#BDC9D3", lw=1)
    for x, series, caption, upper, color, spec in [
            (30, cases, "발생 건수", 30_000, navy, ",.0f"),
            (634, rates, "인구 10만 명당 발생 건수", 6_000, teal, ",.1f")]:
        label(x, 121, caption, 26, color, True)
        label(x+535, 121, "단위  건", 18.5, muted, align="right")
        ax.hlines(155, x, x+535, color="#AEC0CB", lw=.9)
        for i, (place, v) in enumerate(series.nlargest(5).items()):
            y = 188+56*i
            label(x, y, place, 23, ink, True)
            ax.barh(y, 333*v/upper, left=x+90, height=35, color=color, lw=0)
            label(x+535, y, format(v, spec), 24, color, True, "right", True)
    ax.hlines(460, 30, 1170, color="#AEC0CB", lw=.9)
    label(30, 491, "두 순위에 모두 든 곳은 김해시, 거제시, 진주시다.", 18, muted)
    label(1170, 491, "자료  경찰청 범죄 발생 지역별 통계 · 행정안전부 주민등록인구", 18, muted, align="right")
    return fig


if __name__ == "__main__":
    (ROOT / "figures").mkdir(exist_ok=True)
    draw().savefig(ROOT / "figures/overview.png", dpi=190)
