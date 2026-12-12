import unicodedata

import pytest

from hangul_nfc import apply_renames, count_decomposed, is_decomposed, plan_renames, to_nfc
from hangul_nfc.cli import main

NFD = lambda s: unicodedata.normalize("NFD", s)  # noqa: E731


def test_text_helpers():
    s = NFD("한글 파일.txt")
    assert count_decomposed(s) == 4
    assert is_decomposed(s)
    assert to_nfc(s) == "한글 파일.txt"
    assert not is_decomposed("한글") and count_decomposed("abc") == 0


@pytest.fixture
def tree(tmp_path):
    d = tmp_path / NFD("사진")
    d.mkdir()
    (d / NFD("여름 휴가.jpg")).write_text("x")
    (d / "plain.txt").write_text("y")
    (tmp_path / NFD("보고서.hwp")).write_text("z")
    return tmp_path


def names(root):
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))


def test_plan_is_bottom_up_and_does_not_touch(tree):
    before = names(tree)
    plans = plan_renames([tree])
    assert names(tree) == before
    srcs = [p.src.name for p in plans]
    assert srcs.index(NFD("여름 휴가.jpg")) < srcs.index(NFD("사진"))  # 안쪽 먼저
    assert len(plans) == 3


def test_apply(tree):
    done, skipped = apply_renames(plan_renames([tree]))
    assert (done, skipped) == (3, 0)
    assert names(tree) == sorted(["보고서.hwp", "사진", "사진/plain.txt", "사진/여름 휴가.jpg"])


def test_conflict_is_skipped(tmp_path):
    (tmp_path / "보고서.hwp").write_text("nfc")
    (tmp_path / NFD("보고서.hwp")).write_text("nfd")
    plans = plan_renames([tmp_path])
    assert [p.conflict for p in plans] == [True]
    assert apply_renames(plans) == (0, 1)
    assert (tmp_path / NFD("보고서.hwp")).read_text() == "nfd"  # 덮어쓰지 않음


def test_no_recursive(tree):
    assert [p.src.name for p in plan_renames([tree / NFD("사진")], recursive=False)] == [NFD("사진")]


def test_cli(tree, capsys):
    assert main(["check", str(tree)]) == 1
    assert main(["fix", "-n", str(tree)]) == 0
    assert (tree / NFD("사진")).exists()
    assert main(["fix", str(tree)]) == 0
    assert main(["check", str(tree)]) == 0


def test_cli_text(tmp_path, capsys):
    f = tmp_path / "a.txt"
    f.write_text(NFD("가나다"), encoding="utf-8")
    main(["text", str(f)])
    assert capsys.readouterr().out == "가나다"
