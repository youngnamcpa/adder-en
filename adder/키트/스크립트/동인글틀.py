# -*- coding: utf-8 -*-
"""동인글틀: 동인 지도 · 동인진단 · 17번 시트 글의 언어별 틀(templates/<언어>/동인글.json · 2026-12-03 영어판 17번).

틀 파일의 구획
  지도 · 설계   동인지도짓기 · 설계시트가 그 언어로 문장을 짓는 틀(자리표시 {이름} · str.format). 한국어판은 종전 글과 글자까지 같다
  노드          노드 열쇠(원가줄1 · 운전자본.매출채권)를 시트에 보일 말. 열쇠 자체는 바꾸지 않는다(동인 지도의 키)
  선택키 · 선택값  가정 `구조` 의 키 이름과 값(산식 · 물량단위원가)을 보일 말. 없으면 그대로 둔다
  진단          동인진단의 한국어 문장 꼴(ko 파일) 과 그 언어의 꼴(같은 키). 동인진단은 한국어 문장을 그대로 짓고, 낼 때
                문장마다 ko 꼴에 맞대어 그 언어의 글을 덧붙인다(`옮김`). 꼴의 자리표시 {이름} 은 아무 글에 맞고, 맞은 글은
                한글이 없으면 그대로, 있으면 다시 옮긴다(낱말 · 꼴). {이름:목록} 은 「 · 」 로 나눠 하나씩 옮긴다.
                {이름:짧은} 은 마디 구분(「 · 」 「 \u2014 」 「 / 」)이 없는 글에만 맞는다(동인 이름처럼 짧은 자리가 마디를 삼키지 않게).
                {이름:그대로} 는 옮기지 않는다(파일 이름 · 원문 인용처럼 한국어로 두는 자료)
  낱말          진단 꼴 안에 드는 한국어 낱말(동인 이름 · 성격 · 산식 값)
옮기지 못한 문장은 그 언어 글을 달지 않는다. 시트는 한국어 글을 그대로 둔다(지어내지 않는다). 못 옮긴 문장은 `못` 에 모은다.

영어이름(가정경로): 가정 곁 `_raw/요약원고.en.json` 의 「이름」 {한국어 이름: 영어 말}. 매출 구분 · 원가 줄 · 설비 이름의 영어 말이다
(가정_스키마.md 「요약원고」). 붓기가 영어판에서 이름 칸 · 도구 글 · 17번 글에 쓴다. 없는 이름은 한국어 그대로다.
"""
from __future__ import annotations

import io
import json
import os
import re

여기 = os.path.dirname(os.path.abspath(__file__))
틀파일 = "동인글.json"
_한글 = re.compile("[ㄱ-ㆎ가-힣]")
_자리 = re.compile(r"\{([^{}:]+)(?::([^{}]+))?\}")
_틀들 = {}


def 한글있나(s):
    return isinstance(s, str) and bool(_한글.search(s))


def 틀(언어="ko", 키트=None):
    """templates/<언어>/동인글.json(없으면 빈 사전). 한 번 읽은 것은 다시 읽지 않는다."""
    뿌리 = 키트 or os.path.join(여기, "..")
    열쇠 = (os.path.abspath(뿌리), 언어)
    if 열쇠 not in _틀들:
        곳 = os.path.join(뿌리, "templates", 언어, 틀파일)
        try:
            with io.open(곳, encoding="utf-8") as f:
                _틀들[열쇠] = json.load(f)
        except (OSError, ValueError):
            _틀들[열쇠] = {}
    return _틀들[열쇠]


def 언어들(키트=None):
    """한국어 밖에 이 틀이 있는 언어들(templates/<언어>/동인글.json)."""
    뿌리 = os.path.join(키트 or os.path.join(여기, ".."), "templates")
    try:
        return sorted(l for l in os.listdir(뿌리) if l != "ko" and os.path.isfile(os.path.join(뿌리, l, 틀파일)))
    except OSError:
        return []


def 시트말(언어, 키트=None):
    """templates/<언어>/시트라벨.json 의 「글」 · 「붓기」.「글」 {한국어 글: 그 언어 글}(생성기 · 붓기가 시트 글을 입힌 사전). 없으면 빈 사전."""
    곳 = os.path.join(키트 or os.path.join(여기, ".."), "templates", 언어, "시트라벨.json")
    try:
        with io.open(곳, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}
    낸 = dict(d.get("글") or {})
    낸.update((d.get("붓기") or {}).get("글") or {})
    return 낸


