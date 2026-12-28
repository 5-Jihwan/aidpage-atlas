"""도감 '국가 지원 문턱' 층 + '기록된 결과' 층 — data/ref/sgg_threshold.json (docs/24 §5-1·5-2).

입력(로컬 전용 .work_yearbook/, gitignore):
  fiscal/fiscal_index_3yr_avg.csv  지방재정365 보통교부세 산정내역 → 시·군 재정력지수 3년 평균(연도 X = X-2..X 평균)
  thresholds.csv                   규정 제5조① 국고지원 기준·시행령 제69조① 선포 기준 연혁(체계 A~D)
  subsidy_sgg_coded.csv            재해연보 국고지원(우심) 시군구 2012~2024 (334행)
  declarations_coded.csv           재해연보 특별재난지역 선포 2012~2024 (350행, 시군구·읍면동 단위)
  data/ref/yearbook/woosim_sgg.json 2024 연보 4-4.6 시군구별 우심피해 10년(공개 파일)
출력: data/ref/sgg_threshold.json — 코드별 { fi3, fi_years, band, thr{sub,decl,emd}, fi_unit, records{...} }

단위 규칙: 재정력지수·국고지원·선포는 '시' 단위. 일반구가 있는 통합시(수원·창원 등 14곳)는 도감이 구 단위이므로
  시의 값을 모든 구에 붙이고 fi_unit='parent'로 표시한다. 광역시 자치구·제주(행정시)는 교부세 산정에서 본청에
  합산돼 지수가 없다 → fi3=null (KOSIS 확보 후 채움).
현행 문턱 = 체계 D(2024-11-19~). 사건연도 Y의 구간은 (Y-3~Y-1) 평균이므로 2026년 사건 = 2023~2025 평균 = csv year 2025.
예측 아님: 기록은 연보에 인쇄된 사실만 옮긴다.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import defaultdict
from datetime import date

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

from paths import ROOT, inp  # 입력은 여기 없으면 AidPage 저장소에서 읽는다(scripts/paths.py)
W = inp(".work_yearbook")  # 재해연보 원본·파생 CSV — 로컬 전용, AidPage 폴더에 둔다
OUT = os.path.join(ROOT, "data", "ref", "sgg_threshold.json")
FISCAL_YEAR = "2025"  # 2023~2025 평균 → 2026년 사건에 적용

SIDO_SHORT = {"서울": "11", "전남": "12", "광주": "12", "부산": "26", "대구": "27", "인천": "28", "대전": "30", "울산": "31",
              "세종": "36", "경기": "41", "충북": "43", "충남": "44", "경북": "47", "경남": "48", "제주": "50", "강원": "51", "전북": "52"}
METRO = ("11", "26", "27", "28", "30", "31", "12")


def rd(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> int:
    idx = json.load(open(inp("data", "admin", "sgg_index.json"), encoding="utf-8"))
    types = json.load(open(os.path.join(ROOT, "data", "ref", "sgg_types.json"), encoding="utf-8"))["sgg"]
    by_code = {str(s["code"]): s for s in idx}
    codes = sorted(set(by_code) | set(types))

    # ── 문턱 체계 D(현행) ──
    bands = []
    for r in rd(os.path.join(W, "thresholds.csv")):
        if r["effective_from"] == "2024-11-19":
            bands.append({"lo": float(r["band_low"]), "hi": float(r["band_high"]) if r["band_high"] else None,
                          "sub": float(r["subsidy_threshold_eok"]), "decl": float(r["declaration_threshold_eok"]), "emd": float(r["emd_threshold_eok"])})
    bands.sort(key=lambda b: b["lo"])
    assert len(bands) == 5, bands

    def band_of(v):
        for i, b in enumerate(bands):
            if v >= b["lo"] and (b["hi"] is None or v < b["hi"]):
                return i
        return None

    # ── 이름 → 코드 (시 단위 → 구 단위 확장) ──
    def find_codes(sido_short, name):
        sido = SIDO_SHORT.get(sido_short)
        if not sido:
            return []
        exact = [c for c, s in by_code.items() if s["sido"] == sido and s["name"] == name]
        if exact:
            return exact
        return [c for c, s in by_code.items() if s["sido"] == sido and s["name"].startswith(name)]

    def expand(c):
        """연보·재정 코드(시 단위) → 도감 코드 목록. 시 코드가 도감에 없으면 같은 4자리 접두의 구들로."""
        if c == "JEJU":  # 연보가 제주를 도 단위로 적는 사건 → 두 행정시에 함께 붙인다(rec_unit=parent)
            return ["50110", "50130"]
        if c in by_code:
            return [c]
        return [k for k in by_code if k[:4] == c[:4]]

    # ── 재정력지수 ──
    fi, fi_unit, fi_years, miss = {}, {}, {}, []
    rows_f = rd(os.path.join(W, "fiscal", "fiscal_index_3yr_avg.csv"))
    # 기본 2025(2023~25 평균). 시도 이관 등으로 2025 행이 없는 곳(군위 2023-07 대구 편입)은 2026 행(2024~26 평균)으로 보완.
    for year in (FISCAL_YEAR, str(int(FISCAL_YEAR) + 1)):
        for r in rows_f:
            if r["year"] != year:
                continue
            cs = find_codes(r["sido"], r["sgg_name"])
            if not cs:
                miss.append((year, r["sido"], r["sgg_name"]))
                continue
            for c in cs:
                if c in fi:
                    continue
                fi[c] = float(r["fiscal_index_3yr"])
                fi_unit[c] = "self" if len(cs) == 1 else "parent"
                fi_years[c] = r["years_used"]
    if miss:
        print("fiscal unmatched:", miss)
    # 자치구(광역시) — scripts/fetch_gu_fiscal.py 가 KOSIS에서 받아 둔 CSV가 있으면 2023~2025 평균으로 채운다(없으면 건너뜀)
    gu_csv = os.path.join(W, "fiscal", "gu_fiscal_index.csv")
    if os.path.exists(gu_csv):
        acc = defaultdict(list)
        for r in rd(gu_csv):
            if str(r["year"])[:4] in ("2023", "2024", "2025"):
                acc[r["code"]].append(float(r["fiscal_index"]))
        for c, vs in acc.items():
            if c not in fi and vs:
                fi[c] = round(sum(vs) / len(vs), 4); fi_unit[c] = "self"; fi_years[c] = "2023-2025 (KOSIS 자치구)"
        print(f"gu fiscal (KOSIS): {len(acc)} districts")

    # ── 기록: 국고지원 / 선포 / 우심피해 ──
    sub, dec = defaultdict(list), defaultdict(list)
    for r in rd(os.path.join(W, "subsidy_sgg_coded.csv")):
        c = r["code"]
        if not c:
            continue
        for t in expand(c):
            sub[t].append({"y": int(r["year"]), "p": r["event_period"], "ev": r["event_name"], "dmg_k": int(r["damage_thousand_krw"] or 0)})
    for r in rd(os.path.join(W, "declarations_coded.csv")):
        c = r["code"]
        if not c:
            continue
        for t in expand(c):
            dec[t].append({"y": int(r["year"]), "p": r["event_period"], "ev": r["event_name"], "date": r["declaration_date"], "emd": r["emd_or_blank"] or None})
    woo = json.load(open(inp("data", "ref", "yearbook", "woosim_sgg.json"), encoding="utf-8"))
    ws = defaultdict(lambda: {"n": 0, "dmg_k": 0, "years": {}})
    for r in woo["rows"]:
        if r.get("level") != "sgg" or not r.get("code"):
            continue
        for t in expand(r["code"]):
            if r["year"] == "총괄":
                ws[t]["n"] = r["n"]
                ws[t]["dmg_k"] = r["dmg_k"]
            else:
                ws[t]["years"][r["year"]] = [r["n"], r["dmg_k"]]

    out = {}
    for c in codes:
        s = by_code.get(c, {})
        v = fi.get(c)
        b = band_of(v) if v is not None else None
        name = s.get("name", "")
        missing = None
        if v is None:
            if s.get("sido") in METRO and name.endswith("구"):
                missing = "gu"
            elif s.get("sido") == "50":
                missing = "jeju"
            else:
                missing = "unknown"
        out[c] = {
            "fi3": v, "fi_years": fi_years.get(c), "band": b,
            "thr": {"sub": bands[b]["sub"], "decl": bands[b]["decl"], "emd": bands[b]["emd"]} if b is not None else None,
            "fi_unit": fi_unit.get(c),
            "parent": (name.split("시")[0] + "시") if fi_unit.get(c) == "parent" else ("제주특별자치도" if c in ("50110", "50130") else None),
            "rec_unit": "parent" if (fi_unit.get(c) == "parent" or c in ("50110", "50130")) else "self",
            "fi_missing": missing,
            "records": {
                "subsidy": sorted(sub.get(c, []), key=lambda x: (x["y"], x["p"])),
                "decl": sorted(dec.get(c, []), key=lambda x: (x["y"], x["p"])),
                "woosim": ws.get(c),
            },
        }
    n_fi = sum(1 for x in out.values() if x["fi3"] is not None)
    meta = {
        "version": "thr-v1-" + date.today().isoformat(),
        "built": date.today().isoformat(),
        "rule": {
            "sub": "자연재난 구호 및 복구 비용 부담기준 등에 관한 규정 제5조①(금액은 2024-11-19 이후 발생한 재난부터 적용 · 현행 규정 2025-11-27 공포, 2025-11-28 시행)",
            "decl": "재난 및 안전관리 기본법 시행령 제69조①(시·군·구 = 국고지원 기준금액의 2.5배 초과 / 읍·면·동 = 국고지원 대상인 시·군·구 안에서 국고지원 기준금액의 1/4 초과). 요건을 넘으면 대통령이 선포할 수 있다(법 제60조).",
            "fi": "재정력지수 = 기준재정수입액 ÷ 기준재정수요액, 최근 3년 평균. 시·군은 지방교부세법 기준(행정안전부 보통교부세 산정내역, 지방재정365), 자치구는 조정교부금 산정 기준(규정 제5조②)",
        },
        "bands": bands, "fiscal_year": FISCAL_YEAR, "fiscal_years_used": "2023-2025",
        "history": "재해연보 2012~2024 (국고지원·특별재난지역 선포), 2024 연보 4-4.6 우심피해 2015~2024",
        "n": len(out), "n_fiscal": n_fi,
        "n_subsidy_rows": sum(len(x["records"]["subsidy"]) for x in out.values()),
        "n_decl_rows": sum(len(x["records"]["decl"]) for x in out.values()),
        "caveats": [
            "문턱은 '피해금액이 기준 이상이면 국고지원(우심) 대상'이라는 규정의 금액 기준이다. 실제 대상 여부는 조사로 확정한 피해금액으로 정해지며 Atlas는 판정하지 않는다.",
            "문턱과 견주는 피해금액은 주택, 농경지·염전, 농림시설·농작물·산림작물, 축산 시설과 가축, 어선·어망·어구, 수산 시설과 수산생물, 소상공인·중소기업 사업장 시설, 공공시설의 복구·입식 대상 피해다(규정 제5조의2①, 사업장 시설은 2025-11-28 이후 발생한 재난부터). 2023-06-12까지는 농작물·동산·공장 피해를 뺐다. 카드의 금액은 재해연보 인쇄값 그대로다.",
            "문턱에 못 미친 재난은 국고지원에서 빠지고 지방자치단체가 지방비로 복구 계획을 세워 시행할 수 있다(규정 제8조). 같은 재난에서 다른 시·군·구가 문턱을 넘으면 못 미친 곳에도 국고가 지원될 수 있다(제5조③).",
            "기록된 사건에는 그때의 금액이 적용됐다(2012-04-10부터 18~42억 원, 2023-06-13부터 20~44억 원, 2024-11-19 이후 발생한 재난부터 26~57억 원). 지금 문턱과 견주지 않는다.",
            "'최근 3년'은 2023~2025년 보통교부세 산정내역으로 계산했다. 행정안전부가 적용한 구간표는 확인하지 못했으므로 구간 경계 가까운 곳은 실제 적용 구간과 다를 수 있다.",
            "일반구가 있는 시(수원·창원 등)는 시 단위 값이 모든 구에 같이 붙는다(fi_unit=parent).",
            "자치구의 재정력지수는 조정교부금 산정에 쓰는 기준재정수입액÷기준재정수요액이고(규정 제5조②), 제주는 도 전체가 한 단위다(제5조①). 두 값을 아직 확보하지 못해 72곳의 금액을 비워 두었다.",
            "국고지원·선포 기록은 재해연보에 인쇄된 사건만이며 예측이 아니다. 연보 판마다 표기가 다른 사례 6건은 원본 CSV note 참조.",
        ],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "sgg": out}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {OUT}: n={len(out)} fiscal={n_fi} subsidy_rows={meta['n_subsidy_rows']} decl_rows={meta['n_decl_rows']} size={os.path.getsize(OUT) // 1024}KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
