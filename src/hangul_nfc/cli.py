"""hangul-nfc 명령줄 도구.

  hangul-nfc check 폴더...        자소 분리된 이름 찾기 (아무것도 바꾸지 않음)
  hangul-nfc fix 폴더... [-n]     이름 고치기 (-n: 미리보기만)
  hangul-nfc text [파일...]       글 내용을 NFC로 바꿔 표준 출력으로 (파일이 없으면 표준 입력)
"""

from __future__ import annotations

import argparse
import sys

from . import __version__, apply_renames, plan_renames, to_nfc


def _cmd_check(args: argparse.Namespace) -> int:
    plans = plan_renames(args.paths, recursive=not args.no_recursive)
    for r in plans:
        print(r)
    print(f"자소 분리된 이름 {len(plans)}개", file=sys.stderr)
    return 1 if plans else 0  # CI에서 쓰기 좋게: 발견되면 1


def _cmd_fix(args: argparse.Namespace) -> int:
    plans = plan_renames(args.paths, recursive=not args.no_recursive)
    for r in plans:
        print(r)
    if args.dry_run:
        print(f"미리보기: {len(plans)}개를 바꿀 예정 (실제로 바꾸려면 -n 없이 실행)", file=sys.stderr)
        return 0
    done, skipped = apply_renames(plans)
    print(f"{done}개 바꿈, {skipped}개 건너뜀", file=sys.stderr)
    return 2 if skipped else 0


def _cmd_text(args: argparse.Namespace) -> int:
    if not args.files:
        sys.stdout.write(to_nfc(sys.stdin.read()))
        return 0
    for f in args.files:
        with open(f, encoding=args.encoding) as fh:
            sys.stdout.write(to_nfc(fh.read()))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="hangul-nfc", description="맥에서 넘어와 자소가 분리된 한글 이름·글을 완성형(NFC)으로 고칩니다.")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name, help_ in (("check", "자소 분리된 이름 찾기 (바꾸지 않음)"), ("fix", "이름 고치기")):
        p = sub.add_parser(name, help=help_)
        p.add_argument("paths", nargs="+", help="파일 또는 폴더")
        p.add_argument("--no-recursive", action="store_true", help="폴더 안쪽은 보지 않기")
        if name == "fix":
            p.add_argument("-n", "--dry-run", action="store_true", help="바꿀 목록만 보여 주기")

    t = sub.add_parser("text", help="글 내용을 NFC로 바꿔 출력")
    t.add_argument("files", nargs="*")
    t.add_argument("--encoding", default="utf-8")

    args = ap.parse_args(argv)
    return {"check": _cmd_check, "fix": _cmd_fix, "text": _cmd_text}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
