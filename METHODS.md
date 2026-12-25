# 2023년 경찰청 범죄 통계 집계 방법

[분석 본문](README.md)　·　[분석 보고서](reports/gyeongnam-crime-2023.pdf)　·　[분석 노트북](notebooks/crime_heatmap_2023.ipynb)

## 자료와 집계 단위

[경찰청 범죄 발생 지역별 통계](https://www.data.go.kr/data/3074462/fileData.do)의 2023년 자료를 분석했다. 공공데이터포털의 최신 파일은 기준 연도가 다를 수 있다. 이 분석에서 사용한 [원본](data/original_2023.csv)은 CP949로, [전처리본](data/crime_2023.csv)은 UTF-8 BOM으로 저장했다.

| 범위 | 지역 열 | 전처리 후 행 | 발생 건수 |
|:---|---:|---:|---:|
| 국내 | 230 | 8,740 | 1,518,716 |
| 국외 | 17 | 646 | 1,484 |
| 합계 | 247 | 9,386 | 1,520,200 |

원본의 두 분류 열은 그대로 두고, 지역별로 나뉜 247개 열을 `melt()`로 행으로 바꿨다. 각 행은 한 지역에서 한 해 동안 발생한 한 중분류의 건수다. 경남의 경우 18개 시·군과 38개 중분류를 조합한 684행이 분석 단위다.

- 같은 이름을 가진 강원 고성군과 경남 고성군을 구분하기 위해 원본 지역명을 남겼다. 경북군위군 204건과 대구군위군 211건도 원래 열에 따라 구분했다.
- 세종시는 원본에 하위 구분이 없다. 국외 자료는 국가 구분을 보존하고 국내 비교에서 제외했다.
- 원본에서 0건으로 기록된 1,945개 값은 그대로 뒀다. 빈칸은 없었다.
- 전처리 전후의 값을 원본 지역명, 대분류, 중분류로 대조했다. 9,386개 값이 모두 일치했다.

## 비중의 분모

| 지표 | 분자 | 분모 | 진주시의 예 |
|:---|:---|:---|---:|
| 경남 절도 중 해당 지역 비중 | 해당 지역 절도 건수 | 경남 전체 절도 건수 | 2,930 ÷ 14,296 = 20.5% |
| 지역 내 절도 비중 | 해당 지역 절도 건수 | 해당 지역 전체 범죄 건수 | 2,930 ÷ 10,767 = 27.2% |

전국 비교에서는 국내 발생 건수 상위 8개 중분류를 골랐다. 경남을 제외한 16개 시도의 건수를 모두 합쳐 비교 집단을 구성했다. 비율을 계산할 때는 그림에서 생략한 유형도 분모에 포함했다. 표와 그림의 백분율은 표시 자릿수에 맞춰 반올림했으며, 비중 차이는 반올림 전 수치로 계산했다.

## 재현 방법

[Colab에서 노트북 열기](https://colab.research.google.com/github/Ricecake132/korea-crime-heatmap/blob/main/notebooks/crime_heatmap_2023.ipynb)

노트북에 원본 CSV를 포함했다. 전체 실행 시 전처리한 CSV와 히트맵이 생성된다. 한글 글꼴이 없는 환경에서는 노트북이 `koreanize-matplotlib`을 설치한다.

로컬에서 실행하려면 저장소 최상위 폴더에서 다음 명령을 사용한다. 첫 번째 명령은 Python 3.10 이상에서 추가 패키지 없이 실행된다.

```bash
python scripts/check_data.py
python -m pip install -r requirements.txt
python scripts/concentration.py
python scripts/regional_profile.py
python scripts/compare_regions.py
```

| 분석 | 파일 | 실행 결과 |
|:---|:---|:---|
| 원본 대조 | [check_data.py](scripts/check_data.py) | 결측, 중복, 행별 값과 기준 합계 확인 |
| 세 도시 비중 | [concentration.py](scripts/concentration.py) | [비중 막대그래프](figures/concentration.png) |
| 시·군별 절도 | [regional_profile.py](scripts/regional_profile.py) | [절도 비중 점 그래프](figures/regional_profile.png) |
| 시도 간 비교 | [compare_regions.py](scripts/compare_regions.py) | [범죄 구성비 비교](figures/compare_regions.png) |
| 지역별 히트맵 | [crime_heatmap_2023.ipynb](notebooks/crime_heatmap_2023.ipynb) | [경남 비중](figures/gyeongnam_share.png), [경남 건수](figures/gyeongnam_counts.png), [전국 건수](figures/korea_counts.png) |
