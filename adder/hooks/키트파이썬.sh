#!/bin/sh
# ADDER 키트 파이썬을 한 길로 고른다. 훅 · 평가 폴더의 Bash 명령 · 준비점검 안내가 같은 차례를 쓴다
#   1) 키트 전용 가상환경 ~/.dcf캐시/venv 의 파이썬(맥 · 리눅스 bin/python, 윈도우 Scripts/python.exe)
#   2) 없으면 python3, 그다음 python
# 가상환경은 준비점검 ② 가 안내하는 명령으로 만든다(스크립트/준비점검.py 「키트가상환경」 과 같은 자리).
#
#   sh 키트파이썬.sh 훅     발동장부 훅을 그 파이썬으로 돌린다(PreToolUse · PostToolUse · SubagentStart · SubagentStop)
#   sh 키트파이썬.sh 환경   SessionStart. 프로젝트 폴더가 평가 폴더(스크립트/조사관문.py)일 때만 CLAUDE_ENV_FILE 에 PATH 줄을 적는다.
#                           평가 폴더가 아니면 아무것도 쓰지 않는다. 줄에는 경로를 박지 않는다(따옴표 · $ · 줄바꿈이 든 경로도 깨지지 않게
#                           실행 때 $HOME 을 읽는다). 그 줄은 Bash 명령마다 다시 돌아 가상환경 폴더가 있으면 PATH 맨 앞에 둔다.
#                           세션 중에 가상환경을 만들어도 다음 명령부터 python3 · python 이 그 파이썬이다
venv="${HOME}/.dcf캐시/venv"
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
root="${CLAUDE_PLUGIN_ROOT:-$(dirname -- "$here")}"
ledger="${root}/키트/스크립트/발동장부.py"

case "$1" in
  훅)
    for py in "${venv}/bin/python" "${venv}/Scripts/python.exe"; do
      if [ -x "$py" ]; then
        exec "$py" -B -X utf8 "$ledger" 훅
      fi
    done
    python3 -B -X utf8 "$ledger" 훅 2>/dev/null || python -B -X utf8 "$ledger" 훅
    ;;
  환경)
    [ -n "${CLAUDE_ENV_FILE:-}" ] || exit 0
    proj="${CLAUDE_PROJECT_DIR:-$PWD}"
    [ -f "${proj}/스크립트/조사관문.py" ] || exit 0
    cat >> "$CLAUDE_ENV_FILE" <<'EOF'
for __adder_bin in "$HOME/.dcf캐시/venv/bin" "$HOME/.dcf캐시/venv/Scripts"; do if [ -d "$__adder_bin" ]; then case ":$PATH:" in *":$__adder_bin:"*) ;; *) PATH="$__adder_bin:$PATH"; export PATH ;; esac; fi; done; unset __adder_bin
EOF
    ;;
  *)
    echo "usage: sh 키트파이썬.sh 훅 | 환경" >&2
    exit 2
    ;;
esac
