# hangul-nfc

맥(macOS)에서 만든 압축 파일·클라우드 파일을 윈도·리눅스에서 열면 한글 파일 이름이 `ㅎㅏㄴㄱㅡㄹ`처럼 풀어져 보입니다. 맥이 파일 이름을 조합형(NFD)으로 다루기 때문입니다. `hangul-nfc`는 이런 파일·폴더 이름과 글을 완성형(NFC)으로 한 번에 고칩니다. 의존성 없는 순수 파이썬입니다.

Fix Korean file names and text that were decomposed (Unicode NFD) by macOS. Pure Python, no dependencies.

```bash
pip install hangul-nfc

hangul-nfc check ~/Downloads/archive      # 찾기만 (발견되면 종료 코드 1)
hangul-nfc fix -n ~/Downloads/archive     # 미리보기
hangul-nfc fix ~/Downloads/archive        # 고치기 (안쪽 파일부터, 같은 이름이 있으면 건너뜀)
cat notes.txt | hangul-nfc text > fixed.txt
```

```python
from hangul_nfc import plan_renames, apply_renames, to_nfc
apply_renames(plan_renames(["./photos"]))
```

- 덮어쓰지 않습니다: 고친 이름과 같은 파일이 이미 있으면 건너뛰고 알려 줍니다.
- 폴더는 안쪽부터 바꿔 경로가 어긋나지 않습니다.

MIT License

## 응원하기

도움이 됐다면 [투네이션](https://toon.at/donate/watercoconut)으로 응원해 주세요. 후원은 선택이며 모든 기능은 계속 무료입니다.
