"""컨플루언스 페이지 + 모든 자식 페이지 → sources/ 마크다운 변환"""
import sys
from pathlib import Path

from confluence_utils import ConfluenceClient, load_config, transform_url


def convert_recursive(
    client: ConfluenceClient,
    page_id: str,
    sources_dir: Path,
    attachments_dir: Path,
    root: Path,
    depth: int = 0,
    results: list[Path] | None = None,
) -> list[Path]:
    if results is None:
        results = []

    indent = "  " * depth
    page = client.get_page(page_id)
    print(f"{indent}변환 중: {page['title']}")

    output = client.save_page(page, sources_dir, attachments_dir)
    print(f"{indent}→ {output.relative_to(root)}")
    results.append(output)

    children = client.get_children(page_id)
    for child in children:
        convert_recursive(client, child["id"], sources_dir, attachments_dir, root, depth + 1, results)

    return results


def main(url: str) -> None:
    config = load_config()
    mirror_url = transform_url(url, config)

    root = Path(__file__).parent.parent
    sources_dir = root / "sources"
    attachments_dir = root / "sources" / "attachments"

    client = ConfluenceClient(config)

    print(f"페이지 트리 조회: {mirror_url}\n")
    root_page = client.resolve(mirror_url)
    print(f"루트: {root_page['title']}\n")

    converted = convert_recursive(client, root_page["id"], sources_dir, attachments_dir, root)

    print(f"\n완료: 총 {len(converted)}개 페이지 변환")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python confluence_tree.py <Confluence URL>")
        print("예시:   python confluence_tree.py https://confluence.samsungds.net/display/SPACE/PageTitle")
        sys.exit(1)
    main(sys.argv[1])
