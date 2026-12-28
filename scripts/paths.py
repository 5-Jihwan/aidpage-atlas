"""경로 규칙 — 산출은 이 저장소(ROOT)에 쓰고, 입력은 여기 있으면 여기 것을, 없으면 AidPage 저장소(AID) 것을 읽는다.

AidPage 저장소 위치: 환경변수 AIDPAGE_ROOT, 없으면 이 저장소 옆의 aidpage 또는 safepic 폴더.
격자(data/grid)·행정경계·인구·위험개선지구·재해연보처럼 AidPage 화면도 쓰는 자료는 옮기지 않고 읽기만 한다.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AID = os.environ.get("AIDPAGE_ROOT") or next(
    (p for p in (os.path.join(os.path.dirname(ROOT), n) for n in ("aidpage", "safepic")) if os.path.isdir(p)), "")


def out(*a):
    return os.path.join(ROOT, *a)


def inp(*a):
    p = os.path.join(ROOT, *a)
    if os.path.exists(p): return p
    assert AID, f"{os.path.join(*a)}: 이 저장소에 없고 AidPage 저장소도 못 찾음 — AIDPAGE_ROOT를 지정"
    return os.path.join(AID, *a)
