# -*- coding: utf-8 -*-
"""Tests for the optional duet documents in `사전컴파일.py --일괄` (no network).

    python -X utf8 scripts/test_duet_optional.py            # exit 0 means pass

The duet HTML files are optional outputs. When a duet fails, `--일괄` ends with exit 0 and one note line.
A failed close or letter still ends with exit 1. Kit files are not written (temporary folder only).

Tests
  1. Exit decision: both duets failed only gives 0 and a note line. A failed close or letter gives 1, with or
     without a duet failure. All 0 gives no line
  2. Real batch: the fictional example runs `--정렬 --일괄` in a temporary folder. Only the research gate is
     stepped around; the scripts made to fail are replaced by stand-ins that exit 1 (close: 2)
     - both duets broken: exit 0, the note line, the closed workbook and the letter exist, no duet HTML
     - close broken (duets too): exit 1, the build failure line names the close, the note does not say the
       workbook and letter were built
  3. Text: the quick guide and the kit CLAUDE.md carry the line that the duet is optional
"""
import io
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
KO = os.path.join(KIT, "스크립트")


def run_batch(assump, out, broken):
    """In the child process: step around the research gate and run main with `--정렬 --일괄`. Broken scripts get stand-ins."""
    sys.path.insert(0, KO)
    import 사전컴파일 as S

    def gate(meta, research, *a, **k):
        S._조사자리 = os.path.dirname(research)
    S._조사관문 = gate
    real = subprocess.run

    def stand_in(cmd, *a, **k):
        name = os.path.basename(str(cmd[3])) if isinstance(cmd, list) and len(cmd) > 3 else ""
        if name in broken:
            code = 2 if name == "워크북마감.py" else 1
            return real([sys.executable, "-c", "import sys; sys.stderr.write('stand-in failure\\n'); sys.exit(%d)" % code], *a, **k)
        return real(cmd, *a, **k)
    S.subprocess.run = stand_in
    sys.argv = ["사전컴파일.py", assump, "--정렬", "--일괄", out]
    import en_screen                                    # as the script's own entry does: English screen text
    en_screen.on()
    S.main()


if len(sys.argv) > 1 and sys.argv[1] == "--run-batch":
    run_batch(sys.argv[2], sys.argv[3], [x for x in sys.argv[4].split(",") if x])
    sys.exit(0)

sys.path.insert(0, KO)
import 사전컴파일 as S                                   # noqa: E402

FAILED = []


def check(cond, text):
    if not cond:
        FAILED.append(text)
        print("  FAIL: %s" % text)


# ───────────────────────────────────────────────── 1. exit decision
print("1. exit decision")
base = {"워크북마감_RC": 0, "다모다란듀엣_RC": 0, "투자자듀엣_RC": 0, "평가레터_RC": 0}
rc, lines = S.일괄종료판정(dict(base))
check(rc == 0 and lines == [], "all 0 but exit %s, lines %s" % (rc, lines))
rc, lines = S.일괄종료판정(dict(base, 다모다란듀엣_RC=1, 투자자듀엣_RC=1))
check(rc == 0, "only the two duets failed but exit %s" % rc)
check(len(lines) == 1 and lines[0].startswith("[참고]") and "듀엣은 없어도 되는 문서" in lines[0] and "그대로 만들어졌습니다" in lines[0],
      "not the duet note line: %s" % lines)
rc, lines = S.일괄종료판정(dict(base, 투자자듀엣_RC=1))
check(rc == 0 and "투자자용 듀엣" in lines[0] and "회계사용" not in lines[0], "investor duet only: %s %s" % (rc, lines))
rc, lines = S.일괄종료판정(dict(base, 워크북마감_RC=2, 다모다란듀엣_RC=1))
check(rc == 1 and any(x.startswith("[빌드 실패]") and "워크북마감_RC" in x and "듀엣" not in x for x in lines),
      "a failed close does not end as a build failure: %s %s" % (rc, lines))
