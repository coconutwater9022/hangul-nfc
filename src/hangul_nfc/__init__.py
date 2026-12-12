"""맥(macOS)에서 넘어와 자소가 분리된(NFD) 한글 파일 이름과 글을 완성형(NFC)으로 고친다."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator

__all__ = ["is_decomposed", "count_decomposed", "to_nfc", "plan_renames", "apply_renames", "Rename"]
__version__ = "0.1.0"

# 조합형 한글 음절: 초성(U+1100–115F) + 중성(U+1160–11A7) + 선택적 종성(U+11A8–11FF)
_DECOMPOSED = re.compile("[ᄀ-ᅟ][ᅠ-ᆧ][ᆨ-ᇿ]?")


def count_decomposed(text: str) -> int:
    """자소가 분리된 한글 음절 수."""
    return len(_DECOMPOSED.findall(text))


def is_decomposed(text: str) -> bool:
    """NFC로 바꾸면 달라지는 글자가 있는지."""
    return unicodedata.normalize("NFC", text) != text


def to_nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


@dataclass(frozen=True)
class Rename:
    src: Path
    dst: Path
    conflict: bool = False  # 대상 이름이 이미 있어 건너뛴다

    def __str__(self) -> str:
        mark = "  [건너뜀: 같은 이름이 이미 있음]" if self.conflict else ""
        return f"{self.src}  ->  {self.dst.name}{mark}"


def _walk_bottom_up(root: Path) -> Iterator[Path]:
    """하위 항목을 먼저 내놓아, 폴더 이름을 바꿔도 안쪽 경로가 어긋나지 않게 한다."""
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        for name in filenames + dirnames:
            yield Path(dirpath) / name


def plan_renames(paths: Iterable[str | os.PathLike], recursive: bool = True) -> list[Rename]:
    """바꿀 이름 목록을 만든다. 파일 시스템은 건드리지 않는다."""
    candidates: list[Path] = []
    for p in map(Path, paths):
        if recursive and p.is_dir() and not p.is_symlink():
            candidates.extend(_walk_bottom_up(p))
        candidates.append(p)

    plans: list[Rename] = []
    seen: set[Path] = set()
    for p in candidates:
        if p in seen or not is_decomposed(p.name):
            continue
        seen.add(p)
        dst = p.with_name(to_nfc(p.name))
        # 맥처럼 정규화를 무시하는 파일 시스템에서는 dst.exists()가 자기 자신을 가리킬 수 있다.
        conflict = dst.exists() and not _same_file(p, dst)
        plans.append(Rename(p, dst, conflict))
    return plans


def _same_file(a: Path, b: Path) -> bool:
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def apply_renames(plans: Iterable[Rename]) -> tuple[int, int]:
    """계획대로 이름을 바꾼다. (바꾼 수, 건너뛴 수)를 돌려준다."""
    done = skipped = 0
    for r in plans:
        if r.conflict:
            skipped += 1
            continue
        os.rename(r.src, r.dst)
        done += 1
    return done, skipped
