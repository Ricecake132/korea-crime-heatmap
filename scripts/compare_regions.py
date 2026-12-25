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
    fonts = korean_fonts()
    width, height = 1220, 686
    fig = Figure(figsize=(width / 100, height / 100), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()

    def text(x, y, content, size=18, color=NAVY, bold=False, align="left"):
        prop = fm.FontProperties(fname=fonts[int(bold)], size=size * 0.72)
        ax.text(x, y, content, ha=align, va="center", color=color, fontproperties=prop)

    def marker(x, y, local):
        # 사각형과 원이 겹쳐도 두 기호를 구분할 수 있도록 바깥 크기를 달리한다.
        ax.plot(x, y, marker="o" if local else "D", ms=9 if local else 10,
                mec="white" if local else SLATE, mew=1.1 if local else 1.7,
                mfc=TEAL if local else "white", zorder=5 if local else 4)

    text(38, 44, "경남과 나머지 16개 시도의 범죄 구성비", 32, bold=True)
    text(38, 89, "2023년 국내 발생 건수 상위 8개 중분류", 19, SLATE)
    text(1182, 89, f"경남 {totals['경남']:,}건    그 외 16개 시도 {totals['그 외']:,}건",
         18, SLATE, align="right")

    left, end = 38, 1182
    x_gn, x_other, x_diff = 882, 1056, end - 12
    plot_x = lambda pct: 217 + pct * 21.2
    ax.hlines([120, 169, 593], left, end, color="#B0C0CB", lw=0.9)
    text(50, 144, "범죄 유형", 18, bold=True)
    marker(x_gn - 82, 145, True)
    text(x_gn, 144, "경남 (%)", 17, TEAL, True, "right")
    marker(x_other - 152, 145, False)
    text(x_other, 144, "그 외 16개 시도(%)", 16, SLATE, True, "right")
    text(x_diff, 144, "차이 (%p)", 17, NAVY, True, "right")
    for pct in range(0, 26, 5):
        x = plot_x(pct)
        text(x, 144, f"{pct}%", 16, SLATE, align="center")
        ax.vlines(x, 169, 593, color="#D7E1E7", lw=0.7, zorder=1)

    focus = shares["차이"].abs().idxmax()
    for i, (name, row) in enumerate(shares.iterrows()):
        y = 169 + (i + 0.5) * 53
        highlight = name == focus
        if highlight:
            ax.fill_between([left, end], y - 26.5, y + 26.5, color="#E7F5F1", lw=0, zorder=0)
        if i > 0:
            ax.hlines(y - 26.5, left, end, color="#E1E8EC", lw=0.55)
        text(50, y - 1, name, 20, TEAL if highlight else NAVY, highlight)
        a, b = plot_x(row["경남"]), plot_x(row["그 외"])
        ax.hlines(y, min(a, b), max(a, b), color="#8CA4B6", lw=2.4)
        marker(b, y, False)
        marker(a, y, True)
        text(x_gn, y - 1, f"{row['경남']:.2f}", 21, TEAL, True, "right")
        text(x_other, y - 1, f"{row['그 외']:.2f}", 21, NAVY, highlight, "right")
        delta = f"{row['차이']:+.2f}".replace("-", "−")
        text(x_diff, y - 1, delta, 21, TEAL if highlight else NAVY, highlight, "right")

    text(left, 621, "구성비는 각 집단의 38개 중분류 합계를 기준으로 계산했다. 두 집단의 비중 차이(경남 − 그 외)는 반올림 전 수치로 구했다.", 16, SLATE)
    text(left, 653, "자료  경찰청 「범죄 발생 지역별 통계」 2023년", 16, SLATE)
    fig.savefig(OUTPUT, dpi=190, facecolor="white", bbox_inches=None, pad_inches=0)


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    draw(*compare())
    print(OUTPUT)
