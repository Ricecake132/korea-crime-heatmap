"""2023년 경남 18개 시·군의 절도 발생 건수와 비중을 비교한다."""

from importlib.util import find_spec
from pathlib import Path

import pandas as pd
from matplotlib import font_manager
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).resolve().parents[1]
NAVY, TEAL, RUST = "#142F49", "#047F78", "#BA512E"
SLATE, GRID = "#526980", "#DBE4E9"


def korean_fonts():
    names = {f.name for f in font_manager.fontManager.ttflist}
    for family in ("Noto Sans CJK KR", "Noto Sans CJK JP", "Malgun Gothic",
                   "NanumGothic", "NanumBarunGothic", "AppleGothic"):
        if family in names:
            return [FontProperties(family=[family], weight=w) for w in ("normal", "bold")]
    spec = find_spec("koreanize_matplotlib")
    if spec and spec.origin:
        path = next(Path(spec.origin).parent.rglob("NanumBarunGothic.ttf"), None)
        if path:
            return [FontProperties(fname=path)] * 2
    raise RuntimeError("한글 글꼴을 설치하거나 pip install koreanize-matplotlib 을 실행하세요.")


def regional_data():
    data = pd.read_csv(ROOT / "data" / "crime_2023.csv", encoding="utf-8-sig")
    rows = data[(data["시도"] == "경남") & (data["연도"] == 2023)]
    counts = rows.pivot(index="지역명", columns="범죄중분류", values="발생건수")
    if counts.shape != (18, 38) or counts.isna().any().any() or (counts < 0).any().any():
        raise ValueError("경남 18개 시·군의 38개 범죄 중분류를 모두 확인하세요.")

    # 경남 비중의 분모는 18개 시·군에서 발생한 전체 범죄 건수다.
    table = pd.DataFrame({"theft": counts["절도범죄"], "total": counts.sum(axis=1)})
    if (table.total <= 0).any():
        raise ValueError("전체 발생 건수가 0인 지역의 비중은 계산할 수 없습니다.")
    table["share"] = 100 * table.theft / table.total
    reference = 100 * table.theft.sum() / table.total.sum()
    return table.sort_values("share", ascending=False), reference


def draw(table, reference):
    width, height = 1060, 1030
    fig = Figure(figsize=(width / 100, height / 100), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()
    korean = korean_fonts()
    numbers = [FontProperties(family="DejaVu Sans", weight=w) for w in ("normal", "bold")]

    def label(x, y, value, size, color=NAVY, bold=False, align="left", numeric=False):
        font = (numbers if numeric else korean)[int(bold)]
        ax.text(x, y, value, ha=align, va="center", color=color,
                fontproperties=font, fontsize=size * .72, zorder=5)

    left, right = 38, width - 38
    x0, x1 = 151, 624
    cols = (751, 878, right)
    top, spacing = 190, 40
    bottom = top + spacing * len(table)

    def pos(share):
        return x0 + (x1 - x0) * share / 30

    label(left, 42, "경남 시·군별 절도범죄 비중", 35, bold=True)
    label(right, 44, "2023년", 21, SLATE, True, "right")
    leaders = "와 ".join(table.index[table.share > reference])
    label(left, 93, f"경남 전체 비중({reference:.1f}%)을 웃돈 곳은 {leaders}다.", 21, SLATE)
    ax.hlines([130, bottom], left, right, colors=NAVY, lw=1.15)
    ax.hlines(top, left, right, colors=GRID, lw=.9)
    label(left, 159, "시·군", 18, SLATE, True)
    for x, heading in zip(cols, ("절도 비중", "절도(건)", "전체(건)")):
        label(x, 159, heading, 18, SLATE, True, "right")
    for tick in (0, 10, 20, 30):
        label(pos(tick), 159, f"{tick}%", 17, SLATE, align="center", numeric=True)
        ax.vlines(pos(tick), top, bottom, colors=GRID, lw=.7, zorder=1)
    label(pos(reference), 159, f"경남 {reference:.1f}%", 17, TEAL, True, "center")
    ax.vlines(pos(reference), top, bottom, colors=TEAL,
              linestyles=(0, (3, 2.5)), lw=1.25, zorder=3)

    accent = {"진주시": TEAL, "창원시": RUST}
    for i, (city, theft, total, share) in enumerate(table.itertuples()):
        y = top + (i + .5) * spacing
        color, focus = accent.get(city, NAVY), city in accent
        label(left, y, city, 20, color, focus)
        ax.hlines(y, x0, x1, colors="#ECF0F3", lw=.85, zorder=1)
        ax.hlines(y, x0, pos(share), colors=color if focus else "#AFC2D0",
                  lw=1.7 if focus else 1.15, zorder=2)
        ax.scatter(pos(share), y, color=color, s=108 if focus else 66,
                   edgecolors="white", linewidths=1.1, zorder=4)
        values = (f"{share:.1f}%", f"{theft:,}", f"{total:,}")
        for j, (x, value) in enumerate(zip(cols, values)):
            label(x, y, value, 19, color, focus or j == 0, "right", True)

    label(left, bottom + 29, "경남 전체", 20, TEAL, True)
    aggregate = (f"{reference:.1f}%", f"{table.theft.sum():,}", f"{table.total.sum():,}")
    for x, value in zip(cols, aggregate):
        label(x, bottom + 29, value, 19, TEAL, True, "right", True)
    ax.hlines(bottom + 58, left, right, colors=GRID, lw=.9)
    label(left, bottom + 87, "절도 비중 = 절도 발생 건수 ÷ 전체 38개 중분류 발생 건수 × 100", 16, SLATE)
    label(right, bottom + 87, "자료  경찰청 「범죄 발생 지역별 통계」", 16, SLATE, align="right")
    return fig


if __name__ == "__main__":
    chart = draw(*regional_data())
    output = ROOT / "figures" / "regional_profile.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    chart.savefig(output, dpi=200, facecolor="white")
