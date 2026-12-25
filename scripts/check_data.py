"""경찰청의 2023년 원본 통계와 전처리 결과를 행 순서와 무관하게 대조한다."""

import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
HEADER = ["연도", "국내외", "시도", "지역명", "원본지역", "범죄대분류", "범죄중분류", "발생건수"]


def count(text, key):
    if not text.isascii() or not text.isdecimal():
        raise ValueError(f"{key} 발생건수가 음이 아닌 정수여야 합니다. 입력값 {text!r}")
    return int(text)


def region_fields(region):
    if region.startswith("외국"):
        return "국외", "해당없음", region[2:]
    if region == "세종시":
        return "국내", "세종", "세종시"
    prefix = 3 if region.startswith(("경기도", "강원도")) else 2
    return "국내", region[:2], region[prefix:]


def read_original():
    expected = {}
    with (DATA / "original_2023.csv").open(encoding="cp949", newline="") as file:
        rows = csv.reader(file)
        header = next(rows, [])
        if header[:2] != HEADER[5:7] or len(header) != 249 or len(set(header)) != 249:
            raise ValueError("원본의 열 수 또는 열 이름을 확인하세요.")
        for major, minor, *values in rows:
            for region, value in zip(header[2:], values, strict=True):
                # 고성군처럼 다른 시도에 같은 이름이 있어 원본지역을 키로 쓴다.
                key = region, major, minor
                if key in expected:
                    raise ValueError(f"원본에 중복된 항목이 있습니다. {key}")
                expected[key] = count(value, key)
    if len(expected) != 9386:
        raise ValueError(f"원본의 지역별 중분류 항목 수가 다릅니다. {len(expected):,}개")
    return expected


def main():
    expected = read_original()
    totals, theft, scope = Counter(), Counter(), Counter()
    with (DATA / "crime_2023.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file)
        if next(rows, []) != HEADER:
            raise ValueError("전처리본의 열 이름 또는 순서가 다릅니다.")
        for year, group, province, city, region, major, minor, value in rows:
            key = region, major, minor
            if year != "2023" or (group, province, city) != region_fields(region):
                raise ValueError(f"연도 또는 지역 구분이 다릅니다. {key}")
            if key not in expected:
                raise ValueError(f"중복되거나 원본에 없는 항목입니다. {key}")
            n = count(value, key)
            if n != expected.pop(key):
                raise ValueError(f"원본과 발생건수가 다릅니다. {key}")
            totals[region] += n
            scope[group] += n
            if minor == "절도범죄":
                theft[region] += n
    if expected:
        raise ValueError(f"전처리본에 {len(expected):,}개 항목이 빠졌습니다. 예시 {next(iter(expected))}")
    if scope != {"국내": 1518716, "국외": 1484} or scope.total() != 1520200:
        raise ValueError(f"국내외 합계가 다릅니다. {scope}")
    if sum(n for region, n in totals.items() if region.startswith("경남")) != 97000:
        raise ValueError("경남 전체 발생건수가 97,000건과 다릅니다.")
    report = []
    for region, target in [("경남창원시", (3662, 27763, "13.2%")), ("경남진주시", (2930, 10767, "27.2%"))]:
        # 분모에는 히트맵에서 생략된 중분류까지 모두 포함한다.
        share = f"{theft[region] / totals[region]:.1%}" if totals[region] else None
        if (theft[region], totals[region], share) != target:
            raise ValueError(f"{region}의 절도범죄 건수, 전체 건수 또는 비중이 다릅니다.")
        report.append(f"{region[2:]} 전체 {totals[region]:,}건 중 절도범죄 {theft[region]:,}건 ({share})")
    print(f"9,386개 항목 일치 | 국내 {scope['국내']:,}건 | 국외 {scope['국외']:,}건 | 합계 {scope.total():,}건")
    print(*report, sep="\n")


if __name__ == "__main__":
    main()