class 말:
    """한 언어의 「지도」 · 「설계」 틀로 글을 짓는다. 한국어 틀에 없는 키는 오류(한국어판이 그 틀로 선다)."""

    def __init__(self, 언어="ko", 키트=None):
        self.언어 = 언어
        self.ko = 틀("ko", 키트)
        self.t = 틀(언어, 키트) if 언어 != "ko" else self.ko

    def __call__(self, 구획, 키, **값):
        글 = (self.t.get(구획) or {}).get(키)
        if 글 is None:
            글 = self.ko[구획][키]            # 그 언어에 틀이 없으면 한국어 틀(한국어로 남는다)
        return 글.format(**값)

    def 낱(self, 구획, v):
        """「노드」 · 「선택키」 · 「선택값」 같은 낱말 사전으로 옮긴다. 없으면 그대로."""
        if self.언어 == "ko" or not isinstance(v, str):
            return v
        return (self.t.get(구획) or {}).get(v, v)


def _괄호맞음(v):
    """둥근 괄호가 짝을 이루는가(닫는 괄호가 먼저 오지 않고 수가 같다)."""
    n = 0
    for ch in v:
        n += 1 if ch == "(" else (-1 if ch == ")" else 0)
        if n < 0:
            return False
    return n == 0


class 옮김:
    """「진단」 꼴로 한국어 문장을 그 언어로 옮긴다(맞는 꼴이 없으면 None)."""

    def __init__(self, 언어="en", 키트=None):
        ko, t = 틀("ko", 키트), 틀(언어, 키트)
        self.언어 = 언어
        self.낱말 = 시트말(언어, 키트)            # 생성기 시트 글 사전(가정 이름 · 줄 이름의 그 언어 말) 위에 이 틀의 낱말
        self.낱말.update(t.get("낱말") or {})
        self.꼴 = []
        말꼴 = t.get("진단") or {}
        for 키, k in (ko.get("진단") or {}).items():
            if 키 not in 말꼴 or not isinstance(k, str):
                continue
            조, i = [], 0                        # [글자, (자리, 종류), 글자, …, 글자]. 자리 사이 글자가 비면 그 꼴은 쓰지 않는다
            for m in _자리.finditer(k):
                조 += [k[i:m.start()], (m.group(1), m.group(2) or "")]
                i = m.end()
            조.append(k[i:])
            if any(not 조[j] for j in range(2, len(조) - 1, 2)) or not "".join(조[0::2]):
                continue
            self.꼴.append((len("".join(조[0::2])), 키, 조, 말꼴[키]))
        self.꼴.sort(key=lambda x: -x[0])
        self._기억 = {}
        self.못 = []

    def 글(self, s):
        """글 하나 전체를 옮긴다. 한글이 없으면 그대로 · 낱말 · 꼴 차례. 못 옮기면 None."""
        if not isinstance(s, str):
            return None
        if not 한글있나(s):
            return s
        if s in self.낱말:
            return self.낱말[s]
        if s in self._기억:
            return self._기억[s]
        self._기억[s] = None                 # 같은 글로 되돌아오는 꼴을 막는다
        낸 = None
        for _n, _키, 조, 말꼴 in self.꼴:
            값 = self._맞춤(s, 조)
            if 값 is not None:
                낸 = 말꼴.format(**값)
                break
        self._기억[s] = 낸
        return 낸

    def _맞춤(self, s, 조):
        """꼴 조각(글자 · 자리 번갈아)에 s 를 맞춘다. 자리마다 다음 글자가 나오는 모든 곳을 차례로 해 보고(되짚기),
        자리 글이 옮겨지는 첫 맞춤의 {자리: 옮긴 글}. 없으면 None."""
        if len(조) == 1:
            return {} if s == 조[0] else None
        if not s.startswith(조[0]) or not s.endswith(조[-1]) or len(s) < len(조[0]) + len(조[-1]):
            return None
        끝 = len(s) - len(조[-1])

        def 가(i, 위치, 값):
            if i >= len(조) - 1:
                return 값 if 위치 == len(s) else None
            n, 종류 = 조[i]
            뒤글 = 조[i + 1]
            후보 = [끝] if i + 1 == len(조) - 1 else []
            if not 후보:
                j = s.find(뒤글, 위치 + 1)
                while 0 <= j <= 끝:
                    후보.append(j)
                    j = s.find(뒤글, j + 1)
            for j in 후보:
                if j <= 위치:
                    continue
                v = s[위치:j]
                if n in 값:
                    if 값[n][0] != v:
                        continue
                    t = 값[n][1]
                else:
                    t = self._값(v, 종류)
                    if t is None:
                        continue
                r = 가(i + 2, j + len(뒤글), dict(값, **{n: (v, t)}))
                if r is not None:
                    return r
            return None
        r = 가(1, len(조[0]), {})
        return None if r is None else {n: t for n, (_v, t) in r.items()}

    def _값(self, v, 종류):
        if 종류 == "그대로":
            return v if _괄호맞음(v) else None    # 판정 8회차 J6-4. 괄호가 어긋난 값은 뒤 마디를 삼킨 것이라 맞춤이 아니다
        if 종류 == "짧은" and any(x in v for x in (" · ", " \u2014 ", " / ", "; ")):
            return None
        if 종류 == "목록":
            조 = [self.글(p) for p in v.split(" · ")]
            return None if any(x is None for x in 조) else ", ".join(조)
        return self.글(v)

    def _나눠(self, s, 칸):
        조 = s.split(칸)
        if len(조) < 2:
            return None
        best = {0: []}
        for i in range(1, len(조) + 1):
            for j in range(i - 1, -1, -1):
                if j in best:
                    t = self.글(칸.join(조[j:i]))
                    if t is not None:
                        best[i] = best[j] + [t]
                        break
        return best.get(len(조))

    def 문장(self, s):
        """긴 글. 통째로, 아니면 「 / 」 · 「 · 」 로 나눈 마디마다(이어 붙인 마디가 꼴에 맞으면 그것으로) 옮긴다. 못 옮기면 None."""
        if not isinstance(s, str) or not s:
            return None
        t = self.글(s)
        if t is not None:
            return t
        for 칸, 잇기 in ((" / ", " / "), (" · ", "; ")):
            조 = self._나눠(s, 칸)
            if 조 is not None:
                return 잇기.join(조)
        if s not in self.못:
            self.못.append(s)
        return None


