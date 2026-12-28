# AidPage Atlas — 시군구 재난 프로파일

전국 256개 시군구(표시 단위)를 규칙으로, 서열 없이 보여 주는 재난 프로파일입니다.
자연·사회 위해, 국고지원 문턱(재정력지수 구간), 기록된 결과(재해연보 2012~2024), 대피 접근을 한 장씩 넘겨 봅니다.

- 주소: https://5-jihwan.github.io/aidpage-atlas/
- 2026-10-20 AidPage(재난 지원 안내, https://5-jihwan.github.io/aidpage/)에서 떼어 낸 독립 사이트입니다. 행정경계 등은 AidPage가 모으는 공개 자료의 그 시점 사본입니다.
- 이전 판 이력(태그 dex-v1.4 ~ dex-v1.7)은 AidPage 저장소(github.com/5-Jihwan/aidpage)에 있습니다.
- 타입 v1.6.0(마지막 판 태그 dex-v1.7 이후 변경: 마름을 주 타입에서 꼬리표로, 위험개선지구는 지금 지정된 지구만, 인구 분모는 주민등록 시군구 총계, 통합시의 교통 값은 시끼리 견줌, 문턱은 모두 상위 25%, 바다는 국립해양조사원 국가해안선 조사 기준) · 인용: `CITATION.cff` · 영문 요약: `SUMMARY.en.md`
- 순위·점수가 아닙니다. 지표마다 전국 시군구 상위 25%에 드는지를 적는 규칙 판정입니다. 상위 25%는 이 도감이 정한 값이고 공인 기준이 아닙니다. 기록이 없다는 것이 안전하다는 뜻은 아닙니다.
- 침수 기록은 서울이 서울시 침수흔적도(2010~2025년), 그 밖이 행안부 전국판 38,003건 가운데 받아 둔 17,000건입니다. 받아 둔 기록은 2002~2022년 것이고 2023년 이후는 없습니다. 충북·경기가 절반이고 대구로 적힌 기록은 0건입니다. 그래서 최근 호우 피해 지역이 ‘물’로 나오지 않을 수 있고, 나머지를 받으면 문턱과 판정이 달라집니다. 침수 기록 문턱 9.42%는 서울을 넣은 값이고 서울 밖 231곳만으로는 5.02%입니다.
- 산사태 기록(2020~2023년)에는 서울·부산·인천 지점이 없습니다.
- 주 타입은 문턱을 가장 크게 넘은 위해입니다. 피해가 가장 컸던 위해와 다를 수 있고, 문턱이나 지구 수가 조금 바뀌면 달라집니다. 근접·희미는 지표 값이 문턱의 몇 %인지를 적은 것이고 위험 등급이 아닙니다.
- 같은 유형끼리 견주는 것은 교통뿐입니다. 물·산·특징은 시·군·구 256곳을 한데 놓고 견주므로 면적이 좁은 자치구에서 지구 밀도와 기록 칸 비율이 높게 나옵니다.

## 자료를 다시 만드는 법

`scripts/`의 스크립트가 `data/ref/`의 자료를 만듭니다. 2026-12-28에 AidPage 저장소에서 옮겼고, 옮긴 스크립트로 공개 자료 다섯 개가 그대로 다시 만들어지는 것을 확인했습니다.

입력 가운데 AidPage 화면도 쓰는 것(격자 `data/grid`, 행정경계, 주민등록 인구, 위험개선지구, 재해연보, 대피 접근 칸 결과)은 옮기지 않고 AidPage 저장소에서 읽습니다. AidPage 저장소를 이 저장소 옆에 `aidpage` 또는 `safepic` 이름으로 두거나 환경변수 `AIDPAGE_ROOT`로 위치를 알려 줍니다(`scripts/paths.py`).

| 자료 | 스크립트 | 비고 |
|---|---|---|
| `sgg_types.json` · `sido_types.json` | `build_types.py` | 입력 표는 `explore_typology.py`, 군집 라벨은 `typology_stability.py`, 취약·사회 위해는 `build_vuln.py` · `build_social.py` |
| `riskzone_by_sgg.json` | `build_riskzone.py` | 행안부 자연재해위험개선지구 원자료(AidPage `data/ref/sd/`, 공개하지 않음). 해제된 지구는 따로 셈 |
| `sgg_demo.json` | `build_sgg_demo.py` | 주민등록 인구 표(AidPage `.work_grid/`)의 시군구 총계 |
| `coastline_sgg.json` | `build_coastline.py <해안선.shp>` | 국립해양조사원 해안선 SHP(공공데이터포털 15083948, 121 MB)는 저장소에 없음. 길이 표는 `data/src/coastline/` |
| `sgg_type_specs.json` | `build_typology_specs.py` | 임계·단위를 바꾼 사양 |
| `data/src/typology/typology_sensitivity.json` | `typology_sensitivity.py` | 재표집 안정성 등 |
| `sgg_threshold.json` | `build_threshold.py` | 재해연보 원본·파생 CSV(`.work_yearbook/`, 공개하지 않음)가 있어야 함. 자치구 재정력은 `fetch_gu_fiscal.py`(KOSIS 키) |
| `sgg_ordin.json` | `build_ordin.py` | 국가법령정보 OPEN API 키 |
| `sgg_access.json` | `build_access_layer.py` → `access_top3_stats.py --write` | 보행 계산 엔진(`access_batch.py`)은 AidPage 저장소에 있음 |
| 신청자에게 주는 CSV | `export_atlas_data.py` | 이용 동의 뒤 제공 |

타입을 고쳤으면 `build_riskzone.py` · `build_sgg_demo.py` · `build_coastline.py` → `explore_typology.py` → `build_vuln.py` · `build_social.py` → `build_types.py` → `build_typology_specs.py` 순으로 돌립니다. `build_threshold.py`는 따로 돌립니다.
