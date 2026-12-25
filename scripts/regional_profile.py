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
    """시·군과 경남 전체를 같은 눈금에 놓고 절도 비중을 비교한다."""
    width, height = 1160, 1160
    fig = Figure(figsize=(width/100, height/100), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()
    korean = korean_fonts()
    numbers = [FontProperties(family="DejaVu Sans", weight=w) for w in ("normal", "bold")]
    ink, teal, gold = "#142D46", "#176C70", "#E8AF36"

    def label(x, y, value, size, color=ink, bold=False, align="left", numeric=False):
        font = (numbers if numeric else korean)[int(bold)]
        ax.text(x, y, value, ha=align, va="center", color=color,
                fontproperties=font, fontsize=size*.72, zorder=5)

    # 도 전체는 시·군별 비중의 단순 평균이 아니라 18개 시·군의 합계로 계산한다.
    series = table.copy()
    series.loc["경남 전체"] = [table.theft.sum(), table.total.sum(), reference]
    series = series.sort_values("share", ascending=False)
    top, step = 180, 47
    bottom = top + len(series)*step
    left, right = 32, width-32
    x0, x1 = 169, 799

    label(left, 44, "경남 시·군별 절도 비중", 39, bold=True)
    label(right, 46, "2023년", 22, SLATE, True, "right")
    label(left, 96, "각 시·군에서 발생한 범죄 중 절도가 차지한 비율", 23, SLATE)
    ax.barh(96, 32, left=right-207, height=20, color=gold, lw=0)
    label(right, 96, f"경남 전체  {reference:.1f}%", 22, ink, True, "right")
    ax.hlines(131, left, right, colors=ink, lw=1.55)
    ax.hlines([top, bottom], left, right, colors="#8FA4B1", lw=.95)
    label(left+4, 155, "시·군", 21, SLATE, True)
    for x, heading in [(952, "절도(건)"), (right-4, "전체 범죄(건)")]:
        label(x, 155, heading, 20, SLATE, True, "right")
    for tick in range(0, 31, 5):
        x = x0 + (x1-x0)*tick/30
        label(x, 155, f"{tick}%", 18, SLATE, align="center", numeric=True)
        ax.vlines(x, top, bottom, colors=GRID, lw=.9, zorder=1)

    for i, (city, theft, total, share) in enumerate(series.itertuples()):
        y = top + (i+.5)*step
        province = city == "경남 전체"
        if province:
            ax.axhspan(y-step/2, y+step/2, xmin=left/width, xmax=right/width,
                       color="#FFF3D9", lw=0, zorder=0)
        if i and not province:
            ax.hlines(y-step/2, left, right, color="#E3E9EC", lw=.55, zorder=.5)
        bar = (x1-x0)*share/30
        ax.barh(y, bar, left=x0, height=31, color=gold if province else teal,
                edgecolor="none", zorder=3)
        label(left+4, y, city, 23, ink, True)
        label(x0+bar+12, y, f"{share:.1f}%", 22, ink, True, numeric=True)
        label(952, y, f"{theft:,.0f}", 22, ink, True, "right", True)
        label(right-4, y, f"{total:,.0f}", 22, ink, province, "right", True)

    label(left, bottom+38, "절도 비중 = 절도 건수 ÷ 해당 지역의 전체 범죄 건수 × 100", 18.5, SLATE)
    label(right, bottom+38, "자료  경찰청 「범죄 발생 지역별 통계」", 18.5, SLATE, align="right")
    return fig


if __name__ == "__main__":
    chart = draw(*regional_data())
    output = ROOT / "figures" / "regional_profile.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    chart.savefig(output, dpi=200, facecolor="white")
