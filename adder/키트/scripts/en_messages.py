# -*- coding: utf-8 -*-
"""English screen text for the Korean kit tools (English edition).

The kit tools under `스크립트/` print their messages in Korean. This module holds
a table of Korean message forms (regular expressions) and their English text,
and a thin filter that the tools put in front of stdout and stderr when they run
(`스크립트/en_screen.py`, called from each tool's main guard).

- Only what reaches the screen changes. Files, ledgers, exit codes and workbook
  values are written by the tools as before.
- A line with no Korean passes through unchanged.
- A Korean line that matches no form keeps its Korean text and gets a short
  English note at the end (see README "Reading Korean messages").
- Keys, file names, command flags, JSON keys and quoted text (`...`, 「...」,
  [key]) are never translated, so they can be copied into a command.
- A child process started by a filtered tool is not filtered again: the parent
  reads the child's Korean output as before and filters what it prints.
- Set ADDER_SCREEN=ko to see the original Korean text.
"""
from __future__ import annotations

import atexit
import os
import re
import sys

ENV_OFF = "ADDER_SCREEN"            # "ko" turns the filter off
ENV_ACTIVE = "ADDER_EN_SCREEN_ACTIVE"  # set for child processes of a filtered tool

NOTE_FULL = '  (untranslated kit message; see README "Reading Korean messages")'
NOTE_SHORT = "  (untranslated)"

HANGUL = re.compile(r"[가-힣ㄱ-ㆎ]")
CHECK_ENGINE_RUN = "\u24ea-\uac00"   # self-check symbol of the engine run check, a label and not text

# Spans never translated and not counted as Korean left over: code in backticks,
# quoted text, ledger keys in brackets without spaces, paths, flags, dotted JSON keys,
# file names.
_PROTECT = re.compile(
    r"`[^`\n]*`"
    r"|「[^」\n]*」"
    r"|\[[^\]\s]*[\d:][^\]\s]*\]"
    r"|(?<![\w.])--[^\s=,)]+"
    r"|(?!\d*/\d+회)[^\s「」()\[\]`,:]*[/\\][^\s「」()\[\]`,]*"     # not a count such as 2/2회
    r"|[^\s「」()\[\]`,:/]+\.(?:py|json|txt|md|xlsx|csv|htm|html|lock)\b"
    r"|(?<![\w.])(?=[0-9]*[A-Za-z_가-힣])[A-Za-z0-9_가-힣]+(?:\.[A-Za-z0-9_가-힣\-]+)+"
    r"|(?<![\w:])[가-힣A-Za-z]+(?::[0-9A-Za-z.\-]+)+(?![\w가-힣])"
)
_MARK_OPEN, _MARK_CLOSE = "", ""
_MARK = re.compile(_MARK_OPEN + r"(\d+)" + _MARK_CLOSE)


# ─────────────────────────────────────────────── table
# Each entry: (pattern, replacement). Patterns run in order on the masked line
# (protected spans appear as opaque marks and are put back afterwards).
# A replacement is a template (re.sub syntax) or a function of the match.
# Full-line forms are anchored with ^ ... $; fragment forms are not.

def _table():
    import en_messages_table
    return en_messages_table


_COMPILED = None


def _compiled():
    global _COMPILED
    if _COMPILED is None:
        out = []
        for row in _table().RULES:
            pat, rep = row[0], row[1]
            out.append((re.compile(pat), rep))
        _COMPILED = out
    return _COMPILED


def _mask(line: str):
    spans = []

    def keep(m):
        spans.append(m.group(0))
        return "%s%d%s" % (_MARK_OPEN, len(spans) - 1, _MARK_CLOSE)
    return _PROTECT.sub(keep, line), spans


_SPAN_FORMS = None
_PROSE_PARTS = None


def _prose_parts(prose):
    """Prose keys long enough to replace inside a longer line, longest first."""
    global _PROSE_PARTS
    if _PROSE_PARTS is None:
        _PROSE_PARTS = sorted((k for k in prose if len(k) >= 20), key=len, reverse=True)
    return _PROSE_PARTS


