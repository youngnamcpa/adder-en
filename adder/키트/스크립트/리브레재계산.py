# -*- coding: utf-8 -*-
"""리브레재계산 - 엑셀도 formulas 패키지도 없을 때 LibreOffice 로 워크북을 다시 계산해 값을 읽는다.

    python -X utf8 스크립트/리브레재계산.py <워크북.xlsx>      # 다시 계산해 오류 값 칸을 센다(파일은 고치지 않는다)

왜 - 워크북 마감(`워크북마감.py`)과 엔진 대조(`대조.py`)는 수식을 다시 계산한 값을 읽는다. 엑셀(Windows + pywin32)이나
  `formulas` 패키지가 없으면 두 단계가 서지 않았다. LibreOffice 는 맥 · 리눅스 · 윈도 어디서나 무료로 깔 수 있다.

하는 일 - 워크북의 사본을 임시 폴더에 두고 `soffice --headless --calc --convert-to xlsx` 로 다시 저장하게 한 뒤, 그 파일의 계산값을
  openpyxl(`data_only=True`)로 읽는다. 원본 워크북은 건드리지 않고, LibreOffice 가 다시 쓴 파일은 값을 읽는 데만 쓴다
  (서식과 시트 꾸밈은 LibreOffice 를 거치면 달라질 수 있어 납품 파일로 쓰지 않는다).

알아 둘 것
  · 사본은 openpyxl 로 저장한 것이어야 한다. openpyxl 은 수식의 옛 계산값을 싣지 않으므로 LibreOffice 가 모든 수식을 새로 계산한다.
    엑셀이 저장한 파일을 그대로 주면 LibreOffice 가 옛 계산값을 그대로 둘 수 있다. `다시저장` 을 거치면 된다.
  · LibreOffice 의 함수 셈은 엑셀과 다를 수 있다. 값이 맞는지는 엔진 대조(`대조.py`)가 본다.
  · 순환 참조는 따로 알려 주지 않는다. 오류 값 칸으로 드러난다.
  · 한 번에 하나만 띄운다. LibreOffice 창이 열려 있으면 변환이 조용히 실패할 수 있다. 그때는 창을 닫고 다시 돌린다.

찾는 차례 - 환경 변수 `DCF_SOFFICE`(실행 파일 경로) · PATH 의 `soffice` · `libreoffice` · 운영체제별 기본 설치 자리.
"""
import os
import shutil
import subprocess
import sys
import tempfile

환경변수 = "DCF_SOFFICE"
기본자리 = (
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    "/opt/homebrew/bin/soffice",
    "/usr/local/bin/soffice",
    "/usr/bin/soffice",
    "/usr/bin/libreoffice",
    "/snap/bin/libreoffice",
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
)
설치안내 = ("LibreOffice 를 찾지 못했다. https://www.libreoffice.org 에서 받아 깔거나(맥 `brew install --cask libreoffice`), "
        "`pip install formulas` 로 formulas 패키지를 깐다. 다른 자리에 깔았으면 환경 변수 %s 에 soffice 실행 파일 경로를 적는다" % 환경변수)


class 리브레오류(Exception):
    """LibreOffice 로 다시 계산하지 못했다."""


def 찾기():
    """soffice 실행 파일 경로. 없으면 None."""
    준 = os.environ.get(환경변수)
    if 준 and os.path.isfile(준):
        return 준
    for 이름 in ("soffice", "libreoffice"):
        곳 = shutil.which(이름)
        if 곳:
            return 곳
    for 곳 in 기본자리:
        if os.path.isfile(곳):
            return 곳
    return None


def 있나():
    return 찾기() is not None


def 다시저장(워크북, 낼곳, 고치기=None):
    """워크북을 openpyxl 로 열어 `낼곳` 에 다시 저장한다(옛 계산값이 빠진다). `고치기(wb)` 를 주면 저장 전에 부른다."""
    import openpyxl                     # noqa: PLC0415
    wb = openpyxl.load_workbook(워크북)
    if 고치기 is not None:
        고치기(wb)
    wb.save(낼곳)
    return 낼곳


