"""wiki/ 전문 검색 — 키워드 기반 관련 페이지 반환"""
import re
import sys
from pathlib import Path


def search(query: str, top_n: int = 5):
    root = Path(__file__).parent.parent
    wiki_dir = root / "wiki"

    keywords = query.lower().split()
    results = []

    for md_file in wiki_dir.rglob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        content_lower = content.lower()

        score = sum(content_lower.count(kw) for kw in keywords)
        if score == 0:
            continue

        title_match = re.search(r"^title:\s*(.+)$", content, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else md_file.stem
        results.append((score, md_file, title, content))

    results.sort(reverse=True)

    if not results:
        print(f"'{query}'에 대한 결과가 없습니다.")
        return

    print(f"검색어: '{query}' — 상위 {min(top_n, len(results))}개 결과\n")
    for score, path, title, content in results[:top_n]:
        rel = path.relative_to(root)
        print(f"[{score}점] {title}")
        print(f"  파일: {rel}")
        for line in content.splitlines():
            if any(kw in line.lower() for kw in keywords) and not line.startswith("---"):
                print(f"  > {line.strip()[:120]}")
                break
        print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python query.py <검색어>")
        sys.exit(1)
    search(" ".join(sys.argv[1:]))
