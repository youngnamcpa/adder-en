# -*- coding: utf-8 -*-
"""옛 DART 공시 뷰어 우회 도구. **받지 않는다(2026-12-05).**

종전에는 OpenDART document.xml 이 점검(status 800)일 때 DART 공시 뷰어(dart.fss.or.kr)에서 절 단위로 받았다.
키트는 DART 뷰어를 쓰지 않는다(OpenDART API 와 `_dartcache` 만). 그래서 받는 함수는 대안을 적고 멈춘다.
파일 이름과 함수 이름은 부르는 쪽(`dart_fetch.py` · `서술유사도.py`)과 키트 갱신 때문에 그대로 둔다.
이미 받아 둔 `_raw/<딱지>/_main.html` 을 읽는 `목차` 와 글 벗기기 `벗기기` 는 망을 타지 않아 남긴다."""
import io, os, re, sys, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "_raw")
안쓰는출처 = ("이 출처(DART 뷰어 dart.fss.or.kr)는 쓰지 않는다. 대안: OpenDART document.xml 을 잠시 뒤 다시 받는다 · "
          "`_dartcache` 의 원문을 쓴다 · 공시 원문 파일을 사람이 받아 _raw/<딱지>/ 에 넣는다")


def 본문받기(접수번호, tag):
    """옛 뷰어 뼈대 받기. 받지 않고 멈춘다."""
    raise RuntimeError(안쓰는출처)


def 목차(tag, 접수번호=None):
    """이미 받아 둔 `_main.html` 의 목차를 읽는다(망을 타지 않는다). 없으면 받지 않고 멈춘다."""
    p = os.path.join(RAW, tag, "_main.html")
    if not (os.path.exists(p) and os.path.getsize(p) > 1000):
        raise RuntimeError(안쓰는출처)
    s = io.open(p, encoding="utf-8").read()
    blocks = re.split(r"var node\d+ = \{\};", s)[1:]
    out = []
    for b in blocks:
        d = {}
        for k in ("text", "rcpNo", "dcmNo", "eleId", "offset", "length", "dtd"):
            m = re.search(r"\['%s'\]\s*=\s*\"(.*?)\"" % k, b)
            if m:
                d[k] = m.group(1)
        if d.get("dcmNo") and d.get("text"):
            out.append(d)
    # 중복 제거
    seen, uniq = set(), []
    for d in out:
        key = (d["dcmNo"], d["eleId"], d["offset"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(d)
    return uniq


def 벗기기(h):
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<br\s*/?>", "\n", h)
    h = re.sub(r"(?i)</t[dh]>", "\t", h)
    h = re.sub(r"(?i)</tr>", "\n", h)
    h = re.sub(r"(?i)</(p|div|table|h\d|title)>", "\n", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    h = html.unescape(h)
    lines = []
    for ln in h.split("\n"):
        cells = [re.sub(r"[  ]+", " ", c).strip() for c in ln.split("\t")]
        cells = [c for c in cells if c]
        if cells:
            lines.append(" | ".join(cells))
    t = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", t)


def 받기(tag, 골라=None, 접수번호=None):
    """옛 뷰어 절 받기. 받지 않고 멈춘다."""
    raise RuntimeError(안쓰는출처)


if __name__ == "__main__":
    sys.exit(안쓰는출처)
