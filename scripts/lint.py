"""위키 품질 점검 — 미등록 페이지, 깨진 링크, 오래된 페이지 탐지"""
import re
from datetime import datetime, timedelta
from pathlib import Path


def lint():
    root = Path(__file__).parent.parent
    wiki_dir = root / "wiki"
    index_path = root / "index.md"

    wiki_pages = list(wiki_dir.rglob("*.md"))
    if not wiki_pages:
        print("wiki/ 에 페이지가 없습니다.")
        return

    index_content = index_path.read_text(encoding="utf-8") if index_path.exists() else ""
    all_stems = {p.stem for p in wiki_pages}
    cutoff = datetime.now() - timedelta(days=90)

    issues: dict[str, list[str]] = {
        "미등록": [],
        "깨진링크": [],
        "오래됨": [],
        "날짜없음": [],
    }

    for page in sorted(wiki_pages):
        rel = str(page.relative_to(root))
        content = page.read_text(encoding="utf-8")

        # index.md 미등록
        if page.stem not in index_content:
            issues["미등록"].append(rel)

        # 깨진 위키링크 [[...]]
        for link in re.findall(r"\[\[([^\]|]+)", content):
            target = link.strip()
            if target not in all_stems:
                issues["깨진링크"].append(f"{rel} → [[{target}]]")

        # updated 날짜 확인
        date_match = re.search(r"^updated:\s*(\d{4}-\d{2}-\d{2})", content, re.MULTILINE)
        if date_match:
            updated = datetime.strptime(date_match.group(1), "%Y-%m-%d")
            if updated < cutoff:
                issues["오래됨"].append(f"{rel} (마지막: {date_match.group(1)})")
        else:
            issues["날짜없음"].append(rel)

    total = sum(len(v) for v in issues.values())
    print(f"위키 점검 완료 — {len(wiki_pages)}개 페이지, {total}개 이슈\n")

    for category, items in issues.items():
        if items:
            print(f"[{category}] {len(items)}개")
            for item in items:
                print(f"  - {item}")
            print()

    if total == 0:
        print("이슈 없음.")


if __name__ == "__main__":
    lint()
