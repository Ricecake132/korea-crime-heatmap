# 2023년 경찰청 범죄 통계 집계 방법

[분석 본문](README.md) · [보고서 PDF](reports/gyeongnam-crime-2023.pdf) · [분석 노트북](notebooks/crime_heatmap_2023.ipynb)

## 원자료와 전처리

경찰청 [범죄 발생 지역별 통계](https://www.data.go.kr/data/3074462/fileData.do) 중 2023년 자료를 사용했다. 공공데이터포털의 최신 파일과 기준 연도가 다를 수 있어 분석에 쓴 [원본 CSV](data/original_2023.csv)를 함께 수록했다. 원본의 문자 인코딩은 CP949, [전처리 CSV](data/crime_2023.csv)는 UTF-8 BOM이다.

| 범위 | 원본의 지역 열 수 | 전처리 후 행 수 | 발생 건수 |
|:---|---:|---:|---:|
| 국내 | 230 | 8,740 | 1,518,716 |
| 국외 | 17 | 646 | 1,484 |
| 합계 | 247 | 9,386 | 1,520,200 |

범죄 대분류와 중분류는 그대로 두고, pandas의 `melt()`로 247개 지역 열을 행으로 바꿨다. 전처리한 표의 각 행에는 특정 지역에서 한 해 동안 발생한 한 유형의 범죄 건수가 담긴다. 경남은 18개 시·군에 중분류 38개씩 총 684행이다.

- 강원 고성군과 경남 고성군처럼 이름이 같은 지역을 구분하려고 원본 지역명을 남겼다. 세종시는 원본에 하위 행정구역이 없어 시 전체를 한 지역으로 집계했다.
- 국외 자료는 국가별로 구분해 저장하고 국내 비교에서는 제외했다.
- 원본에 빈칸은 없었다. 발생 건수가 0인 1,945개 항목도 그대로 남겼다.
- 원본 지역명과 범죄 대분류·중분류를 기준으로 전처리 전후의 발생 건수를 대조했다. 9,386개 항목이 모두 일치했다.

## 인구 10만 명당 범죄 발생 건수

> 발생률 = 2023년 해당 지역의 범죄 발생 건수 ÷ 12월 말 해당 지역의 주민등록인구 × 100,000

경남 전체와 전국의 발생률은 해당 지역들의 발생 건수와 인구를 각각 합산한 뒤 계산했다. 인구 기준일을 연말로 잡았기 때문에 연평균 인구를 사용하거나 연령 구성을 보정한 지표와는 차이가 날 수 있다. 사건 발생지와 주민등록지가 다를 수 있어 개인의 피해 확률로 해석하기 어렵다.

| 지역 | 2023년 발생 건수 | 12월 말 주민등록인구(명) | 10만 명당 발생 건수 |
|:---|---:|---:|---:|
| 전국 | 1,518,716 | 51,325,329 | 2,959.0 |
| 경남 | 97,000 | 3,251,158 | 2,983.6 |
| 통영시 | 6,848 | 120,551 | 5,680.6 |
| 창원시 | 27,763 | 1,009,038 | 2,751.4 |

[지역별 발생률 표](data/rates_2023.csv)는 한 지역당 ‘전체 범죄’ 1행과 중분류 38행으로 구성했다. 중분류별 건수를 합산할 때는 중복을 피하기 위해 ‘전체 범죄’ 행을 제외한다. 발생률은 소수점 여섯째 자리까지 저장했다. 지도 색상과 표의 정렬 순서는 반올림 전 발생률로 정했다.

### 주민등록인구

행정안전부 [주민등록 인구통계](https://jumin.mois.go.kr/)의 2023년 12월 말 인구에는 거주자·거주불명자·재외국민이 포함되며 외국인은 제외된다. [인구 자료](data/population_202312.csv)는 경남 시·군 18행과 전국 시·도 17행으로 나뉜다. 전국 합계는 경남 인구가 중복되지 않도록 시·도 17행만 더했다.

| 범위 | 인구 자료 | 대조 자료 |
|:---|:---|:---|
| 경남 18개 시·군 | 문화체육관광부 [2023년도 작은도서관 운영 실태 조사 보고서, 부록 1-91](https://www.mcst.go.kr/slibrary/contents/2024/06/17/6513aaa9-23da-4ce7-bbc9-afbe99f8a832.pdf#page=171)의 ‘총인구수(B)’ | [경상남도 주요 지표](https://bigdata.gyeongnam.go.kr/index.gn?menuCd=DOM_000000115001003000)의 도 전체 인구와 합계 일치. 기준월은 [경상남도 월간 통계](https://bigdata.gyeongnam.go.kr/board/view.gn?boardId=BBS_0000010&dataSid=10976&menuCd=DOM_000000115002011000&paging=ok&startPage=2) 참조 |
| 전국 17개 시·도 | [전라남도 사회복지포털에 실린 행정안전부 통계](https://www.jeonnam.go.kr/contentsView.do?menuId=welfare0504000000)의 ‘전체 인구 계’ | [문화체육관광부 보고서, 표 2-4](https://www.mcst.go.kr/slibrary/contents/2024/06/17/6513aaa9-23da-4ce7-bbc9-afbe99f8a832.pdf#page=35)의 시·도별 인구와 17개 값 모두 일치 |

### 군위군의 대구 편입

군위군은 [2023년 7월 1일 대구광역시에 편입](https://www.mois.go.kr/frt/bbs/type010/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000008&nttId=97607)됐다. 경찰청 원본에는 경북 군위군 204건과 대구 군위군 211건이 따로 기록돼 있다. 전처리 CSV와 건수 히트맵은 원본 구분을 유지했다.

지도와 발생률 표에서는 연말 인구와 행정구역을 맞추기 위해 군위군 415건을 모두 대구에 포함했다. 대구는 67,044건에서 67,248건으로, 경북은 70,426건에서 70,222건으로 바뀌었다. 전국 합계는 같다.

## 지도 제작

### 경계와 좌표

2023년 12월 31일 기준 [시군구 경계](https://github.com/vuski/admdongkor/blob/master/parquet/simplified/sgg_20231231_light.parquet)에서 [경남 18개 시·군](data/boundaries/gyeongnam.geojson)을, [시도 경계](https://github.com/vuski/admdongkor/blob/master/parquet/simplified/sido_20231231_light.parquet)에서 [전국 17개 시·도](data/boundaries/korea.geojson)를 추출했다. 창원시는 5개 일반구의 경계를 합쳤다.

위도와 경도는 소수점 여섯째 자리까지 저장했다. 지도에는 중앙경선이 동경 127.5도인 구면 횡축 메르카토르 도법을 적용했다. 단순화한 경계 자료를 사용해 작은 섬과 해안선 일부가 생략될 수 있다.

본 데이터는 통계청 통계지리정보서비스(SGIS, https://sgis.kostat.go.kr)에서 공공누리 제1유형으로 개방한 행정동 경계를 가공한 것이며(가공: vuski/admdongkor, https://github.com/vuski/admdongkor), CC BY 4.0으로 배포됩니다.

[경계 자료 이용 조건](https://github.com/vuski/admdongkor/blob/master/LICENSE-DATA) · [공공누리 제1유형](https://www.kogl.or.kr/info/licenseType1.do) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

### 색상과 구간

경남 지도는 청록색, 전국 지도는 남색을 사용했다. 두 지도 모두 인구 10만 명당 발생 건수가 많을수록 색이 짙다. 전체 범죄는 같은 다섯 구간으로 나눴다. 이 구간은 지역 간 비교를 위해 정했으며 공식 치안 등급과는 무관하다.

| 색의 농도 | 인구 10만 명당 발생 건수 |
|:---|:---|
| 가장 옅음 | 2,400건 미만 |
| 옅음 | 2,400건 이상 2,700건 미만 |
| 중간 | 2,700건 이상 3,000건 미만 |
| 짙음 | 3,000건 이상 3,300건 미만 |
| 가장 짙음 | 3,300건 이상 |

대화형 지도에서 범죄 유형을 선택하면 해당 유형의 전국 발생률에 각각 0.5, 0.8, 1.2, 1.5를 곱해 구간의 경계값을 정한다. 경계값은 유효숫자 두 자리로 반올림한다. 같은 범죄 유형을 선택한 채 경남과 전국을 오갈 때는 구간이 바뀌지 않는다.

## 범죄 유형별 비교

### 노동범죄 포함 여부에 따른 발생률 차이

노동범죄가 지역별 발생률 차이에서 차지하는 몫을 살펴봤다. 전체 38개 중분류에서 노동범죄만 뺀 37개 유형의 발생 건수를 합산한 뒤 같은 인구를 기준으로 발생률을 다시 계산했다.

통영과 경남 전체의 발생률 격차는 인구 10만 명당 2,697.0건이었다. 같은 방식으로 유형별 격차를 계산하면 기타범죄는 1,289.9건, 노동범죄는 633.7건이다. 두 유형의 격차를 합해 전체 격차로 나눈 비율은 71.3%다. 이 통계만으로는 두 유형이 특정 지역에 집중된 원인을 알 수 없다.

### 절도 비중의 두 가지 기준

| 비교 기준 | 진주시의 예 | 계산 |
|:---|:---|---:|
| 경남 전체 절도 건수 | 경남에서 발생한 절도 중 진주에서 발생한 비중 | 2,930 ÷ 14,296 = 20.5% |
| 지역 내 전체 범죄 건수 | 진주에서 발생한 범죄 중 절도가 차지한 비중 | 2,930 ÷ 10,767 = 27.2% |

경남과 다른 시·도의 범죄 구성을 비교할 때는 전국 발생 건수 상위 8개 중분류를 골랐다. 비교 대상인 나머지 16개 시·도는 건수를 합산해 비중을 구했다. 분모에는 그림에 없는 유형까지 38개 중분류를 모두 포함했다. 비중 차이는 반올림 전 수치로 계산했다. 예를 들어 손괴 비중은 경남이 3.5464%, 나머지 16개 시·도가 3.5539%다. 소수점 둘째 자리까지 표시하면 둘 다 3.55%지만, 두 값의 차이를 먼저 구해 반올림하면 −0.01%포인트다.

## 분석 재현

[Colab에서 노트북 열기](https://colab.research.google.com/github/Ricecake132/korea-crime-heatmap/blob/main/notebooks/crime_heatmap_2023.ipynb)

노트북에는 원본 CSV가 들어 있다. 전체 셀을 실행하면 전처리 CSV와 히트맵이 생성된다. 12절에서는 지역별 발생률을 확인할 수 있다. 한글 글꼴이 없는 환경에서는 노트북이 `koreanize-matplotlib`을 설치한다.

지도와 비교 그래프는 저장소 최상위 폴더에서 아래 명령을 순서대로 실행해 만든다. 첫 번째 명령은 Python 3.10 이상에서 별도 패키지를 설치하지 않고도 실행할 수 있다.

```bash
python scripts/check_data.py
python -m pip install -r requirements.txt
python scripts/concentration.py
python scripts/regional_profile.py
python scripts/compare_regions.py
python scripts/maps.py
python scripts/overview.py
python scripts/composition.py
```

| 분석 | 파일 | 실행 결과 |
|:---|:---|:---|
| 원본 대조 | [check_data.py](scripts/check_data.py) | 결측·중복 여부, 행별 값과 합계 확인 |
| 지역별 히트맵 | [crime_heatmap_2023.ipynb](notebooks/crime_heatmap_2023.ipynb) | [경남 비중](figures/gyeongnam_share.png), [경남 건수](figures/gyeongnam_counts.png), [전국 건수](figures/korea_counts.png) |
| 경남 시·군별 상위 5곳 | [overview.py](scripts/overview.py) | [발생 건수와 발생률](figures/overview.png) |
| 발생률과 지도 | [maps.py](scripts/maps.py) · [화면 서식](scripts/map_template.html) | [경남](figures/gyeongnam_rate.png), [전국](figures/korea_rate.png), [대화형 지도](reports/crime-map-2023.html), [발생률 표](data/rates_2023.csv) |
| 노동범죄 포함 여부 | [composition.py](scripts/composition.py) | [발생률 비교](figures/labor_comparison.png) |
| 세 도시가 차지한 비중 | [concentration.py](scripts/concentration.py) | [비중 막대그래프](figures/concentration.png) |
| 시·군별 절도 | [regional_profile.py](scripts/regional_profile.py) | [절도 비중 가로 막대그래프](figures/regional_profile.png) |
| 시·도 간 비교 | [compare_regions.py](scripts/compare_regions.py) | [범죄 유형별 묶은 막대그래프](figures/compare_regions.png) |

## 도표 구성에 참고한 보고서

아래 보고서에서는 지표를 설명하는 순서와 도표 형식을 참고했다. 이 분석의 수치는 경찰청의 2023년 범죄 발생 통계와 행정안전부의 2023년 12월 말 주민등록인구로 계산했다.

| 발행 기관과 보고서 | 참고한 부분 | 이 보고서에 적용한 방식 |
|:---|:---|:---|
| 대검찰청 [2023 범죄분석 · 범죄개요](https://spo.go.kr/common/files/Download.do?cfGroup=COMMON&cfIdx=CF00000385&cfRename=8682cc6e-2ae4-40c4-9ecb-a5f4607a7c09.pdf) | 표 14, 그림 14 | 인구 10만 명당 범죄 발생 건수를 지역별로 비교하고 도표에 번호를 붙였다. |
| 미국 법무부 사법통계국 [Criminal Victimization, 2023](https://bjs.ojp.gov/document/cv23.pdf#page=1) | 1쪽 주요 결과와 그림 1 | 첫 쪽에 주요 결과와 비교 그래프를 함께 실었다. |
| 스코틀랜드 정부 [Recorded Crime in Scotland, 2024–25](https://www.gov.scot/binaries/content/documents/govscot/publications/statistics/2025/06/recorded-crime-scotland-2024-25/documents/recorded-crime-in-scotland-2024-25/recorded-crime-in-scotland-2024-25/govscot%3Adocument/Recorded%2BCrime%2Bin%2BScotland%252C%2B2024-25.pdf) | 그림 4 | 그림 6에서 경남 전체의 절도 비중을 시·군별 막대 사이에 넣고 색을 달리했다. |
| 호주 뉴사우스웨일스주 범죄통계연구국 [NSW Recorded Crime Statistics, December Quarter 2024](https://bocsar.nsw.gov.au/documents/publications/rcs/rcs-quarterly/2024q4/NSW_Recorded_Crime_Dec_2024.pdf#page=25) | 그림 3.8 | 그림 7에서 범죄 유형마다 경남과 나머지 16개 시·도의 막대를 한 쌍으로 묶었다. |
