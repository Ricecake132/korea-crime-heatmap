"""경남 18개 시군과 전국 17개 시도의 인구 10만 명당 범죄 발생 건수.

참고 자료, 경계 출처 및 이용 조건은 METHODS.md에 수록했다.
"""
from bisect import bisect_right
import json
from math import atan2, atanh, cos, radians, sin, tan
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure
from matplotlib import patheffects
from matplotlib.patches import PathPatch
from matplotlib.path import Path as PlotPath
from regional_profile import korean_fonts

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"gn": ("경남 시군", "gyeongnam"), "kr": ("전국 시도", "korea")}
ALL = "전체 범죄"
INK, SUB, GOLD = "#1F2A44", "#2C3E5D", "#D4AF37"
TEAL, GRAY = "#176C70", "#5B6C78"
PALETTES = {
    "gn": ["#DDEEEB", "#9DCCC7", "#54A09F", TEAL, "#032F30"],
    "kr": ["#E5EDF9", "#ABC1E5", "#7195D0", "#355A9A", "#142D5A"],
}
CUTS = [2400, 2700, 3000, 3300]

# 좁은 지역에서는 글자를 도형 밖으로 빼고 안쪽 기준점에 연결한다.
EXTERNAL = {
    "gn": {"통영시": (590, 831), "거제시": (720, 676)},
    "kr": {"서울": (155, 87), "인천": (98, 210), "세종": (94, 367),
           "대전": (119, 443), "대구": (729, 369), "울산": (744, 489),
           "부산": (704, 590), "광주": (110, 536), "제주": (397, 817)},
}
OFFSETS = {
    "gn": {"창원시": (65, -67), "사천시": (-5, 10), "남해군": (-6, 6),
           "함안군": (9, -7), "고성군": (0, -9), "의령군": (-9, -1)},
    "kr": {"전남": (18, 16), "충남": (-4, -11), "경기": (17, -16),
           "충북": (12, -3), "전북": (0, -11), "경북": (-17, -1)},
}


def aggregate():
    data = pd.read_csv(ROOT / "data/crime_2023.csv", encoding="utf-8-sig")
    pop = pd.read_csv(ROOT / "data/population_202312.csv", encoding="utf-8-sig")
    assert len(pop) == 35 and (pop.기준월 == "2023-12").all()
    assert (pop.주민등록인구 > 0).all() and not pop.duplicated(["구분", "지역명"]).any()
    domestic = data[(data.연도 == 2023) & (data.국내외 == "국내")].copy()
    assert len(domestic) == 230 * 38
    # 7월 편입된 군위군의 두 열을 12월 말 행정구역에 맞춘다. 원본은 유지한다.
    old = domestic.원본지역 == "경북군위군"
    assert domestic.loc[old, "발생건수"].sum() == 204
    domestic.loc[old, "시도"] = "대구"
    tables = {}
    for key, (scope, _) in SCOPE.items():
        local = key == "gn"
        d = domestic[domestic.시도 == "경남"] if local else domestic
        unit = "지역명" if local else "시도"
        counts = d.groupby([unit, "범죄중분류"]).발생건수.sum().unstack()
        people = pop[pop.구분 == scope].set_index("지역명").주민등록인구
        assert counts.shape == (18 if local else 17, 38)
        assert counts.notna().all().all() and set(counts.index) == set(people.index)
        counts.insert(0, ALL, counts.sum(axis=1))
        counts.insert(0, "인구", people)
        tables[key] = counts
    assert tables["gn"].인구.sum() == 3_251_158 and tables["kr"].인구.sum() == 51_325_329
    assert tables["gn"][ALL].sum() == 97_000 and tables["kr"][ALL].sum() == 1_518_716
    assert (tables["gn"].sum() == tables["kr"].loc["경남"]).all()
    return tables


def rate_table(tables):
    out = []
    for key, table in tables.items():
        for name, row in table.iterrows():
            for kind in table.columns[1:]:
                out.append([SCOPE[key][0], name, kind, row[kind], row.인구,
                            row[kind] * 100_000 / row.인구])
    return pd.DataFrame(out, columns=["구분", "지역명", "범죄유형", "발생건수",
                                      "주민등록인구", "인구10만명당_발생건수"])


