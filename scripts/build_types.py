"""AidPage Atlas — 지자체 타입 시스템(규칙 기반).

산출:
  data/ref/sgg_types.json   시군구 256: 주 타입(자연 위해)·사회 위해·특징·꼬리표·굵기(노출)·경계·상위분류 + 규칙 메타
  data/ref/sido_types.json  시도: 인구 가중 타입 분포(단일 타입 없음)

규칙 v1.6.0 (지금 쓰는 문구와 값은 meta.rules·meta.thresholds에 그대로 적힌다):
  자연 위해(주 타입) — 물: flood_r ≥ p75 또는 침수위험지구 밀도(/100km², 현재 지정) ≥ p75 / 산: ls_r ≥ p75 또는 slope ≥ p75 또는 붕괴위험지구 밀도 ≥ 지구가 있는 곳의 p75
              바다: 국가해안선 조사에서 해안선이 1 km 이상인 곳(coastal == 1) [부분 규칙 — 해일·태풍 세기 미반영]. 둘 이상 성립 → complex.
              하나도 성립하지 않으면 문턱 대비 비율이 가장 큰 위해를 근접(≥50%)·희미로 적는다(v1.4에서 '평온'을 없앰).
              (첫 실행의 절대 개수 규칙 ≥5·≥3은 면적 큰 군을 전부 '물'로 만들어 폐기)
  꼬리표 — 마름: 상습가뭄재해지구가 지금 한 곳 이상(v1.5에서 주 타입에서 뺌)
  사회 위해 — 교통: (사망+중상)/10만 ≥ 같은 행정유형 안 p75(통합시의 구는 시끼리)
  특징(서열 없음) — 노년: e65 ≥ p75 그리고 ealone ≥ p75 / 홀로: single ≥ p75 / 이방·돌봄·살림: 비율 ≥ p75 / 도심: dens ≥ p75 / 들: kind == '군' [근사]
  굵기(노출) — dens ≥ p75 이면 bold. 경계 — 임계 ±5% 안이면 edge 표기. 상위분류 — 행정유형 × 해안/내륙.
사분위는 시군구 256곳 전체에서 구한다(교통만 행정유형 안). 순위 숫자 없음. 표준화 초과치가 가장 큰 위해가 주 타입.

근거와 선례 (2026-12-29 원문 대조 뒤 고침 — 문헌이 말한 범위까지만 적는다):
  위해와 취약을 따로 적기        Tocchi·Pittore·Polese 2025 NHESS(위해를 뺀 취약 원형). Hincks·Carter·Connelly 2023 GEC(ECRT)는 위해·노출·취약 지표를 함께 군집한 분류라 '분리'의 근거로는 쓰지 않는다
  물(침수 기록·침수위험지구)    ECRT V12·V14(하천홍수·노출 인구); Klein 외 2024 ESPON-TITAN; 유은지·엄영호 2017 지방정부연구 20(4)(재해위험지구 수를 발생 가능성 변수로 씀)
  산(산사태 기록·경사·붕괴위험지구) ECRT V13·V22, class 7(산지=산사태). 시군구 평균 경사에 문턱을 둔 법령·지침은 찾지 못했다(급경사지법 시행령 제2조의 34도는 비탈면 하나의 기준)
  바다(해안선이 있는 곳, 부분 규칙) 해안선 = 약최고고조면에서 육지와 해수면의 경계(해양조사와 해양정보 활용에 관한 법률 제8조①3). 자료는 국립해양조사원 국가해안선 조사(2025-12-31 기준).
                                 바다와 닿는 행정구역을 해안으로 치는 선례: NOAA Coastal Shoreline Counties, Eurostat 해안 지역 유형(규정 (EU) 2017/2391)
  노년                           기초연금법 시행령 별표 2(지방자치단체 노인인구 비율 14%·20% 구간); 김강민·황철수 2024; Lee 2019 LGS
  홀로(1인세대)                  박현수·권설아 2024(지역안전지수 등급 계층에 대한 계수 B=1.18, 같은 표의 인구소멸지수 계수가 더 크다). 1인세대 비율과 재난 피해를 직접 이은 실증은 찾지 못했다
  도심 · 굵기                    Tocchi 2025 1단 범주(도시화·인구 규모); ECRT 노출 축; Lee 2019. 시군구 평균 밀도에 댈 공인 문턱은 없다(도시화 정도 DEGURBA의 1,500명/km²는 1 km² 격자 기준)
  들('군' 근사)                  Tocchi 2025 농촌 원형; Chang 2018. 법정 농촌은 읍·면 지역이다(농업·농촌 및 식품산업 기본법 제3조제5호)
  상대 문턱                      같은 유형 안에서 견주어 구간을 나누는 방식은 「안전지수 운영 및 활용 지침」(행정안전부예규 제259호) 제8조가 쓴다(시·군·구 그룹별 10·25·30·25·10%). 이 도감에서 그렇게 하는 것은 교통뿐이고 물·산·특징은 256곳을 한데 놓고 견준다. 상위 25%라는 값은 이 도감이 정했다
  경계 ±5% · 근접 50%            이 도감이 정한 표시 폭이다. Tate 2012는 지표 구성·변환·가중의 민감도를 다루며 이 폭의 근거는 아니다
  복합(위해 2개 이상)            ECRT class 1·3(다중 위해)
  합치지 않고 순위를 내지 않음   이 도감의 선택이다. 합성 지수의 가중·합산 민감도는 Greco 외 2019, Spielman 외 2020(SoVI)이 다룬다
  '기록 없음 ≠ 안전'             침수흔적도 성격; ECRT class 8("위해 온화"도 클래스로 명명)
"""
from __future__ import annotations

