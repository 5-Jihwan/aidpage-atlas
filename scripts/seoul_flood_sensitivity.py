"""서울 침수 기록 민감도(docs/57 §7 P3) — 서울 25개 구의 침수 이력을 서울시 침수흔적도 대신 행안부 전국판으로만 셌을 때 타입이 바뀌는가.

배경: 서울 격자는 서울시 침수흔적도(OA-15636, 2010~2025)를, 나머지 시군구는 행안부 전국 침수흔적도를 쓴다.
     서울 기록이 더 촘촘해 25개 구가 모두 '물'로 판정된다(caveat). 같은 자료로 맞추면 어떻게 되는지 본다.
방법: 서울 격자 칸(data/grid/11*.geojson)마다 전국판 폴리곤(data/ref/sd/flood.jsonl, 3857)과 닿는지 다시 세어
     flood_r를 바꾸고, 임계(전국 p75)를 다시 구해 256곳을 분류한다. build_grid_nation과 같은 판정(intersects).
입력은 AidPage 저장소(전국판 원본은 로컬 전용 data/ref/sd/). 출력: data/src/typology/seoul_flood_sensitivity.json

전제: 전국판 파일을 끝까지 받은 상태여야 비교가 된다. flood.meta.json에 done이 없으면 결과에 경고(caveat)를 남긴다.
"""
from __future__ import annotations

import io
import json
import os
import sys
from collections import Counter

import geopandas as gpd
from shapely import wkt as shp_wkt
from shapely.geometry import shape

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from paths import ROOT, inp  # noqa: E402

P = lambda *a: os.path.join(ROOT, *a)  # noqa: E731
src = io.open(P("scripts", "typology_sensitivity.py"), encoding="utf-8").read()
ns: dict = {"__file__": P("scripts", "typology_sensitivity.py"), "__name__": "typology_sensitivity_prefix"}
exec(compile(src.split("base, TH0 = run()")[0], "typology_sensitivity_prefix", "exec"), ns)
rows, run, MV, key_primary = ns["rows"], ns["run"], ns["MV"], ns["key_primary"]

fl = []
with open(inp("data", "ref", "sd", "flood.jsonl"), encoding="utf-8") as f:
    for l in f:
        g = json.loads(l).get("GEOM")
        if not g or g == "None": continue
        try: fl.append(shp_wkt.loads(g))
        except Exception: continue  # noqa: BLE001  build_grid_nation과 같이 깨진 WKT는 건너뜀
flood = gpd.GeoSeries(fl, crs=3857); sidx = flood.sindex
print(f"전국판 침수 폴리곤 {len(flood)}")

nat = {}
for r in rows:
    if not r["code"].startswith("11"): continue
    feats = json.load(open(os.path.join(inp("data", "grid"), r["code"] + ".geojson"), encoding="utf-8"))["features"]
    cells = gpd.GeoSeries([shape(x["geometry"]) for x in feats], crs=4326).to_crs(3857)
    hit = sum(1 for c in cells if len(sidx.query(c, predicate="intersects")))
    seoul_hit = sum(1 for x in feats if x["properties"].get("flood_hist_n"))
    nat[r["code"]] = dict(name=r["name"], n=len(feats), seoul=round(seoul_hit / len(feats), 4), nation=round(hit / len(feats), 4), csv=round(float(r["flood_r"]), 4))
assert len(nat) == 25, len(nat)
bad = [c for c, v in nat.items() if abs(v["seoul"] - v["csv"]) > 0.002]
assert not bad, f"서울시 자료로 다시 센 비율이 타입 입력과 다름: {[(c, nat[c]) for c in bad]}"

base, TH0 = run()
rows2 = [dict(r, flood_r=nat[r["code"]]["nation"]) if r["code"] in nat else r for r in rows]
MV2 = {c: (dict(m, flood_r=nat[c]["nation"]) if c in nat else m) for c, m in MV.items()}
alt, TH1 = run(sample_rows=rows2, metrics_override=MV2)
lab = lambda t: t["primary"] + (f"({t['lean']['deg']})" if t.get("lean") else "")  # noqa: E731
chg = {c: [lab(base[c]), lab(alt[c])] for c in base if (base[c]["primary"], bool(base[c].get("lean"))) != (alt[c]["primary"], bool(alt[c].get("lean")))}
names = {r["code"]: r["name"] for r in rows}
meta = json.load(open(inp("data", "ref", "sd", "flood.meta.json"), encoding="utf-8"))
out = dict(note="서울 flood_r만 행안부 전국판으로 바꿔 임계를 다시 구한 결과. 나머지 입력·규칙은 기준과 같음.",
           caveat=None if meta.get("done") else f"전국판 파일이 {len(flood)}/{meta.get('total')}건뿐(내려받기 미완료) — 비교로 쓰지 말 것", n_flood_polygons=len(flood), n_flood_total=meta.get("total"),
           threshold_flood_r=dict(base=round(TH0["flood_r"], 4), alt=round(TH1["flood_r"], 4)),
           seoul=nat, seoul_primary=dict(base=dict(Counter(lab(base[c]) for c in nat)), alt=dict(Counter(lab(alt[c]) for c in nat))),
           changed={c: dict(name=names[c], base=v[0], alt=v[1]) for c, v in chg.items()},
           n_changed=dict(seoul=sum(1 for c in chg if c in nat), elsewhere=sum(1 for c in chg if c not in nat)),
           national_primary=dict(base=dict(Counter(key_primary(t) for t in base.values())), alt=dict(Counter(key_primary(t) for t in alt.values()))))
json.dump(out, open(P("data", "src", "typology", "seoul_flood_sensitivity.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if out["caveat"]: print("⚠", out["caveat"])
print("침수 이력 임계(전국 p75):", out["threshold_flood_r"])
print("서울 25구 침수 칸 비율 — 서울시 자료 / 전국판:")
for c, v in sorted(nat.items()): print(f"  {v['name']:<6s} {v['seoul'] * 100:5.1f}% / {v['nation'] * 100:5.1f}%   {lab(base[c])} → {lab(alt[c])}")
print("서울 주 타입:", out["seoul_primary"]); print("바뀐 곳:", out["n_changed"], {v['name']: (v['base'], v['alt']) for v in out['changed'].values() if True})
print("전국 주 타입:", out["national_primary"])
