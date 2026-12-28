"""바다(해안) 판정 자료 — 국립해양조사원 국가해안선 조사(2025-12-31 기준).

입력
  data/src/coastline/khoa_coastline_length_20251231.csv
      공공데이터포털 「해양수산부 국립해양조사원_지자체별 해안선 길이_20251231」(data.go.kr/data/15083949, 이용허락범위 제한 없음)을
      UTF-8로 다시 저장한 것. 73개 시·군·구와 「기타」 한 줄(지자체에 배정되지 않은 도서부).
  해안선 SHP(data.go.kr/data/15083948, 121 MB, EPSG:5186) — 저장소에 싣지 않는다. 경로를 인자로 준다.
산출
  data/ref/coastline_sgg.json — Atlas 단위별 해안선 길이(km).
      basis = official: 공식 표의 값 그대로 / split: 공식 표의 시·구 값을 Atlas 단위에 나눠 실은 값

공식 표는 2025년 말 행정구역으로 적혀 있다. Atlas 단위가 그보다 잘게 나뉜 곳(통합시의 구, 2026년에 개편된 인천·화성의 구)은
SHP에서 통계에 반영된 구간(GRP_STA = Y)을 50 m 조각으로 잘라, 같은 시·구에 속한 Atlas 단위 가운데 가장 가까운 곳에 싣고
합이 공식 값과 같도록 맞춘다. 나눠 실은 값이 1 km에 못 미치면 경계 파일 오차로 보고 해안으로 치지 않는다(explore_typology.py).

실행: python scripts/build_coastline.py <해안선.shp>
"""
import csv, datetime, io, json, os, sys

import geopandas as gpd
import numpy as np
import shapely

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import inp, out

SIDO = {"부산광역시": "26", "인천광역시": "28", "울산광역시": "31", "경기도": "41", "강원특별자치도": "51", "충청남도": "44",
        "전북특별자치도": "52", "전라남도": "12",  # Atlas 경계 파일은 전남광주통합특별시(12)
         "경상북도": "47", "경상남도": "48", "제주특별자치도": "50"}
# 2026-07-01 인천 개편(인천광역시 제물포구·영종구 및 검단구 설치 등에 관한 법률): 중구 → 제물포구·영종구, 동구 → 제물포구, 서구 → 서해구·검단구
RENAMED = {("28", "중구"): ["28125", "28155"], ("28", "동구"): ["28125"], ("28", "서구"): ["28275", "28290"]}

units = gpd.read_file(inp("data", "admin", "kr_sgg.geojson")).to_crs(5186).set_index("code")
official = [(r[0].strip(), r[1].strip(), float(r[2]), float(r[3]), float(r[4]))
            for r in csv.reader(io.open(inp("data", "src", "coastline", "khoa_coastline_length_20251231.csv"), encoding="utf-8-sig")) if r and r[0].strip() != "지자체"]
other = next(r for r in official if r[0] == "기타"); official = [r for r in official if r[0] != "기타"]
assert len(official) == 73 and all(r[0] in SIDO for r in official), len(official)

shp = gpd.read_file(sys.argv[1], encoding="cp949").explode(index_parts=False)
assert shp.crs.to_epsg() == 5186, shp.crs
shp = shp[shp["GRP_STA"] == "Y"]  # 통계에 반영된 구간만(다리·강하구 구간 제외)


def split(lines, polys):
    """해안선을 50 m 조각으로 잘라 가장 가까운 다각형에 싣는다 → 다각형별 길이 비율, 조각에서 다각형까지 가장 먼 거리(m)"""
    xy, ix = shapely.get_coordinates(shapely.segmentize(lines, 50), return_index=True)
    same = ix[1:] == ix[:-1]
    a, b = xy[:-1][same], xy[1:][same]
    d = np.column_stack([shapely.distance(shapely.points((a + b) / 2), p) for p in polys])
    w = np.bincount(d.argmin(axis=1), weights=np.hypot(*(b - a).T), minlength=len(polys))
    return w / w.sum(), float(d.min(axis=1).max())


km, basis, log = {}, {}, []
for sido, sgg, tot, nat, art in official:
    sd = SIDO[sido]
    in_sd = units[units["sido_code"] == sd]
    kids = RENAMED.get((sd, sgg)) or list(in_sd.index[in_sd["name"] == sgg]) or (list(in_sd.index[in_sd["name"].str.startswith(sgg)]) if sgg.endswith("시") else [])
    assert kids, (sido, sgg)
    if len(kids) == 1:
        c = kids[0]; share = [1.0]
        basis[c] = "official" if c not in km and units.at[c, "name"] == sgg else "split"
    else:
        lines = shp[shp["SGG_NAM"] == f"{sido} {sgg}"].geometry.values
        got = float(shapely.length(lines).sum()) / 1000
        assert abs(got - tot) / tot < 0.01, (sido, sgg, got, tot)  # SHP 길이가 공식 표와 1% 안에서 맞는지
        share, far = split(lines, [units.at[c, "geometry"] for c in kids])
        for c in kids: basis[c] = "split"
        log.append(f"{sido} {sgg} {tot} km → " + ", ".join(f"{units.at[c, 'name']} {tot * s:.2f}" for c, s in zip(kids, share)) + f" (조각에서 경계까지 최대 {far / 1000:.1f} km)")
    for c, s in zip(kids, share): km[c] = km.get(c, 0.0) + tot * s

assert abs(sum(km.values()) - sum(r[2] for r in official)) < 0.01
coastal = {c for c, v in km.items() if v >= 1}
for c in ("51210", "51820", "51830", "41570", "28710"): assert c in coastal, c           # 속초·고성(강원)·양양·김포·강화 = 해안
for c in ("41480", "41800", "51780", "51790", "51800", "51810"): assert c not in coastal, c  # 파주·연천·철원·화천·양구·인제 = 해안선 없음
json.dump({"meta": {"source": "해양수산부 국립해양조사원 국가해안선 조사 「지자체별 해안선 길이」(2025-12-31 기준, 공공데이터포털 15083949)와 「해안선」 SHP(15083948)",
                    "asof": "2025-12-31", "built": datetime.date.today().isoformat(), "n_official": len(official), "n_units_1km": len(coastal),
                    "unassigned_km": other[2], "split": log,
                    "note": "official = 공식 표의 값. split = 공식 표의 시·구 값을 Atlas 단위에 나눠 실은 값(해안선 조각을 가장 가까운 단위에 배정, 합은 공식 값과 같음). 해안선은 약최고고조면 기준이며 하천 구간과 방조제 안쪽 호수는 들어가지 않는다"},
           "sgg": {c: {"km": round(v, 2), "basis": basis[c]} for c, v in sorted(km.items())}},
          open(out("data", "ref", "coastline_sgg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(f"[coastline] official {len(official)}곳 {sum(r[2] for r in official):.2f} km + 기타 {other[2]} km → Atlas 단위 {len(km)}곳, 1 km 이상 {len(coastal)}곳")
print("\n".join(log))
print("1 km 미만:", [(units.at[c, "name"], round(v, 2)) for c, v in km.items() if v < 1])