import csv
import datetime as _dt
import io
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from paths import ROOT, inp  # 입력은 여기 없으면 AidPage 저장소에서 읽는다(scripts/paths.py)
P = lambda *a: os.path.join(ROOT, *a)  # noqa: E731
# 받아 둔 기록의 범위 — 격자(AidPage data/grid)를 만든 때의 분량. 격자를 다시 만들면 함께 고친다
# by_sido = 받아 둔 17,000건을 법정동 코드로 센 값(2026-12-29, 지금 시·도 코드로 옮김: 광주·전남 → 12, 강원 51, 전북 52). 2023년 이후 기록은 0건이다
COVERAGE = {"flood": {"got": 17000, "total": 38003, "years": "2002~2022", "src": "행안부 침수흔적도 전국판(서울 밖)", "seoul": "서울시 침수흔적도 2010~2025",
                      "by_sido": {"11": 18, "12": 1825, "26": 367, "27": 0, "28": 28, "30": 90, "31": 356, "36": 15, "41": 4052, "43": 4477, "44": 405, "47": 1157, "48": 2006, "50": 718, "51": 730, "52": 756}},
            "landslide": {"n": 9656, "years": "2020~2023", "no_data_sido": ["11", "26", "28"]}}
assert sum(COVERAGE["flood"]["by_sido"].values()) == COVERAGE["flood"]["got"]
from paths import AID
_fm = os.path.join(AID, "data", "ref", "sd", "flood.meta.json") if AID else ""  # AidPage 저장소의 수집 상태 파일(없으면 건너뜀)
if _fm and os.path.exists(_fm):  # 나머지를 받아 격자를 다시 만들면 여기서 멈춘다 — COVERAGE와 화면 문구(m.note·dict.foot·cov.flood)를 다시 세어 고칠 것
    assert json.load(open(_fm, encoding="utf-8")).get("next_page") == 18, "침수흔적도 수집 상태가 바뀜: COVERAGE.flood를 다시 세어 고칠 것"
RZ_MODE = os.environ.get("RZ_MODE", "pos")  # all | pos | tag (docs/14 §7)
VERSION = "v1.6.0-20261229-" + RZ_MODE  # v1.6.0: 위험개선지구는 현재 지정만·인구 분모 총계·교통 비교 집단·경사와 1인세대 p75·바다는 국가해안선 조사, v1.5.0: 마름을 주 타입에서 빼고 꼬리표로, v1.4.2: 정읍 교통 값 복구(9월 인구 누락 잔여), v1.4.1: 정읍 복구 256곳
EDGE = 0.05  # 임계 ±5%

rows = list(csv.DictReader(io.open(inp("data", "src", "typology", "sgg_typology_explore_20260903.csv"), encoding="utf-8")))
rz = json.load(open(inp("data", "ref", "riskzone_by_sgg.json"), encoding="utf-8"))["by_sgg"]
coast = json.load(open(inp("data", "ref", "coastline_sgg.json"), encoding="utf-8"))["sgg"]  # build_coastline.py
demo = json.load(open(inp("data", "ref", "sgg_demo.json"), encoding="utf-8"))
# v1.2: 취약 3종(외국인주민·등록장애인·기초수급, scripts/build_vuln.py) — 없는 시군구(2026 개편 인천·화성 등)는 None → 해당 부 타입 판정 생략
vuln = json.load(open(P("data", "ref", "sgg_vuln.json"), encoding="utf-8")).get("sgg", {})
# v1.3 초안: 사회 위해(교통·화재, scripts/build_social.py) — 두 번째 위해 슬롯 재료. 없으면 빈 dict
try:
    _soc = json.load(open(P("data", "ref", "sgg_social.json"), encoding="utf-8")); social = _soc.get("sgg", {}); SOC_TH = _soc.get("meta", {}).get("thresholds_kind", {})
except Exception: social = {}; SOC_TH = {}
SOCIAL = [("traffic_r", "교통"), ("fire_r", "화재")]
idx = {s["code"]: s for s in json.load(open(inp("data", "admin", "sgg_index.json"), encoding="utf-8"))}
_missing = sorted(set(idx) - {r["code"] for r in rows})  # 전수 확인(docs/57 C1): 탐색 CSV·인구 프로필에서 빠진 시군구는 타입도 빠진다
assert not _missing, f"[build_types] sgg_index {len(idx)} vs 탐색 CSV {len(rows)} — 빠짐: {[(c, idx[c]['name']) for c in _missing]} (build_sgg_demo → explore_typology 재실행)"
labels = {r["code"]: r for r in csv.DictReader(io.open(inp("data", "src", "typology", "sgg_typology_labels_20260904.csv"), encoding="utf-8"))}