def _span_text(span: str, q) -> str:
    """A protected span as shown: a QUOTES entry, a SPANS form (whole span), or the span itself."""
    global _SPAN_FORMS
    if span in q:
        return q[span]
    if _SPAN_FORMS is None:
        _SPAN_FORMS = [(re.compile(p), r) for p, r in getattr(_table(), "SPANS", [])]
    for rx, rep in _SPAN_FORMS:
        if rx.fullmatch(span):
            return rx.sub(rep, span)
    return span


def _unmask(text: str, spans, quotes=None) -> str:
    # nested marks cannot occur; a replacement may drop or repeat a mark
    q = quotes or {}
    return _MARK.sub(lambda m: _span_text(spans[int(m.group(1))], q), text)


def korean_left(text: str) -> bool:
    """Korean outside the protected spans."""
    masked, _ = _mask(text)
    return bool(HANGUL.search(_MARK.sub("", masked).replace(CHECK_ENGINE_RUN, "")))


def translate_text(line: str) -> str:
    """Translate one line (no note). Text without Korean comes back unchanged."""
    if not HANGUL.search(line):
        return line
    prose = getattr(_table(), "PROSE", {})
    whole = prose.get(line.strip())
    if whole is not None:
        return line[:len(line) - len(line.lstrip())] + whole
    for key in _prose_parts(prose):                      # prose lines joined into one line (ledger, gate)
        if key in line:
            line = line.replace(key, prose[key])
    if not HANGUL.search(line):
        return line
    masked, spans = _mask(line)
    if not HANGUL.search(_MARK.sub("", masked)):
        return line
    for rx, rep in _compiled():
        if rx.search(masked):
            masked = rx.sub(rep, masked)
            if not HANGUL.search(_MARK.sub("", masked)):
                break
    return _unmask(masked, spans, _table().QUOTES)


class _State:
    noted = False


def translate_line(line: str, state: _State | None = None) -> str:
    """Translate one line and add the note when Korean is left."""
    out = translate_text(line)
    if out is line and not HANGUL.search(line):
        return line
    if korean_left(out):
        st = state or _State
        out = out.rstrip() + (NOTE_SHORT if st.noted else NOTE_FULL)
        st.noted = True
    return out


class _Filter:
    """Line filter in front of a text stream. Everything else goes to the stream."""

    def __init__(self, raw, state):
        self._raw = raw
        self._buf = ""
        self._state = state

    def write(self, s):
        if not isinstance(s, str):
            return self._raw.write(s)
        self._buf += s
        if "\n" in self._buf:
            head, self._buf = self._buf.rsplit("\n", 1)
            self._raw.write("\n".join(translate_line(x, self._state) for x in head.split("\n")) + "\n")
        return len(s)

    def writelines(self, lines):
        for x in lines:
            self.write(x)

    def flush(self):
        if self._buf:
            self._raw.write(translate_line(self._buf, self._state))
            self._buf = ""
        try:
            self._raw.flush()
        except Exception:                                      # noqa: BLE001
            pass

    def __getattr__(self, name):
        return getattr(self._raw, name)


def install() -> bool:
    """Put the filter in front of stdout and stderr (once per process tree)."""
    if os.environ.get(ENV_OFF, "").strip().lower() in ("ko", "korean", "off", "0"):
        return False
    if os.environ.get(ENV_ACTIVE) == "1":
        return False
    if isinstance(sys.stdout, _Filter):
        return True
    os.environ[ENV_ACTIVE] = "1"
    state = _State()
    for name in ("stdout", "stderr"):
        raw = getattr(sys, name, None)
        if raw is None:
            continue
        setattr(sys, name, _Filter(raw, state))
    atexit.register(_flush_all)
    return True


def _flush_all():
    for name in ("stdout", "stderr"):
        f = getattr(sys, name, None)
        if isinstance(f, _Filter):
            try:
                f.flush()
            except Exception:                                  # noqa: BLE001
                pass


def main(argv=None) -> int:
    """Translate a saved kit log: python -X utf8 scripts/en_messages.py <file>... (stdin when none)."""
    argv = sys.argv[1:] if argv is None else argv
    state = _State()
    if not argv:
        for line in sys.stdin.read().split("\n"):
            sys.stdout.write(translate_line(line, state) + "\n")
        return 0
    for p in argv:
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f.read().split("\n"):
                sys.stdout.write(translate_line(line, state) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