check(not any("그대로 만들어졌습니다" in x for x in lines), "another output failed but the note says it was built: %s" % lines)
rc, lines = S.일괄종료판정(dict(base, 워크북마감_RC=1, 투자자듀엣_RC=1))
check(rc == 1 and any(x.startswith("[미결]") for x in lines), "an unfinished close is not an open item with exit 1: %s %s" % (rc, lines))
rc, lines = S.일괄종료판정(dict(base, 평가레터_RC=1))
check(rc == 1 and any(x.startswith("[빌드 실패]") for x in lines), "a failed letter is not exit 1: %s %s" % (rc, lines))
check(set(S.선택산출RC) == {"다모다란듀엣_RC", "투자자듀엣_RC"}, "the optional outputs are not the two duets: %s" % (S.선택산출RC,))

# ───────────────────────────────────────────────── 2. real batch (English screen)
print("2. real batch (fictional example)")
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "_raw"))
    assump = os.path.join(tmp, "가정.json")
    g = json.load(io.open(os.path.join(KIT, "가정_예시.json"), encoding="utf-8"))
    # The close waits for a person's comment on review item R-121. Write one so the close is 0 and only the duet counts
    g.setdefault("검토의견", {})["R-121"] = {"의견": "The timing difference between terminal value and cash flow discounting was checked.",
                                         "작성일": "2026-12-17"}
    io.open(assump, "w", encoding="utf-8").write(json.dumps(g, ensure_ascii=False, indent=2))
    env = dict(os.environ)
    for k in ("ADDER_SCREEN", "ADDER_EN_SCREEN_ACTIVE"):
        env.pop(k, None)

    def batch(name, broken):
        out = os.path.join(tmp, "out_" + name)
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.abspath(__file__), "--run-batch", assump, out, ",".join(broken)],
                           cwd=tmp, capture_output=True, text=True, encoding="utf-8", timeout=900, env=env)
        files = os.listdir(out) if os.path.isdir(out) else []
        return r, files

    r, files = batch("duet_broken", ["다모다란_듀엣리포트.py", "듀엣투자자.py"])
    err = r.stderr.splitlines()
    check("Traceback" not in r.stderr, "the duet-broken batch stopped on an exception: %s" % r.stderr[-600:])
    check(r.returncode == 0, "only the duets are broken but the batch exit is %s: %s" % (r.returncode, r.stderr[-600:]))
    check(any(x.startswith("[Note] The duet document") and "built as usual" in x for x in err),
          "no duet note line: %s" % r.stderr[-600:])
    check(not any(x.startswith("[빌드 실패]") for x in err), "the broken duets were printed as a build failure")
    check(any(x.endswith("_DCF_평가모델_마감.xlsx") for x in files) and any(x.endswith("_가치평가레터.md") for x in files),
          "no workbook or letter when the duets are broken: %s" % files)
    check(not any(x.endswith(".html") and "듀엣" in x for x in files), "a broken duet left an HTML file: %s" % files)

    r, files = batch("close_broken", ["워크북마감.py", "다모다란_듀엣리포트.py", "듀엣투자자.py"])
    err = r.stderr.splitlines()
    check(r.returncode == 1, "the close is broken but the batch exit is not 1: %s" % r.returncode)
    check(any(x.startswith("[빌드 실패]") and "워크북마감_RC" in x for x in err), "the broken close was not printed as a build failure: %s" % r.stderr[-600:])
    check(not any("built as usual" in x or "그대로 만들어졌습니다" in x for x in err), "the close failed but the note says the outputs were built")

# ───────────────────────────────────────────────── 3. text
print("3. text")
for name in ("모형조립_빠른가이드.md", "CLAUDE.md"):
    text = io.open(os.path.join(KIT, name), encoding="utf-8").read()
    check(any("듀엣" in x and "선택" in x and "레터" in x and "워크북" in x for x in text.splitlines()),
          "%s has no line that the duet is optional and the letter and workbook stay" % name)

print("%d failed (0 expected)" % len(FAILED))
sys.exit(1 if FAILED else 0)
