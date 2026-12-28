# -*- coding: utf-8 -*-
"""자연재해위험개선지구 → 시군구별 7유형 집계. 지금 지정돼 있는 지구만 센다.

입력: data/ref/sd/riskzone.jsonl + riskzone2.jsonl (재난안전데이터공유플랫폼 DSSP-IF-00052·00775.
      AidPage 폴더의 로컬 원본이며 공개하지 않는다. 받으려면 플랫폼 키가 있어야 한다)
출력: data/ref/riskzone_by_sgg.json — {asof, src, types, by_sgg:{code:{n, flood, t:{"001":n,…}, rel:{"001":n,…}}}}
      n·flood·t = 현재 지정(해제일 RMV_YMD 없음), rel = 해제된 지구 수.

v1.5까지는 해제된 지구도 '지정'으로 셌다(침수 2,311곳 중 1,135곳, 붕괴 402곳 중 278곳이 해제).
자연재해대책법 제12조⑤는 정비가 끝난 지구의 지정을 해제하도록 하므로 '지정'이라고 적으려면 현재 것만 세야 한다.

유형 코드(DST_RSK_DSTRCT_TYPE_CD): 001 침수위험 · 002 붕괴위험 · 003 취약방재시설 · 004 고립위험 · 005 유실위험 · 006 해일위험 · 007 상습가뭄재해
집계 단위 = 플랫폼 지역코드 앞 5자리, 없으면 법정동 코드 앞 5자리. 두 파일은 관리번호 기준 중복 제거(합집합)."""
import collections, io, json, os
from paths import inp, out

TYPES = {"001": "침수위험", "002": "붕괴위험", "003": "취약방재시설", "004": "고립위험", "005": "유실위험", "006": "해일위험", "007": "상습가뭄재해"}
rows = {}
for fn in ("riskzone.jsonl", "riskzone2.jsonl"):
    for l in io.open(inp("data", "ref", "sd", fn), encoding="utf-8"):
        if not l.strip(): continue
        r = json.loads(l); k = r.get("DST_RSK_DSTRCT_MNG_NO") or (r.get("STDG_CD"), r.get("DST_RSK_DSTRCT_NM"), r.get("DSGN_YMD"))
        if k not in rows: rows[k] = r
        else:  # 한쪽 파일에만 있는 값(세부유형 등)은 채워 넣는다
            for f, v in r.items():
                if rows[k].get(f) in (None, "", "None") and v not in (None, "", "None"): rows[k][f] = v
idx = {s["code"] for s in json.load(open(inp("data", "admin", "sgg_index.json"), encoding="utf-8"))}
released = lambda r: str(r.get("RMV_YMD") or "None").strip() not in ("", "None")
ALIAS = {"41730": "41670", "44830": "44270"}  # 시로 승격하며 코드가 바뀐 곳: 여주군 → 여주시(2013), 당진군 → 당진시(2012)
by = {}; miss = 0; unassigned = collections.Counter()  # 구로 나눌 수 없는 시 단위 코드(천안 44130 등)와 코드 없는 행
for r in rows.values():
    cands = [ALIAS.get(c, c) for c in (str(r.get("DST_RSK_DSTRCT_RGN_CD") or "")[:5], str(r.get("STDG_CD") or "")[:5])]
    code = next((c for c in cands if c in idx), None)
    if not code:
        miss += 1
        if not released(r): unassigned[cands[0].strip() or cands[1].strip() or "?"] += 1
        continue
    t = str(r.get("DST_RSK_DSTRCT_TYPE_CD") or "").zfill(3)
    d = by.setdefault(code, {"t": collections.Counter(), "rel": collections.Counter()})
    d["rel" if released(r) else "t"][t] += 1
cur = collections.Counter(); rel = collections.Counter()
for d in by.values(): cur.update(d["t"]); rel.update(d["rel"])
assert sum(cur.values()) + sum(rel.values()) + miss == len(rows)
assert cur["001"] > 0 and rel["001"] > 0, "해제일 필드를 읽지 못했다"
doc = {"asof": "2026-08-27", "src": "행정안전부 자연재해위험개선지구(재난안전데이터공유플랫폼 DSSP-IF-00052·00775, 관리번호 기준 중복 제거)",
       "note": "n·flood·t는 현재 지정된 지구만, rel은 해제된 지구(자연재해대책법 제12조⑤)", "types": TYPES,
       "n_total": sum(cur.values()), "n_released": sum(rel.values()),
       "unassigned_current": dict(sorted(unassigned.items())),
       "by_sgg": {c: {"n": sum(d["t"].values()), "flood": d["t"]["001"], "t": dict(sorted(d["t"].items())), "rel": dict(sorted(d["rel"].items()))} for c, d in sorted(by.items())}}
p = out("data", "ref", "riskzone_by_sgg.json")
json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("rows", len(rows), "sgg", len(by), "unmapped", miss)
print("시군구에 붙이지 못한 현재 지구:", dict(unassigned))
print("현재", {TYPES[k]: v for k, v in sorted(cur.items()) if k in TYPES})
print("해제", {TYPES[k]: v for k, v in sorted(rel.items()) if k in TYPES})
print("wrote", p)