def 진단옮기기(진단, 언어="en", 키트=None):
    """동인진단 산출(dict)에 그 언어의 글을 단다: 항목[].{언어}(이름 · 까닭 · 해당없음까닭) · 판정.{언어}.까닭 ·
    성격판정.{언어}.근거 · 판단칸[].{언어}(범위출처 · 까닭). 한국어 글은 그대로 둔다. 돌려주는 값은 (옮긴 글 수, 못 옮긴 문장 목록)"""
    옮 = 옮김(언어, 키트)
    if not 옮.꼴:
        return 0, []
    n = [0]

    def 달기(d, 키들, 문장=True):
        e = {}
        for k in 키들:
            v = d.get(k)
            if isinstance(v, str) and v:
                t = 옮.문장(v) if 문장 else 옮.글(v)
                if t is not None:
                    e[k] = t
                    n[0] += 1
        if e:
            d[언어] = e

    for x in (진단 or {}).get("항목") or []:
        if not isinstance(x, dict):
            continue
        판 = x.get("판정")
        달기(x, ("까닭", "해당없음까닭"))
        e = x.get(언어) or {}
        t = 옮.글(x.get("이름")) if isinstance(x.get("이름"), str) else None
        if t is not None:
            e["이름"] = t
            x[언어] = e
        if isinstance(판, str):
            t = 옮.글(판)
            if t is not None:
                e["판정"] = t
                x[언어] = e
        if not isinstance(판, dict):
            continue
        달기(판, ("까닭",))
        성 = 판.get("성격판정")
        if isinstance(성, dict):
            달기(성, ("근거",))
        for 칸 in 판.get("판단칸") or []:
            if isinstance(칸, dict):
                달기(칸, ("범위출처", "까닭"))
    return n[0], list(옮.못)


def 영어이름(가정경로):
    """가정 곁 _raw/요약원고.en.json 의 「이름」 {한국어 이름: 영어 말}. 없으면 빈 사전."""
    if not 가정경로:
        return {}
    곳 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "요약원고.en.json")
    try:
        with io.open(곳, encoding="utf-8") as f:
            표 = json.load(f).get("이름")
    except (OSError, ValueError, AttributeError):
        return {}
    return {k.strip(): v.strip() for k, v in (표 or {}).items()
            if isinstance(k, str) and isinstance(v, str) and k.strip() and v.strip()} if isinstance(표, dict) else {}


def 이름바꾸기(글, 이름말):
    """그 언어로 지은 글 속의 한국어 이름(매출 구분 · 원가 줄 이름)을 영어 말로 바꾼다. 긴 이름부터. 한글이 없으면 그대로."""
    if not 이름말 or not 한글있나(글):
        return 글
    for k in sorted(이름말, key=len, reverse=True):
        if len(k) >= 2 and k in 글:
            글 = 글.replace(k, 이름말[k])
    return 글