def pct(vals, q=75):
    v = [float(x) for x in vals if x is not None]
    return float(np.percentile(v, q)) if v else None  # 빈 지표(예: 화재 미확보)는 None — NaN은 JSON을 깨뜨려 앱이 타입 전체를 잃는다(09-06)


def near(v, thr, rel=EDGE):
    return thr > 0 and abs(v - thr) <= rel * thr


def exceed(v, thr, sd):
    return (v - thr) / sd if sd > 0 else 0.0


def classify(m, th, sd, kind, coastal, skind=None):  # skind = 교통 값을 견줄 집단(통합시의 구는 '시')
    """m: dict(flood_r, ls_r, slope, e65, ealone, single, dens, rzf, rzo). th: p75 thresholds. sd: std per metric.
    rzf/rzo = 침수위험개선지구·기타(붕괴 등) 지구 수 / 100km² (시군구만; 행정동은 0). 반환 dict(primary, secondary, complex, bold, edge, hazards, scores)"""
    haz = {}; basis = None
    # v1.1(09-04 스크리닝): 물은 '이력' 성립인지 '지정(위험개선지구 밀도)' 성립인지 basis로 구분 — 이력 0인 물 타입이 절반(40/74)이었다
    if m["flood_r"] >= th["flood_r"] or (th["rzf"] > 0 and m["rzf"] >= th["rzf"]):
        haz["물"] = max(exceed(m["flood_r"], th["flood_r"], sd["flood_r"]), exceed(m["rzf"], th["rzf"], sd["rzf"]) if th["rzf"] > 0 else -9)
        basis = "history" if m["flood_r"] >= th["flood_r"] else "zone"
    # v1.1: 잔여 위험지구 밀도(rzo, 6유형 혼합)는 '산' 판정에서 제외(39곳이 이것 하나로 성립) — 유형 코드 분리 후 붕괴지구만 복귀.
    #       v1.6: 경사도 p75. p80으로 둘 근거가 없었다(p75 ±5% 안 20곳, p80 ±5% 안 19곳으로 몰림도 같음).
    # v1.2: 위험개선지구 7유형 분리(build_riskzone.py) → 붕괴위험지구 밀도(rzc)만 '산'에 복귀(v1.1에서 뺐던 6유형 혼합 rzo 대체)
    s_basis = None
    # 지정 지구(붕괴·해일·가뭄) 기여 — RZ_MODE: all(전국 p75, z/SD) / pos(보유지 p75 초과분만) / tag(주 타입 미반영)
    def zone_strength(key):
        v = m.get(key) or 0.0
        if RZ_MODE == "tag" or v <= 0: return None
        if RZ_MODE == "pos":
            q, sdp = th.get(key + "_pos", 0), sd.get(key + "_pos", 0)
            return (v - q) / sdp if (q > 0 and sdp > 0 and v >= q) else None
        return (v / sd[key]) if sd.get(key, 0) > 0 else None
    zc = zone_strength("rzc")
    if m["ls_r"] >= th["ls_r"] or m["slope"] >= th["slope"] or zc is not None:
        cand = [exceed(m["ls_r"], th["ls_r"], sd["ls_r"]), exceed(m["slope"], th["slope"], sd["slope"])]
        if zc is not None: cand.append(zc)
        haz["산"] = max(cand)
        s_basis = "history" if m["ls_r"] >= th["ls_r"] else "slope" if m["slope"] >= th["slope"] else "zone"  # 무엇으로 성립했는지(기록 > 경사 > 지정)
    if coastal == 1:
        zs = zone_strength("rzs")
        haz["바다"] = zs if zs is not None else 0.0  # 지구 없음/미달 = 접촉만(강도 0)
    # v1.5(2026-10-12 결정): 마름은 주 타입에서 뺀다 — 해당 지역이 4곳뿐이라 타입으로 세우기에 불안정했다(typology_sensitivity.py).
    #   상습가뭄재해지구(위험개선지구 유형 007)가 한 곳이라도 지정된 시군구에 꼬리표로만 남긴다. 지정 여부는 사실이라 임계가 필요 없다.
    tags = ["마름"] if (m.get("rzd") or 0) > 0 else []
    primary = max(haz, key=haz.get) if haz else "평온"
    # v1.4(사용자 09-07): 빈 범주('평온') 폐지 — 성립한 위해가 없으면 기준 대비 비율이 가장 큰 위해를 '근접'(≥50%)·'희미'(<50%)로 적는다.
    #   hazards·scores는 비워 두어 "성립"과 구분하고, 굵게(노출)는 적용하지 않는다. 바다는 해안 접촉이 곧 성립이라 근접 후보에 없다.
    lean = None
    if not haz:
        def ratio(v, thr):
            return (float(v) / float(thr)) if (v is not None and thr) else None
        def best(*xs):
            xs = [x for x in xs if x is not None]
            return max(xs) if xs else 0.0
        cand = {"물": best(ratio(m.get("flood_r"), th.get("flood_r")), ratio(m.get("rzf"), th.get("rzf"))),
                "산": best(ratio(m.get("ls_r"), th.get("ls_r")), ratio(m.get("slope"), th.get("slope")), ratio(m.get("rzc"), th.get("rzc_pos")))}
        top = max(cand, key=cand.get); r = cand[top]
        lean = dict(type=top, r=round(min(r, 0.999), 3), deg="근접" if r >= 0.5 else "희미", cand={k: round(min(v, 0.999), 3) for k, v in cand.items()})
        primary = top
    # 부 타입: 취약 → 구조
    # v1.2: 이방(외국인주민 비율)·돌봄(등록장애인 비율)·살림(기초생활보장 수급권자 비율) 추가 — 국내 재난약자 표준 3종(docs/16). 우선순위는 고정(취약 → 구조)
    vq = lambda k: m.get(k) is not None and th.get(k) is not None and m[k] >= th[k]
    if m["e65"] >= th["e65"] and m["ealone"] >= th["ealone"]:
        secondary = "노년"
    elif m["single"] >= th["single"]:  # v1.6: p75로 통일(v1.1~v1.5는 p80)
        secondary = "홀로"
    elif vq("foreign_r"):
        secondary = "이방"
    elif vq("disabled_r"):
        secondary = "돌봄"
    elif vq("basic_r"):
        secondary = "살림"
    elif m["dens"] >= th["dens"]:
        secondary = "도심"
    elif kind == "군":
        secondary = "들"
    else:
        secondary = None
    edge = []
    if near(m["flood_r"], th["flood_r"]): edge.append("물")
    if near(m["ls_r"], th["ls_r"]) or near(m["slope"], th["slope"]): edge.append("산")
    if th["rzf"] > 0 and near(m["rzf"], th["rzf"]): edge.append("물")
    if near(m["e65"], th["e65"]) or near(m["ealone"], th["ealone"]): edge.append("노년")
    if near(m["single"], th["single"]): edge.append("홀로")
    for k, nm in (("foreign_r", "이방"), ("disabled_r", "돌봄"), ("basic_r", "살림")):
        if m.get(k) is not None and th.get(k) and near(m[k], th[k]): edge.append(nm)
    if near(m["dens"], th["dens"]): edge.append("도심")
    if th.get("rzc_pos", 0) > 0 and (m.get("rzc") or 0) > 0 and near(m["rzc"], th["rzc_pos"]): edge.append("산")
    # v1.3 초안: 사회 위해 슬롯 — 같은 규칙(전국 p75, 표준화 초과치 최강, ±5% 경계)
    # v1.3: 임계 = 같은 행정유형(군/시/구) 내 p75 (docs/14 §8 (e), KIPA 2017 동일유형 내 상대등급)
    soc = {}; soc_q = {}
    for k, nm_ in SOCIAL:
        q = (SOC_TH.get(k) or {}).get(skind or kind) or {}
        if m.get(k) is None or not q.get("p75"): continue
        soc_q[k] = q["p75"]
        if m[k] >= q["p75"]: soc[nm_] = (m[k] - q["p75"]) / (q.get("sd") or 1.0)
        if near(m[k], q["p75"]): edge.append(nm_)
    social_t = max(soc, key=soc.get) if soc else None
    # v1.3: '특징' = 임계를 넘는 인구사회·구조 요소 전부(서열 없음). secondary는 그중 첫째(우선순위 고정, 호환용)
    traits = []
    if m["e65"] >= th["e65"] and m["ealone"] >= th["ealone"]: traits.append("노년")
    if m["single"] >= th["single"]: traits.append("홀로")
    for k, nm_ in (("foreign_r", "이방"), ("disabled_r", "돌봄"), ("basic_r", "살림")):
        if vq(k): traits.append(nm_)
    if m["dens"] >= th["dens"]: traits.append("도심")
    if kind == "군": traits.append("들")
    return dict(social=social_t, social_scores={k: round(v, 2) for k, v in soc.items()}, social_q=soc_q, traits=traits, tags=tags, primary=primary, secondary=secondary, complex=len(haz) >= 2, bold=(lean is None and m["dens"] >= th["dens"]), lean=lean,
                edge=sorted(set(edge)), hazards=sorted(haz, key=haz.get, reverse=True), scores={k: round(v, 2) for k, v in haz.items()},
                basis=("lean" if lean else (basis if primary == "물" else s_basis if primary == "산" else None)))


