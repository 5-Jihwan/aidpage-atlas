# -*- coding: utf-8 -*-
"""시군구 인구·세대 지표 — 행안부 주민등록 인구통계의 시군구 총계 행에서 바로 읽는다.

입력: .work_grid/jumin_{stat,age,1hh}_<시군구코드>_202607.csv (AidPage 폴더의 내려받은 원본, jumin.mois.go.kr, 열쇠 없이 받는 표)
출력: data/ref/sgg_demo.json — {source, basis, built, n, q, sgg:{code:{pop, hh, n_emd, e65, single, ealone, gun}}}
  e65 = 65세 이상 인구 ÷ 총인구 · single = 1인세대 ÷ 세대 · ealone = 65세 이상 1인세대 ÷ 세대

v1.5까지는 격자 칸에 붙은 읍면동 값을 더해 시군구 값을 만들었다(AidPage의 build_sgg_demo.py).
칸이 하나도 잡히지 않은 읍면동의 인구가 빠져 60곳의 인구가 총계보다 작았다(무안 −34%, 부산 동구 −23%, 전국 57만 명).
이 값이 인구밀도와 10만 명당 교통 사상자, 외국인주민·등록장애인·기초수급 비율의 분모였다."""
import csv, datetime, io, json, re
from paths import inp, out

YM = "202607"
num = lambda x: float(str(x).replace(",", "").strip() or 0)


def table(kind, code):
    rows = list(csv.reader(io.open(inp(".work_grid", f"jumin_{kind}_{code}_{YM}.csv"), encoding="cp949")))
    return rows[0], rows[1], rows[2:]  # 머리줄, 시군구 총계 행, 읍면동 행


def age65(header, row):
    """머리줄이 '_계_65~69세' … '_계_100세 이상'인 열의 합"""
    return sum(num(v) for h, v in zip(header, row) if (m := re.match(r".*_계_(\d+)(~\d+세| 이상|세 이상)", h)) and int(m.group(1)) >= 65)


def quantiles(vals):
    v = sorted(vals); pick = lambda q: v[min(len(v) - 1, int(round(q * (len(v) - 1))))]
    return {"p25": round(pick(0.25), 4), "p50": round(pick(0.5), 4), "p75": round(pick(0.75), 4), "n": len(v)}


idx = json.load(open(inp("data", "admin", "sgg_index.json"), encoding="utf-8"))
rows = {}
for s in idx:
    c = s["code"]
    _, tot, emd = table("stat", c)
    pop, hh = int(num(tot[1])), int(num(tot[2]))
    assert re.search(r"\((\d{5})00000\)", tot[0]), (c, tot[0])  # 첫 행이 시군구 총계인지
    assert pop == sum(int(num(r[1])) for r in emd), (c, "총계 행과 읍면동 합이 다르다")
    ah, at, _ = table("age", c); oh, ot, _ = table("1hh", c)
    assert int(num(at[1])) == pop, (c, "연령 표의 총인구가 다르다")
    rows[c] = {"pop": pop, "hh": hh, "n_emd": len(emd), "e65": round(age65(ah, at) / pop, 4),
               "single": round(num(ot[1]) / hh, 4), "ealone": round(age65(oh, ot) / hh, 4), "gun": s["name"].endswith("군")}
assert len(rows) == len(idx) == 256
doc = {"source": "행정안전부 주민등록 인구통계(jumin.mois.go.kr) 시군구 총계 행", "basis": f"{YM[:4]}-{YM[4:]}",
       "built": datetime.date.today().isoformat(), "n": len(rows),
       "q": {k: quantiles([r[k] for r in rows.values()]) for k in ("e65", "single", "ealone", "pop")}, "sgg": rows}
p = out("data", "ref", "sgg_demo.json")
json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("전국", sum(r["pop"] for r in rows.values()), "명 ·", len(rows), "곳 →", p)