def project(point):
    """중앙경선 127.5도의 구면 횡축 메르카토르 투영. 화면 y축은 아래쪽으로 향한다."""
    lon, lat = point
    d, phi = radians(lon - 127.5), radians(lat)
    return atanh(cos(phi) * sin(d)), -atan2(tan(phi), cos(d))


def geography(key):
    path = ROOT / f"data/boundaries/{SCOPE[key][1]}.geojson"
    features = json.loads(path.read_text(encoding="utf-8"))["features"]
    points = [project(p) for f in features for poly in f["geometry"]["coordinates"]
              for ring in poly for p in ring]
    xs, ys = zip(*points)
    # 전국 지도에서는 동서 외곽 도서까지 모두 같은 축척으로 수록한다.
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    factor = 856 / max(max(xs) - min(xs), max(ys) - min(ys))

    def pixel(p):
        x, y = project(p)
        return (round(450 + factor * (x - cx), 1), round(450 + factor * (y - cy), 1))

    shapes = {}
    for feature in features:
        info = feature["properties"]
        name = info["name"]
        parts = [[pixel(p) for p in ring]
                 for poly in feature["geometry"]["coordinates"] for ring in poly]
        anchor = pixel(info["label"])
        dx, dy = OFFSETS[key].get(name, (0, 0))
        pos = EXTERNAL[key].get(name, (anchor[0] + dx, anchor[1] + dy))
        shapes[name] = (parts, pos, anchor if name in EXTERNAL[key] else None)
    return shapes


def for_browser(table, shapes):
    items = []
    assert set(table.index) == set(shapes)
    for name, (rings, pos, anchor) in shapes.items():
        path = "".join("M" + " ".join(f"{x:g},{y:g}" for x, y in ring) + "Z"
                       for ring in rings)
        row = table.loc[name]
        counts = {kind: int(row[kind]) for kind in table.columns[1:]}
        items.append(dict(name=name, path=path, pos=pos, anchor=anchor, pop=int(row.인구),
                          counts=counts))
    return items


def render_map(ax, key, table, shapes, font, bold):
    scale = PALETTES[key]
    ax.set(xlim=(0, 900), ylim=(900, 0), aspect="equal")
    ax.set_axis_off()
    rates = table[ALL] * 100000 / table.인구
    for name, (rings, pos, anchor) in shapes.items():
        level = bisect_right(CUTS, rates[name])
        path = PlotPath.make_compound_path(*(PlotPath(r, closed=True) for r in rings))
        ax.add_patch(PathPatch(path, facecolor=scale[level], edgecolor="#FFFFFF",
                               linewidth=0.8, joinstyle="round", zorder=1))
    for name, (_, (x, y), anchor) in shapes.items():
        level = bisect_right(CUTS, rates[name])
        c = "white" if level > 2 and not anchor else "#091932"
        edge = "white" if anchor else scale[level]
        if anchor:
            end = x + (35 if x < anchor[0] else -35)
            elbow = end + (27 if x < anchor[0] else -27)
            for ink, weight in [("#FFFFFF", 2.1), (INK, 0.85)]:
                ax.plot([anchor[0], elbow, end], [anchor[1], y, y],
                        color=ink, lw=weight, solid_capstyle="round", zorder=2)
            ax.scatter(*anchor, s=22, facecolor=INK, edgecolor="white", lw=.9, zorder=3)
        for label, cy, size, f in [(name, y-12, 14, bold),
                                    (f"{rates[name]:,.0f}", y+13, 13.3, font)]:
            ax.text(x, cy, label, fontproperties=f, fontsize=size, color=c, va="center",
                    ha="center", zorder=4,
                    path_effects=[patheffects.withStroke(linewidth=2.6, foreground=edge)])