def label(t):
    s = t["primary"] + ("(지정)" if t.get("basis") == "zone" else f"({t['lean']['deg']})" if t.get("lean") else "") + "·" + (t["secondary"] or "—")
    if t["bold"]: s += "(굵게)"
    if t["complex"]: s += "[복합]"
    return s


# ───────── 시군구 ─────────
METRICS = ["flood_r", "ls_r", "slope", "e65", "ealone", "single", "dens", "rzf", "rzo", "rzc", "rzs", "rzd", "foreign_r", "disabled_r", "basic_r", "traffic_r", "fire_r"]
for r in rows:  # 위험개선지구 밀도(/100km²) — 절대 개수는 면적 큰 군에 몰려 '물'을 과대 판정했다(v0 첫 실행 교훈)
    z = rz.get(r["code"], {}); fl = int(z.get("flood", 0)); area = max(float(r["area"]), 1.0)
    r["rzf"] = fl / area * 100; r["rzo"] = (int(z.get("n", 0)) - fl) / area * 100
    zt = z.get("t", {}); r["rzc"] = int(zt.get("002", 0)) / area * 100; r["rzs"] = int(zt.get("006", 0)) / area * 100; r["rzd"] = int(zt.get("007", 0)) / area * 100
    vv = vuln.get(r["code"], {})
    for k in ("foreign_r", "disabled_r", "basic_r"): r[k] = vv.get(k)
    ss = social.get(r["code"], {})
    for k in ("traffic_r", "fire_r"): r[k] = ss.get(k)
    r["skind"] = ss.get("kind") or r["kind"]; r["scity"] = ss.get("traffic_city")
