# -*- coding: utf-8 -*-
"""βU요약 — C2 갈래가 CP2 끝에 `_raw/peers/C2_CP2_βU요약.json` 을 짓는 도구.

왜 있는가
    판단 모형 J21(예측기간 무차입 베타)은 이 요약 파일을 첫 재료로 읽는다. 요약을 짓는 도구가 없어 갈래가 손으로 짓거나 빠뜨렸다.
    빠지면 J21 은 βU 표(`peers/βU_*.json`)를 바로 읽는데, 병합 표와 그 입력 표가 함께 있으면 갈린다며 확인 불가로 멈췄다.
하는 일
    `_raw/peers/βU_*.json` 을 모두 읽어 J21 과 같은 함수로 정본 표 하나를 고르고(`판단모형.βU표정본`), 그 표를 J21 과 같은 꼴로 줄여
    (`판단모형.βU표요약`) 요약 파일에 쓴다. 정본 고르기 차례: C1 `peers/핵심표본.json` 핵심[] 과 핵심 행이 같은 표 · 병합 표가 입력으로 삼은
    표는 뺌 · 그래도 갈리면 쓰지 않고 까닭을 찍는다(종료 1). 값을 고르지 않는다. βU 경로 선택은 J21 이 한다.
    요약은 C2 소유 산출이다. 갈래 안에서 βU 표를 다 낸 뒤 돌린다(갈래가 끝나면 발동장부가 지문을 남긴다).

    python 스크립트/βU요약.py [--폴더 <평가 폴더>] [--보기]

종료: 0 씀(또는 --보기) · 1 정본을 못 고름(βU 표 없음 · 갈림 · C1 명단과 맞는 표 없음) · 2 입력 오류
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

import 판단모형 as 판  # noqa: E402

요약이름 = "C2_CP2_βU요약.json"


def _읽기(p):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def 짓기(폴더):
    """돌려줌: (요약 dict 또는 None, 까닭 글 또는 None). 요약에는 정본 표 이름과 고른 차례 글을 함께 싣는다."""
    peers = os.path.join(폴더, "_raw", "peers")
    받은 = []
    for p in sorted(glob.glob(os.path.join(peers, "βU_*.json"))):
        이름 = "peers/" + os.path.basename(p)
        x = 판.βU표요약(이름, _읽기(p))
        if x[0] is not None:
            받은.append(x)
    if not 받은:
        return None, "βU 표(_raw/peers/βU_*.json)가 없다. 조립기(peer_조립 · peer_조립_us · peer_병합)를 --세율 로 먼저 돌린다"
    c1 = _읽기(os.path.join(peers, "핵심표본.json"))
    명단 = {판._βU행키(z) for z in (c1 or {}).get("핵심") or [] if isinstance(z, dict)} if isinstance(c1, dict) else set()
    명단.discard("")
    요, 까닭 = 판.βU표정본(받은, 명단)
    if 요 is None:
        return None, 까닭
    본 = {k: v for k, v in 요.items() if k != "_출처"}
    본.update({"도구": "βU요약.py", "정본": 요["_출처"],
              "정본까닭": "C1 핵심 명단과 핵심 행이 같은 βU 표 가운데 병합 표가 입력으로 삼은 표를 뺀 하나(판단모형.βU표정본)",
              "받은표": [x[0]["_출처"] for x in 받은]})
    return 본, None


def main(argv=None):
    ap = argparse.ArgumentParser(description="C2 βU 요약 파일(_raw/peers/C2_CP2_βU요약.json)을 짓는다")
    ap.add_argument("--폴더", default=None, help="평가 폴더(안 주면 환경변수 DCF_RUN_ROOT, 없으면 스크립트의 부모)")
    ap.add_argument("--보기", action="store_true", help="쓰지 않고 찍기만 한다")
    a = ap.parse_args(argv)
    폴더 = a.폴더 or os.environ.get("DCF_RUN_ROOT") or os.path.dirname(여기)
    if not os.path.isdir(os.path.join(폴더, "_raw")):
        print("입력 오류: %s 에 _raw 폴더가 없다" % 폴더)
        return 2
    요, 까닭 = 짓기(폴더)
    if 요 is None:
        print("요약을 짓지 못했다: %s" % 까닭)
        return 1
    글 = json.dumps(요, ensure_ascii=False, indent=1)
    if a.보기:
        print(글)
        return 0
    p = os.path.join(폴더, "_raw", "peers", 요약이름)
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(글 + "\n")
    print("썼다: _raw/peers/%s · 정본 %s · 핵심 표본 %s곳" % (요약이름, 요["정본"], 요["핵심"]["표본수"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
