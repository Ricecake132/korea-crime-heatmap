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

## 인구와 발생률

2023년 12월 말 [행정안전부 주민등록 인구통계](https://jumin.mois.go.kr/)를 기준으로 삼았다. 거주자, 거주불명자와 재외국민이 포함되고 외국인은 제외된다. [인구 파일](data/population_202312.csv)은 경남 시·군 18행과 전국 시도 17행으로 나뉜다. 시도 자료에 경남이 이미 포함돼 있으므로 35행을 그대로 더하면 경남을 두 번 세게 된다.

| 구분 | 2023년 발생 건수 | 12월 말 주민등록인구 | 10만 명당 발생 건수 |
|:---|---:|---:|---:|
| 전국 | 1,518,716 | 51,325,329 | 2,959.0 |
| 경남 | 97,000 | 3,251,158 | 2,983.6 |
| 통영시 | 6,848 | 120,551 | 5,680.6 |
| 창원시 | 27,763 | 1,009,038 | 2,751.4 |

- **시·군 인구**는 문화체육관광부 [2023년도 작은도서관 운영 실태 조사 보고서 부록 1-91](https://www.mcst.go.kr/slibrary/contents/2024/06/17/6513aaa9-23da-4ce7-bbc9-afbe99f8a832.pdf#page=171)의 ‘총인구수(B)’ 열에서 가져왔다. 합계는 [경상남도 주요 지표](https://bigdata.gyeongnam.go.kr/index.gn?menuCd=DOM_000000115001003000)의 해당 연도 주민등록인구와 일치한다. [경상남도 월간 통계](https://bigdata.gyeongnam.go.kr/board/view.gn?boardId=BBS_0000010&dataSid=10976&menuCd=DOM_000000115002011000&paging=ok&startPage=2)에서도 기준 월을 확인할 수 있다.
- **시도 인구**는 [전라남도 사회복지포털이 수록한 행정안전부 통계](https://www.jeonnam.go.kr/contentsView.do?menuId=welfare0504000000)의 2023년 12월 말 ‘전체 인구 계’ 열과 [문화체육관광부 보고서의 전국 시도별 인구](https://www.mcst.go.kr/slibrary/contents/2024/06/17/6513aaa9-23da-4ce7-bbc9-afbe99f8a832.pdf#page=35)를 대조했다. 17개 값이 모두 일치했다.

**발생률 = 해당 지역의 2023년 발생 건수 ÷ 해당 지역의 12월 말 주민등록인구 × 100,000**

시도나 전국 발생률은 건수와 인구를 각각 합산한 뒤 나눴다. 이는 연말 인구를 기준으로 이 분석에서 계산한 값이다. 연평균 인구를 쓰거나 인구 구성을 보정한 지표와는 차이가 날 수 있다. 사건 발생지에는 주민등록지가 다른 방문객도 있을 수 있어 주민의 피해 확률로 볼 수 없다.

[발생률 파일](data/rates_2023.csv)에는 지역별로 전체 범죄 1행과 중분류 38행을 따로 두었다. 한 지역의 총건수는 ‘전체 범죄’ 행에서 확인한다. 중분류를 합산할 때는 이 행을 제외해야 한다. 발생률은 소수점 여섯째 자리까지 저장했다. 색상, 정렬, 비중 차이는 반올림 전에 결정한다.

### 군위군의 행정구역 변경

군위군은 [2023년 7월 1일 대구광역시로 편입](https://www.mois.go.kr/frt/bbs/type010/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000008&nttId=97607)됐다. 지도와 발생률 표는 12월 말 기준으로 대구군위군 211건과 경북군위군 204건을 모두 대구에 포함한다. 대구는 원본 기준 67,044건에서 67,248건, 경북은 70,426건에서 70,222건이 된다. 전국 합계는 바뀌지 않는다. 전처리 CSV와 건수 히트맵은 원본의 시도 구분을 따른다.

### 지도 경계와 색상

[경남 18개 시·군](data/boundaries/gyeongnam.geojson)과 [전국 17개 시도](data/boundaries/korea.geojson)는 2023년 12월 31일 기준이다. [시군구 경계](https://github.com/vuski/admdongkor/blob/master/parquet/simplified/sgg_20231231_light.parquet)와 [시도 경계](https://github.com/vuski/admdongkor/blob/master/parquet/simplified/sido_20231231_light.parquet)에서 추출했다. 창원시는 5개 일반구를 합쳤고, 좌표는 위경도 소수점 여섯 자리까지 보존했다. 화면에는 중앙경선 127.5도의 구면 횡축 메르카토르 투영을 사용했다. 경계가 단순화돼 작은 섬과 해안선 일부는 생략될 수 있다.

본 데이터는 통계청 통계지리정보서비스(SGIS, https://sgis.kostat.go.kr)에서 공공누리 제1유형으로 개방한 행정동 경계를 가공한 것이며(가공: vuski/admdongkor, https://github.com/vuski/admdongkor), CC BY 4.0으로 배포됩니다.

[경계 자료 이용 조건](https://github.com/vuski/admdongkor/blob/master/LICENSE-DATA)　·　[공공누리 제1유형](https://www.kogl.or.kr/info/licenseType1.do)　·　[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

전체 범죄의 인구 10만 명당 발생 건수를 2,400건 미만, 2,400건 이상 2,700건 미만, 2,700건 이상 3,000건 미만, 3,000건 이상 3,300건 미만, 3,300건 이상으로 나눴다. 동일한 색상으로 두 지도를 비교하기 위해 정한 간격이며 공식 치안 등급과는 무관하다.

대화형 지도에서 중분류를 선택하면 해당 유형의 전국 발생률에 0.5, 0.8, 1.2, 1.5를 곱하고 유효숫자 두 자리로 반올림해 구간을 나눈다. 유형별 발생 규모가 다르므로 같은 유형 안에서 색상을 비교한다. 범위만 전환하면 구간은 그대로 유지된다.

### 노동범죄의 영향

전체 38개 유형에서 노동범죄 건수만 뺀 뒤 같은 인구로 나눠 비교했다. 통영시와 경남 전체의 발생률 차이 중 기타범죄와 노동범죄가 차지한 몫은 두 유형의 발생률 차이를 합해 전체 발생률 차이로 나눈 값이다. 이는 범죄 구성에 따른 차이를 보여 주며 집중 원인은 이 표로 알 수 없다.

## 비중의 분모

| 지표 | 분자 | 분모 | 진주시의 예 |
|:---|:---|:---|---:|
| 경남 절도 중 해당 지역 비중 | 해당 지역 절도 건수 | 경남 전체 절도 건수 | 2,930 ÷ 14,296 = 20.5% |
| 지역 내 절도 비중 | 해당 지역 절도 건수 | 해당 지역 전체 범죄 건수 | 2,930 ÷ 10,767 = 27.2% |

전국 비교에서는 국내 발생 건수 상위 8개 중분류를 골랐다. 경남을 제외한 16개 시도의 건수를 모두 합쳐 비교 집단을 구성했다. 비율을 계산할 때는 그림에서 생략한 유형도 분모에 포함했다. 표와 그림의 백분율은 표시 자릿수에 맞춰 반올림했으며, 비중 차이는 반올림 전 수치로 계산했다.

## 재현 방법

[Colab에서 노트북 열기](https://colab.research.google.com/github/Ricecake132/korea-crime-heatmap/blob/main/notebooks/crime_heatmap_2023.ipynb)

노트북에 원본 CSV를 포함했다. 전체 실행 시 전처리한 CSV와 히트맵이 생성되고 12절에서 인구 대비 발생률을 확인할 수 있다. 지도 파일은 아래의 별도 스크립트로 만든다. 한글 글꼴이 없는 환경에서는 노트북이 `koreanize-matplotlib`을 설치한다.

로컬에서 실행하려면 저장소 최상위 폴더에서 다음 명령을 사용한다. 첫 번째 명령은 Python 3.10 이상에서 추가 패키지 없이 실행된다.

```bash
python scripts/check_data.py
python -m pip install -r requirements.txt
python scripts/concentration.py
python scripts/regional_profile.py
python scripts/compare_regions.py
python scripts/maps.py
python scripts/composition.py
```

| 분석 | 파일 | 실행 결과 |
|:---|:---|:---|
| 발생률과 지도 | [maps.py](scripts/maps.py) · [화면 서식](scripts/map_template.html) | [경남](figures/gyeongnam_rate.png), [전국](figures/korea_rate.png), [대화형 지도](reports/crime-map-2023.html), [발생률 표](data/rates_2023.csv) |
| 노동범죄 포함 여부 | [composition.py](scripts/composition.py) | [발생률 비교](figures/labor_comparison.png) |
| 원본 대조 | [check_data.py](scripts/check_data.py) | 결측, 중복, 행별 값과 기준 합계 확인 |
| 세 도시 비중 | [concentration.py](scripts/concentration.py) | [비중 막대그래프](figures/concentration.png) |
| 시·군별 절도 | [regional_profile.py](scripts/regional_profile.py) | [절도 비중 점 그래프](figures/regional_profile.png) |
| 시도 간 비교 | [compare_regions.py](scripts/compare_regions.py) | [범죄 구성비 비교](figures/compare_regions.png) |
| 지역별 히트맵 | [crime_heatmap_2023.ipynb](notebooks/crime_heatmap_2023.ipynb) | [경남 비중](figures/gyeongnam_share.png), [경남 건수](figures/gyeongnam_counts.png), [전국 건수](figures/korea_counts.png) |