M = {v: [float(r[v]) for r in rows if r[v] is not None] for v in METRICS}
TH = {v: pct(M[v]) for v in METRICS}
SD = {v: (float(np.std(M[v])) if M[v] else 0.0) for v in METRICS}
for k in ("rzc", "rzs", "rzd"):  # pos 모드: 해당 유형 지구 보유 시군구만의 p75·sd
    posv = [x for x in M[k] if x > 0]
    TH[k + "_pos"] = pct(posv) if posv else 0.0; SD[k + "_pos"] = float(np.std(posv)) if posv else 0.0
sgg_out, pair, prim_cnt, cross = {}, Counter(), Counter(), defaultdict(Counter)
for r in rows:
    code = r["code"]; m = {v: (None if r[v] is None else float(r[v])) for v in METRICS}
    z = rz.get(code, {}); fl = int(z.get("flood", 0)); other = int(z.get("n", 0)) - fl
    t = classify(m, TH, SD, r["kind"], int(r["coastal"]), r["skind"])
    upper = f"{r['kind']}·{'해안' if int(r['coastal']) else '내륙'}"
    sgg_out[code] = dict(name=r["name"], sido=idx.get(code, {}).get("sido", r["sido"][:2] if r["sido"] else ""), kind=r["kind"], social_kind=r["skind"], social_city=r["scity"], upper=upper, **t, label=label(t),
                         metrics=dict(flood_r=m["flood_r"], ls_r=m["ls_r"], slope=round(m["slope"], 2), e65=m["e65"], ealone=m["ealone"], single=m["single"], dens=m["dens"], rz_flood=fl, rz_other=other, rzf=round(m["rzf"], 2), rzo=round(m["rzo"], 2), rz_t=z.get("t", {}), rz_rel=z.get("rel", {}), foreign_conc=vuln.get(code, {}).get("foreign_conc"), coast_km=float(r.get("coast_km") or 0) or None, coast_basis=(coast.get(code) or {}).get("basis"), rzc=round(m["rzc"], 2), rzs=round(m["rzs"], 2), rzd=round(m["rzd"], 2), foreign_r=m["foreign_r"], disabled_r=m["disabled_r"], basic_r=m["basic_r"], traffic_r=m.get("traffic_r"), fire_r=m.get("fire_r"), traffic_q=t.get("social_q", {}).get("traffic_r"), fire_q=t.get("social_q", {}).get("fire_r"), pop=int(float(r["pop"]))))
    pair[(t["primary"], t["secondary"] or "—")] += 1; prim_cnt[t["primary"]] += 1
    cross[t["primary"]][labels.get(code, {}).get("cluster_tag", "?")] += 1

