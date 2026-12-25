"""같은 세 도시가 경남 전체 범죄와 절도범죄에서 차지한 비중을 비교한다."""

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties

from regional_profile import ROOT, NAVY, SLATE, TEAL, korean_fonts, regional_data


def draw():
    table, _ = regional_data()
    cities = table.nlargest(3, "theft")
    labels = [*cities.index, f"그 외 {len(table)-3}개 시·군"]
    colors = [NAVY, "#245D79", TEAL, "#E2EAF0"]
    fig = Figure(figsize=(12, 4.40), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(440, 0))
    ax.set_axis_off()
    fonts = korean_fonts()
    nums = [FontProperties(family="DejaVu Sans", weight=w) for w in ("normal", "bold")]

    def text(x, y, value, size, color=NAVY, bold=False, align="left", num=False):
        font = (nums if num else fonts)[int(bold)]
        ax.text(x, y, value, va="center", ha=align, fontsize=size*.72, color=color,
                fontproperties=font)

    text(38, 45, "경남 전체에서 창원·김해·진주가 차지하는 비중", 32, bold=True)
    text(1162, 46, "2023년", 19, SLATE, True, "right")
    left, width = 195, 968
    for i, (field, title) in enumerate([("total", "전체 범죄"), ("theft", "절도범죄")]):
        y = 177 + 143*i
        total = table[field].sum()
        target = cities[field].sum()
        parts = [*cities[field], total-target]
        text(38, y-17, title, 23, bold=True)
        text(38, y+17, f"{total:,}건", 20, SLATE)
        # 같은 순서로 두 줄을 배치하고, 세 도시의 합계는 괄호로 표시한다.
        stop = left + width * target / total
        ax.plot([left, left, stop, stop], [y-46, y-55, y-55, y-46], color=TEAL, lw=1.25)
        text((left+stop)/2, y-71, f"세 도시 합계  {target/total:.1%}", 20, TEAL, True, "center")
        x = left
        for j, value in enumerate(parts):
            share = value/total
            w = share*width
            color = "white" if j < 3 else NAVY
            ax.add_patch(Rectangle((x, y-37), w-2, 76, color=colors[j], linewidth=0))
            text(x+w/2-1, y-15, labels[j], 18, color, False, "center")
            text(x+w/2-1, y+14, f"{share:.1%}", 22, color, True, "center", True)
            x += w

    ax.hlines(380, 38, 1162, color="#D0DCE3", lw=.85)
    text(38, 408, "각 행의 합은 100%다. 전체 범죄에는 절도범죄가 포함된다.", 17, SLATE)
    text(1162, 408, "자료  경찰청 「범죄 발생 지역별 통계」", 17, SLATE, align="right")
    return fig


if __name__ == "__main__":
    output = ROOT / "figures" / "concentration.png"
    output.parent.mkdir(exist_ok=True)
    draw().savefig(output, dpi=200, facecolor="white")