def 재계산(사본, 상한초=900):
    """openpyxl 로 저장한 사본을 LibreOffice 로 다시 계산한다 → (계산값이 든 xlsx 경로, 지울 임시 폴더). 못 하면 리브레오류.

    파일 이름에 한글 · 빈칸이 있어도 되게 임시 폴더에 `calc.xlsx` 로 복사해 넘긴다."""
    실행 = 찾기()
    if not 실행:
        raise 리브레오류(설치안내)
    임시 = tempfile.mkdtemp(prefix="dcf_lo_")
    try:
        넣을 = os.path.join(임시, "calc.xlsx")
        shutil.copy(사본, 넣을)
        낼 = os.path.join(임시, "out")
        os.makedirs(낼)
        try:
            r = subprocess.run([실행, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", 낼, 넣을],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=상한초)
        except subprocess.TimeoutExpired:
            raise 리브레오류("LibreOffice 가 %d초 안에 끝나지 않았다. 열려 있는 LibreOffice 창을 닫고 다시 돌린다" % 상한초)
        except OSError as e:
            raise 리브레오류("LibreOffice 를 띄우지 못했다(%s): %s" % (실행, e))
        낸 = os.path.join(낼, "calc.xlsx")
        if not os.path.isfile(낸) or os.path.getsize(낸) == 0:
            글 = ((r.stdout or "") + (r.stderr or "")).strip()[-600:]
            raise 리브레오류("LibreOffice 가 계산한 파일을 내지 않았다(종료 코드 %s). 열려 있는 LibreOffice 창을 닫고 다시 돌린다. %s"
                         % (r.returncode, 글))
        return 낸, 임시
    except Exception:
        shutil.rmtree(임시, ignore_errors=True)
        raise


def 값책(경로):
    """다시 계산한 파일을 값으로 읽는다(openpyxl `data_only=True`)."""
    import openpyxl                     # noqa: PLC0415
    return openpyxl.load_workbook(경로, data_only=True)


def 오류인가(칸):
    """그 칸의 계산값이 오류 값(#REF! · #NAME? · #VALUE! · #DIV/0! · #N/A · Err:5xx)인가."""
    v = 칸.value
    return 칸.data_type == "e" or (isinstance(v, str) and (v.startswith("Err:") or v in (
        "#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!")))


def 오류칸(책, 보기수=6):
    """값으로 읽은 책에서 오류 값이 든 칸 → (칸 수, 보기 [「시트!칸 값」 …], {오류 값: 칸 수})."""
    수, 보기, 갈래 = 0, [], {}
    for ws in 책.worksheets:
        for 줄 in ws.iter_rows():
            for c in 줄:
                if c.value is not None and 오류인가(c):
                    수 += 1
                    갈래[c.value] = 갈래.get(c.value, 0) + 1
                    if len(보기) < 보기수:
                        보기.append("%s!%s %s" % (ws.title, c.coordinate, c.value))
    return 수, 보기, 갈래


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    인자 = [x for x in sys.argv[1:] if not x.startswith("-")]
    if any(x in ("-h", "--help", "--도움") for x in sys.argv[1:]):
        print(__doc__)
        return 0
    if len(인자) != 1:
        sys.stderr.write("인자 오류 - python 스크립트/리브레재계산.py <워크북.xlsx>\n")
        return 2
    if not os.path.isfile(인자[0]):
        sys.stderr.write("워크북이 없다: %s\n" % 인자[0])
        return 2
    임시0 = tempfile.mkdtemp(prefix="dcf_lo_")
    임시 = None
    try:
        사본 = 다시저장(인자[0], os.path.join(임시0, "src.xlsx"))
        낸, 임시 = 재계산(사본)
        수, 보기, 갈래 = 오류칸(값책(낸), 보기수=20)
    except 리브레오류 as e:
        sys.stderr.write("리브레재계산 - %s\n" % e)
        return 2
    finally:
        shutil.rmtree(임시0, ignore_errors=True)
        if 임시:
            shutil.rmtree(임시, ignore_errors=True)
    print("LibreOffice 재계산 - 오류 값 칸 %d%s" % (수, "" if not 수 else " (%s)" % " · ".join("%s %d" % kv for kv in sorted(갈래.items()))))
    for 글 in 보기:
        print("  " + 글)
    return 1 if 수 else 0


if __name__ == "__main__":
    sys.exit(main())