_cf = COVERAGE["flood"]; assert (_cf["by_sido"]["43"] + _cf["by_sido"]["41"]) / _cf["got"] >= .5 and _cf["by_sido"]["27"] == 0  # 아래 caveat의 「충북·경기가 절반, 대구 0건」
_ns = [float(r["flood_r"]) for r in rows if not r["code"].startswith("11")]  # 서울 밖
_est = [v for v in sgg_out.values() if not v.get("lean")]
_nb = sum(1 for v in _est if v["primary"] == "바다"); _nbs = sum(1 for v in _est if v["primary"] == "바다" and (v["scores"].get("바다") or 0) > 0)
_nm = sum(1 for v in _est if v["primary"] == "산"); _nms = sum(1 for v in _est if v["primary"] == "산" and v.get("basis") == "slope")
meta = dict(version=VERSION, built=_dt.date.today().isoformat(), unit="sgg", n=len(sgg_out),
            thresholds={k: (round(v, 6) if v is not None else None) for k, v in TH.items()}, fixed_thresholds={"edge_rel": EDGE, "emd_ls_r_floor": 0.02},
            rules={"primary": f"[v1.6/{RZ_MODE}] 물: flood_r≥p75 or 침수위험지구 밀도(rzf,/100km², 현재 지정된 지구만)≥p75 (basis=history|zone) / 산(basis=history|slope|zone): ls_r≥p75 or slope≥p75 or 붕괴위험지구(rzc, 모드 규칙) / 바다: 해안선이 있는 시·군·구(국립해양조사원 국가해안선 조사 2025-12-31 기준, coast_km≥1), 강도=해일위험지구(rzs, 모드 규칙; 없으면 0=접촉만) — 모드: all=전국p75·z/SD, pos=보유지 p75 초과분만, tag=주 타입 미반영 / 하나도 없으면 근접·희미(lean); 둘 이상→complex; 표준화 초과치 최강이 주 타입 — 선례: ECRT(Hincks 2023) V9·V12·V13·V14·V18·V22, ESPON-TITAN(Klein 2024), 유은지·엄영호 2017(재해위험지구 수), Chang 2018(해안)",
                   "social": "[v1.3] 두 번째 위해 슬롯 — 교통: (사망+중상)/10만 명 ≥ 같은 행정유형(군/시/구) 내 p75(통합시의 구는 시 전체 값이라 시 문턱과 견줌, social_kind), 강도=(값-p75)/유형 내 sd / 화재: 자료 확보 시 동일 / 둘 이상→최강 — 선례: 안전지수 운영 및 활용 지침(행정안전부예규 제259호) 제8조(시·군·구 그룹 안 상대 등급)",
                   "tags": "[v1.5] 꼬리표 — 마름: 상습가뭄재해지구(위험개선지구 유형 007)가 지금 한 곳 이상 지정된 시군구. 주 타입·복합·근접 판정에 쓰지 않는다. v1.4까지는 주 타입이었으나 해당 지역이 4곳뿐이라 불안정해 내렸다",
                   "traits": "[v1.3] '특징' = 서열 없는 묶음: 노년(e65≥p75 & ealone≥p75)·홀로(single≥p75)·이방(foreign_r≥p75)·돌봄(disabled_r≥p75)·살림(basic_r≥p75)·도심(dens≥p75)·들(kind=='군') 중 해당 전부. 낙인 완화를 위해 '취약·약점'이라 부르지 않는다(사용자 결정 09-05)",
                   "secondary": "[v1.2, 호환용] traits의 첫째(노년→홀로→이방→돌봄→살림→도심→들 고정 순) — 선례: 김강민·황철수 2024(노년), Tocchi 2025 1단 범주(도심·농촌)",
                   "lean": "[v1.4] 위해 타입이 하나도 성립하지 않으면(구 평온) 기준 대비 비율(값/임계)이 가장 큰 위해를 주 타입으로 적고 근접(≥50%)·희미(<50%) 꼬리표를 붙인다. hazards·scores는 비움, 굵게 미적용 — 표시 폭(50%)은 이 도감이 정한 값", "bold": "dens≥p75 (노출 대리) — 위해 타입이 근접·희미이면 미적용 — 근거: ECRT 노출 축, Chang 2018 해안 거주 %, Lee 2019 빈도×규모", "edge": "임계 ±5% 이내 타입 — 표시 폭은 이 도감이 정한 값", "upper": "행정유형(구/시/군) × 해안/내륙 — 선례: Tocchi 2025 상위=범주형 구조, 안전지수 운영 및 활용 지침 제8조(시·군·구 그룹)",
                   "threshold_basis": "지표마다 시군구 256곳의 p75(교통은 같은 행정유형 안). 상위 25%라는 값은 이 도감이 정했다. 같은 유형 안에서 견주어 구간을 나누는 방식의 선례는 안전지수 운영 및 활용 지침(행정안전부예규 제259호) 제8조이고, 이 도감에서 그렇게 하는 것은 교통뿐이다. 물·산·특징은 256곳을 한데 놓고 견준다. 지표를 합치지 않고 순위를 내지 않는 것은 이 도감의 선택이다(합성 지수의 민감도: Greco 외 2019; Spielman 외 2020)",
                   "literature": "scripts/build_types.py 머리말 「근거와 선례」"},
            sources={"flood_r,ls_r,slope,dens": "data/grid(행안부 침수흔적도·산사태 발생이력, Copernicus GLO-30) (data/src/typology/sgg_typology_explore_20260903.csv)",
                     "coastal,coast_km": "해양수산부 국립해양조사원 국가해안선 조사 「지자체별 해안선 길이」·「해안선」 SHP(2025-12-31 기준) (coastline_sgg.json, build_coastline.py)",
                     "e65,ealone,single,pop": "행안부 주민등록 2026-07 (sgg_demo.json)", "rz_flood,rz_other,rz_t,rzc,rzs,rzd": "행안부 자연재해위험개선지구 7유형, 현재 지정된 지구만 (riskzone_by_sgg.json, build_riskzone.py, asof 2026-08-27)",
                     "foreign_r": "행안부 2024 지방자치단체 외국인주민 현황(2024-11-01), 같은 통계의 총인구 대비. foreign_conc = 집중거주지역 기준(1만 명 이상 또는 5% 이상) 해당 여부(통합시의 구는 시 전체로 판정)", "disabled_r": "복지부 등록장애인 현황(2024-12-31) ÷ 주민등록 2026-07", "basic_r": "한국사회보장정보원 복지사업 시군구별 수급권자 현황(2025-12, 기초생활보장 맞춤형급여) ÷ 주민등록 2026-07 (sgg_vuln.json)"},
            coverage=COVERAGE, caveats=["자연재해위험개선지구는 지금 지정된 지구만 센다. 정비가 끝나 해제된 지구는 세지 않는다(자연재해대책법 제12조⑤). 시 단위 코드만 있어 구로 나누지 못한 현재 지구 15곳(천안 9곳 등)은 빠져 있다", "기록 없음 ≠ 안전: 침수·산사태 기록은 조사되고 남겨진 것만 담는다",
                     f"침수 기록: 서울은 서울시 침수흔적도(2010~2025년), 그 밖은 행안부 침수흔적도 전국판 {_cf['total']:,}건 가운데 받아 둔 {_cf['got']:,}건이다(2026-12 기준). 받아 둔 기록은 {_cf['years']}년 것이고 2023년 이후는 없다. 충북·경기가 절반이고 대구로 적힌 기록은 0건이다. 최근 호우 피해 지역이 물로 나오지 않을 수 있고, 다 받으면 문턱과 판정이 달라진다. 문턱 {TH['flood_r'] * 100:.2f}%는 서울을 넣은 값이고 서울 밖 {len(_ns)}곳만으로는 {pct(_ns) * 100:.2f}%다. 서울과 그 밖은 자료와 칸 크기가 달라 값을 그대로 견줄 수 없고, 서울 25개 구가 모두 물로 나오는 것은 이 때문이다",
                     "산사태 기록: 2020~2023년 9,656지점이고 83%가 2020년이다. 서울·부산·인천 지점은 이 자료에 없다",
                     "물·산은 여러 지표 가운데 하나만 넘어도 성립한다. 지표마다 상위 25%이지만 물과 산이 각각 시군구의 25%라는 뜻은 아니다",
                     "지구 밀도는 지구 수를 행정구역 전체 면적으로 나눈 값이라 좁은 자치구에서 높고 넓은 시·군에서 낮게 나온다. 침수위험지구와 붕괴위험지구 수는 카드 근거 줄에 따로 적는다",
                     "'들'은 행정구역이 군인 곳이다. 법정 농촌은 읍·면 지역(농업·농촌 및 식품산업 기본법 제3조제5호)이라 읍·면이 있는 시는 빠지고 도시화된 군도 들어가는 근사치다",
                     "'바다'는 국가해안선 조사에서 해안선이 있는지만 본다(해일·태풍의 세기 미반영). 한강·임진강 하구의 하천 구간(파주)과 방조제 안쪽 호수(시화호 쪽 안산 상록구)에는 해안선이 없다. 통합시의 구와 2026년에 개편된 인천의 구는 시·구의 공식 값을 나눠 실었다",
                     "'산'의 지정 근거 = 붕괴위험지구(유형 002)만 사용(v1.2, 6유형 혼합 proxy 폐기)",
                     "등록장애인·기초수급 비율의 분모(주민등록 2026-07)는 원천 시점(2024-12·2025-12)과 다르다. 외국인주민 비율은 같은 통계의 총인구(2024-11-01)로 나눈다",
                     "2026 개편 지역(인천 제물포·영종·검단·서해구, 화성시 4구 등)은 취약 3종 원천에 없어 이방·돌봄·살림 판정 생략",
                     "지표마다 전국 시군구 상위 25%를 문턱으로 쓰는 상대 판정이다(교통은 같은 행정유형 안). 다른 지역 값이 바뀌면 판정도 달라지며 순위가 아니다",
                     "타입으로 다루는 위해는 침수, 산사태·비탈면 붕괴, 해안, 가뭄(지정 지구 꼬리표), 교통사고다. 강풍·대설·폭염·한파·지진·산불·화재는 타입에 넣지 않았다",
                     "주 타입은 문턱을 가장 크게 넘은 위해다. 피해가 가장 컸던 위해와 다를 수 있고, 문턱이나 지구 수가 조금 바뀌면 달라진다. 근접·희미는 지표 값이 문턱의 몇 %인지를 적은 것이고 위험 등급이나 예보가 아니다",
                     f"주 타입이 바다인 {_nb}곳 가운데 해일위험지구 밀도가 기준을 넘어 세기가 붙은 곳은 {_nbs}곳이고 나머지는 해안선이 있다는 사실만 뜻한다. 주 타입이 산인 {_nm}곳 가운데 {_nms}곳은 평균 경사로만 성립했다",
                     "교통사고 값은 2025년 한 해 자료다. 외국인주민 집중거주지역 기준은 통합시를 시 하나로 보고 판정한다(공식 집계와 같은 단위)"])