def graphic(key, table, shapes):
    from matplotlib.patches import Rectangle

    scale = PALETTES[key]
    accent = scale[3]
    w, h = 1440, 1190
    fig = Figure(figsize=(w/100, h/100), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, w), ylim=(h, 0))
    ax.set_axis_off()
    fonts = korean_fonts()
    area, units = ("경남", "시·군") if key == "gn" else ("전국", "시도")

    def text(x, y, s, size, color=INK, bold=False, align="left"):
        ax.text(x, y, s, ha=align, va="center", fontsize=.72*size,
                color=color, fontproperties=fonts[int(bold)])

    def rect(x, y, dx, dy, fill, edge="none", weight=0):
        ax.add_patch(Rectangle((x, y), dx, dy, fc=fill, ec=edge, lw=weight))

    rate = (100000*table[ALL]/table.인구).sort_values(ascending=False)
    baseline = 100000*table[ALL].sum()/table.인구.sum()
    text(42, 55, f"{area} {units}별 범죄 발생률", 43, INK, True)
    text(43, 107, "2023년  ·  주민등록인구 10만 명당 범죄 발생 건수", 22, SUB)
    text(1395, 51, f"{area} 평균    {baseline:,.1f}건", 31, accent, True, "right")
    text(1395, 104, f"발생 {table[ALL].sum():,}건   /   인구 {table.인구.sum():,}명",
         21, SUB, False, "right")
    rect(42, 143, 1354, 3, INK)
    rect(42, 143, 132, 3, GOLD)

    # 같은 절대 구간을 써서 두 지도에서 같은 색이 같은 건수를 뜻한다.
    map_ax = fig.add_axes([27/w, 140/h, 893/w, 893/h])
    render_map(map_ax, key, table, shapes, *fonts)
    left, right = 955, 1396
    rect(left, 178, right-left, 2, INK)
    text(left+6, 205, units, 20, SUB, True)
    text(left+201, 205, "발생 건수", 20, SUB, True, "right")
    text(right-5, 205, "10만 명당 건수", 20, SUB, True, "right")
    rect(left, 230, right-left, 1, "#9CA9B3")
    rh = 790/len(rate)
    for i, (name, r) in enumerate(rate.items()):
        y = 230 + (i+.5)*rh
        color = scale[bisect_right(CUTS, r)]
        text(left+6, y, name, 21.5, INK, True)
        text(left+201, y, f"{table.loc[name, ALL]:,}", 21, SUB, False, "right")
        rect(left+226, y-7, 105*r/6000, 14, color, "#698990", .32)
        text(right-5, y, f"{r:,.1f}", 21.5, accent if r>baseline else INK, r>baseline, "right")
        rect(left, 230+(i+1)*rh, right-left, 1, "#DDE4E9")
    rect(left, 1020, right-left, 1.5, INK)

    step = 156
    for i, color in enumerate(scale):
        rect(83+i*step, 1037, step-1, 19, color, "#739299" if not i else "none", .45)
    text(83, 1081, "낮음", 18, GRAY)
    text(83+5*step, 1081, "높음", 18, GRAY, False, "right")
    for i, cut in enumerate(CUTS, 1):
        text(83+i*step, 1080, f"{cut:,}", 20, SUB, True, "center")
    text(right, 1051, "막대가 길수록 인구 10만 명당 발생 건수가 많다.", 17, GRAY, False, "right")
    text(right, 1081, f"{area} 평균을 넘는 수치는 굵게 표시했다.", 17, GRAY, False, "right")
    rect(42, 1111, 1354, 1, "#A6B5C2")
    text(42, 1149, "자료  경찰청 범죄 발생 지역별 통계 · 행정안전부 주민등록인구(2023년 12월 말)", 17.8, GRAY)
    text(right, 1149, "경계  통계청 SGIS(공공누리 제1유형) · vuski/admdongkor(CC BY 4.0)",
         17.8, GRAY, False, "right")
    return fig


def main():
    tables = aggregate()
    rate_table(tables).to_csv(ROOT / "data/rates_2023.csv", encoding="utf-8-sig",
                              index=False, float_format="%.6f")
    (ROOT / "figures").mkdir(exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    payload = {}
    for key, table in tables.items():
        shapes = geography(key)
        payload[key] = for_browser(table, shapes)
        fig = graphic(key, table, shapes)
        fig.savefig(ROOT / f"figures/{SCOPE[key][1]}_rate.png", dpi=180)
    html = Path(__file__).with_name("map_template.html").read_text(encoding="utf-8")
    assert html.count("__MAP_DATA__") == html.count("__MAP_PALETTES__") == 1
    html = html.replace("__MAP_PALETTES__", json.dumps(PALETTES))
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (ROOT / "reports/crime-map-2023.html").write_text(
        html.replace("__MAP_DATA__", data), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
