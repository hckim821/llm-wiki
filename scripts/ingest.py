"""sources/ 내 미처리 소스 파일 목록 출력"""
import sys
from pathlib import Path


def main(target: str | None = None):
    root = Path(__file__).parent.parent
    sources_dir = root / "sources"
    wiki_dir = root / "wiki"

    wiki_summaries = {p.stem for p in (wiki_dir / "summaries").rglob("*.md")} if (wiki_dir / "summaries").exists() else set()

    md_files = [
        f for f in sources_dir.rglob("*.md")
        if "attachments" not in f.parts
    ]

    if target:
        md_files = [f for f in md_files if target in str(f)]

    if not md_files:
        print("처리할 소스 파일이 없습니다.")
        return

    unprocessed = []
    processed = []
    for f in sorted(md_files):
        if f.stem in wiki_summaries:
            processed.append(f)
        else:
            unprocessed.append(f)

    print(f"소스 파일 {len(md_files)}개 발견\n")

    if unprocessed:
        print(f"[미처리] {len(unprocessed)}개:")
        for f in unprocessed:
            print(f"  - {f.relative_to(root)}")

    if processed:
        print(f"\n[처리완료] {len(processed)}개:")
        for f in processed:
            print(f"  - {f.relative_to(root)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
