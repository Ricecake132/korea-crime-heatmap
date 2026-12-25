"""경남과 나머지 16개 시도의 범죄 구성비를 비교한다. Python 3.10 이상."""

from importlib.util import find_spec
from pathlib import Path

import pandas as pd
from matplotlib import font_manager as fm
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "crime_2023.csv"
OUTPUT = ROOT / "figures" / "compare_regions.png"
NAVY, TEAL, SLATE = "#142F49", "#047F78", "#5F748F"


def korean_fonts():
    """한글 글꼴의 보통체와 굵은체 파일을 찾는다."""
    installed = {font.name for font in fm.fontManager.ttflist}
    for name in ("Noto Sans CJK KR", "Noto Sans CJK JP", "Malgun Gothic",
                 "AppleGothic", "NanumGothic", "NanumBarunGothic"):
        if name in installed:
            return [fm.findfont(fm.FontProperties(family=[name], weight=weight))
                    for weight in ("normal", "bold")]
    package = find_spec("koreanize_matplotlib")
    if package and package.origin:
        regular = next(Path(package.origin).parent.rglob("NanumBarunGothic.ttf"))
        return [regular, regular]
    raise RuntimeError("한글 글꼴이 필요합니다. pip install koreanize-matplotlib 로 설치하세요.")


def compare():
    raw = pd.read_csv(SOURCE, encoding="utf-8-sig")
    domestic = raw.loc[raw["국내외"] == "국내"].copy()
    if (len(domestic) != 230 * 38 or domestic.isna().any().any()
            or not domestic["연도"].eq(2023).all()
            or domestic["시도"].nunique() != 17
            or domestic["범죄중분류"].nunique() != 38
            or domestic.duplicated(["원본지역", "범죄중분류"]).any()
            or not domestic["발생건수"].ge(0).all()):
        raise ValueError("2023년 국내 범죄 통계의 지역과 분류, 발생건수를 확인하세요.")

    # 다른 시도의 비중은 16개 시도의 건수를 먼저 합산해 계산한다.
    domestic["비교집단"] = domestic["시도"].where(domestic["시도"] == "경남", "그 외")
    counts = domestic.groupby(["범죄중분류", "비교집단"])["발생건수"].sum().unstack()
    totals = counts.sum()
    if totals.to_dict() != {"경남": 97000, "그 외": 1421716} or counts.isna().any().any():
        raise ValueError("두 집단의 합계 또는 분류 수가 원본과 다릅니다.")

    # 38개 전체로 분모를 고정한 뒤, 국내 총발생 건수가 많은 순으로 8개를 표시한다.
    shares = 100 * counts.div(totals, axis="columns")
    shares["차이"] = shares["경남"] - shares["그 외"]
    return shares.loc[counts.sum(axis=1).nlargest(8).index], totals


def draw(shares, totals):
    """한 범죄 유형에 두 막대를 배치하고 오른쪽에 %포인트 차이를 표시한다."""
    fonts = korean_fonts()
    width, height = 1220, 816
    fig = Figure(figsize=(width/100, height/100), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()
    ink, teal, blue = "#142D46", "#14766F", "#233E72"
    muted, grid = "#405B70", "#DCE5E9"
    nums = [fm.FontProperties(family="DejaVu Sans", weight=w) for w in ("normal", "bold")]

    def text(x, y, content, size=20, color=ink, bold=False, align="left", numeric=False):
        font = nums[int(bold)] if numeric else fm.FontProperties(fname=fonts[int(bold)])
        ax.text(x, y, content, ha=align, va="center", color=color, fontproperties=font,
                fontsize=size*.72, zorder=5)

    left, right = 33, width-33
    x0, x1 = 213, 941
    top, step = 172, 71
    bottom = top + len(shares)*step
    text(left, 41, "경남과 나머지 16개 시·도의 범죄 유형별 비중", 36, bold=True)
    text(right, 44, "2023년", 22, muted, True, "right")
    text(left, 95, "전국 발생 건수 상위 8개 유형", 22, muted)
    for x, c, s in [(516, teal, f"경남  {totals['경남']:,}건"),
                    (786, blue, f"나머지 16개 시·도  {totals['그 외']:,}건")]:
        ax.barh(95, 35, left=x, height=21, color=c, lw=0)
        text(x+46, 95, s, 21.5, c, True)
    ax.hlines(122, left, right, color=ink, lw=1.5)
    ax.hlines([top, bottom], left, right, color="#91A8B4", lw=.94)
    text(left+4, 147, "범죄 유형", 20, muted, True)
    text(right-4, 147, "차이(%p)", 20, muted, True, "right")
    for pct in range(0, 26, 5):
        x = x0+(x1-x0)*pct/25
        text(x, 147, f"{pct}%", 18, muted, align="center", numeric=True)
        ax.vlines(x, top, bottom, color=grid, lw=.92, zorder=1)

    focus = shares["차이"].abs().idxmax()
    for i, (name, row) in enumerate(shares.iterrows()):
        y = top + (i+.5)*step
        highlight = name == focus
        if highlight:
            ax.axhspan(y-step/2, y+step/2, xmin=left/width, xmax=right/width,
                       color="#FFF3D9", lw=0, zorder=0)
        if i:
            ax.hlines(y-step/2, left, right, color=grid, lw=.7, zorder=1)
        text(left+4, y, name, 23, ink, True)
        for key, dy, c in [("경남", -14, teal), ("그 외", 14, blue)]:
            value = row[key]
            bar = (x1-x0)*value/25
            ax.barh(y+dy, bar, left=x0, height=24, color=c, lw=0, zorder=3)
            text(x0+bar+12, y+dy, f"{value:.2f}%", 20, c, True, numeric=True)
        diff = f"{row['차이']:+.2f}".replace("-", "−")
        text(right-4, y, diff, 23, ink, True, "right", True)

    text(left, bottom+35, "차이 = 경남 비중 − 나머지 16개 시·도 비중  ·  반올림 전 수치로 계산", 18, muted)
    text(right, bottom+35, "자료  경찰청 「범죄 발생 지역별 통계」", 18, muted, align="right")
    return fig


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    draw(*compare()).savefig(OUTPUT, dpi=190, facecolor="white")
    print(OUTPUT)