# 전국 합산 비교값(같은 자료) — Atlas 막대 근거 줄 '공인 기준 없음 · 전국 n%'(docs/63 §2). 세대 비율은 세대 가중, 나머지는 인구 가중.
def _nat(k, wkey):
    num = den = 0.0
    for c, v in sgg_out.items():
        x, w = v["metrics"].get(k), (demo["sgg"].get(c, {}).get("hh") if wkey == "hh" else v["metrics"].get("pop"))
        if x is not None and w: num += x * w; den += w
    return round(num / den, 4) if den else None
meta["nat"] = {k: _nat(k, w) for k, w in (("ealone", "hh"), ("single", "hh"), ("disabled_r", "pop"), ("basic_r", "pop"), ("traffic_r", "pop"))}
json.dump({"meta": meta, "sgg": sgg_out}, open(P("data", "ref", "sgg_types.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# ───────── 시도 분포 ─────────
sido = defaultdict(lambda: {"pop": 0, "primary": Counter(), "secondary": Counter(), "social": Counter(), "n": 0, "names": set()})
for code, s in sgg_out.items():
    sd = str(s["sido"]); pop = s["metrics"]["pop"]
    d = sido[sd]; d["pop"] += pop; d["n"] += 1; d["primary"][s["primary"] + (f"({s['lean']['deg']})" if s.get("lean") else "")] += pop; d["secondary"][s["secondary"] or "—"] += pop; d.setdefault("social", Counter())[s.get("social") or "—"] += pop
    d["names"].add(idx.get(code, {}).get("sido_name", ""))
sido_out = {k: dict(name=sorted(x for x in v["names"] if x), n_sgg=v["n"], pop=v["pop"],
                    primary_pct={t: round(c / v["pop"] * 100, 1) for t, c in v["primary"].most_common()},
                    secondary_pct={t: round(c / v["pop"] * 100, 1) for t, c in v["secondary"].most_common()},
                    social_pct={t: round(c / v["pop"] * 100, 1) for t, c in v.get("social", Counter()).most_common()}) for k, v in sido.items()}
json.dump({"meta": dict(version=VERSION, built=meta["built"], unit="sido", note="시군구 타입의 인구 가중 분포(%). 시도에 단일 타입을 붙이지 않는다.", caveats=meta["caveats"]), "sido": sido_out},
          open(P("data", "ref", "sido_types.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# ───────── 리포트 ─────────
print(f"[types] {VERSION} sgg={len(sgg_out)} sido={len(sido_out)}")
print("thresholds(p75 sgg):", {k: (round(v, 3) if v is not None else None) for k, v in TH.items()})
print("\n(a) 주×부 타입 쌍 빈도 (시군구)")
for (p, s), c in pair.most_common(): print(f"  {p}·{s:<3s} {c:4d}")
print("\n(b) 주 타입 개수:", dict(prim_cnt), "| 복합:", sum(1 for s in sgg_out.values() if s["complex"]), "| 굵게:", sum(1 for s in sgg_out.values() if s["bold"]), "| 경계 있음:", sum(1 for s in sgg_out.values() if s["edge"]))
soc_cnt = Counter(v.get("social") or "—" for v in sgg_out.values()); soc_pair = Counter((v["primary"], v.get("social") or "—") for v in sgg_out.values())
print("\n(b2) 사회 위해 슬롯(v1.3 초안):", dict(soc_cnt), "| 주×사회 상위:", soc_pair.most_common(8))
print("\n(c) 주 타입 × k-means 군집(09-03)")
tags = sorted({t for c in cross.values() for t in c})
print("  " + " | ".join(f"{t[:14]:>14s}" for t in tags))
for p in ["물", "산", "바다"]:
    print(f"  {p:<4s}" + " | ".join(f"{cross[p].get(t, 0):14d}" for t in tags))
print("\n(b4) v1.5 꼬리표 마름:", sorted(v["name"] for v in sgg_out.values() if v.get("tags")))
print("\n(b3) v1.4 근접·희미(구 평온):", Counter(f"{v['primary']}({v['lean']['deg']})" for v in sgg_out.values() if v.get("lean")))
print("\n(d) 예시")
ex = ["52720", "11500", "11620", "41115", "48860", "12850", "51820", "26350", "47130", "36110", "11680", "41111"]
for c in ex:
    if c in sgg_out: s = sgg_out[c]; print(f"  {s['name']:<10s} {s['label']:<16s} upper={s['upper']} edge={s['edge']} hz={s['scores']}")
for f in ("sgg_types.json", "sido_types.json"): print(f"  {f}: {os.path.getsize(P('data', 'ref', f)) // 1024} KB")
